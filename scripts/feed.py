"""Build site/ideas.json from open GitHub issues labelled `idea` that also carry a difficulty label.

Stdlib only. Run: python scripts/feed.py   (set GITHUB_TOKEN to avoid low rate limits)
Fails closed: on any fetch error it exits non-zero WITHOUT writing, so a good feed is never replaced.
"""
import json, os, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "riverside-pirates/shipyard")
IDEA_LABEL = "idea"
MAX_FIELD = 1200

# Allowlist: body key -> feed field. Anything else (notably "Pitched by") is dropped.
KEYS = {
    "problem": "problem", "why it matters": "problem",
    "idea": "idea", "what to improve": "idea", "twist": "idea",
    "start small": "next", "proposed approach": "next",
}
SKIP_VALUES = {"", "_no response_", "no response"}


def clean(text):
    """Strip identity-shaped text: emails and @mentions. Collapse whitespace-heavy markdown lightly."""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "", text)
    text = re.sub(r"(?<![\w/])@[\w-]+", "", text)
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text[:MAX_FIELD]


HEAD = re.compile(r"^###\s+(.+?)\s*$")                                   # issue-form section
BULLET = re.compile(r"^\s*[-*]\s+\*\*(.+?)(?::\*\*|\*\*\s*:)\s*(.*)$")       # - **Key:** value  (colon in or out of the bold)
LIST = re.compile(r"^\s*[-*+]\s+")
NEVER = re.compile(r"pitched\s+by", re.I)                                 # identity lines never ride along in another field


def field_for(key):
    k = key.lower().strip()
    return KEYS.get(k) or next((f for p, f in KEYS.items() if k.startswith(p + " ")), None)


def parse_body(body):
    """Return {problem, idea, next} for whatever fields parse; never raises.

    A body is read in one format only. Form bodies ("### Field" sections): every heading starts a field and
    everything else, bullets included, is answer text. Bullet bodies ("- **Key:** value"): every list item
    starts a field or ends the one before it. Unknown fields are dropped whole, never merged into a known one.
    """
    out = {}
    try:
        lines = (body or "").replace("\r\n", "\n").split("\n")
        form = any(field_for(m.group(1)) for m in map(HEAD.match, lines) if m)
        pairs, open_ = [], False
        for line in lines:
            h, b = HEAD.match(line), None if form else BULLET.match(line)
            if h and form:
                pairs.append([h.group(1), ""]); open_ = True
            elif h:
                open_ = False
            elif b:
                pairs.append([b.group(1), b.group(2)]); open_ = True
            elif NEVER.search(line) or (not form and (LIST.match(line) or (line.startswith("_") and line.rstrip().endswith("_")))):
                open_ = False                 # an identity line, another list item, or the italic footer ends the field
            elif open_:
                pairs[-1][1] += "\n" + line
        for k, v in pairs:
            field, v = field_for(k), clean(v)
            if field and v.lower() not in SKIP_VALUES:
                out[field] = (out[field] + "\n\n" + v) if field in out else v
    except Exception:  # malformed body: keep title/labels, omit fields
        return {}
    return out


def to_idea(issue, difficulty, status):
    names = [l["name"] for l in issue.get("labels", []) if isinstance(l, dict)]
    title = re.sub(r"^idea:\s*", "", issue.get("title") or "", flags=re.I).strip()
    idea = {
        "number": issue["number"],
        "title": clean(title) or f"Issue #{issue['number']}",
        "url": issue["html_url"],
        "state": issue["state"],
        "labels": names,
        "difficulty": next((n for n in names if n in difficulty), None),
        "status": next((n for n in names if n in status), None),
    }
    idea.update(parse_body(issue.get("body")))
    return idea


def get(url, token, tries=4):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "shipyard-feed"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), r.headers.get("Link", "")
        except urllib.error.HTTPError as e:
            retry = e.code in (429, 500, 502, 503, 504) or (e.code == 403 and e.headers.get("Retry-After"))
            if not retry or i == tries - 1:
                raise
            time.sleep(min(int(e.headers.get("Retry-After") or 2 ** (i + 1)), 60))
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))


def fetch_issues(token):
    url = f"https://api.github.com/repos/{REPO}/issues?state=open&labels={IDEA_LABEL}&per_page=100"
    issues = []
    while url:
        page, link = get(url, token)
        issues += [i for i in page if "pull_request" not in i]
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = m.group(1) if m else None
    return issues


def build(issues, labels):
    difficulty = [l["name"] for l in labels["difficulty"]]
    status = [l["name"] for l in labels["status"]]
    ideas = sorted((to_idea(i, difficulty, status) for i in issues), key=lambda x: x["number"])
    # Review step: the form adds `idea` by itself, so an idea is published only once someone with
    # triage rights has also given it a difficulty label. Unreviewed ideas are counted, never shown.
    shown = [i for i in ideas if i["difficulty"]]
    return {
        "repo": REPO,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_issue_count": len(issues),
        "pending_review": len(ideas) - len(shown),
        "filters": {"difficulty": difficulty, "status": status},
        "ideas": shown,
    }


if __name__ == "__main__":
    labels = json.loads((ROOT / "labels.json").read_text())
    try:
        feed = build(fetch_issues(os.environ.get("GITHUB_TOKEN")), labels)
    except Exception as e:
        sys.exit(f"feed: fetch failed, nothing written: {e}")
    out = ROOT / "site" / "ideas.json"
    out.write_text(json.dumps(feed, indent=2) + "\n")
    print(f"wrote {out} ({len(feed['ideas'])} ideas)")
