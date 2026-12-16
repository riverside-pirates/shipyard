"""Validate site/ideas.json shape and that every page in site/ only uses relative paths that exist."""
import json, re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
BANNED = {"assignees", "assignee", "user", "author", "comments", "node_id", "login"}   # identity must never reach the feed


def check_feed(feed):
    errs = []
    for k in ("repo", "generated_at", "source_issue_count", "pending_review", "filters", "ideas"):
        if k not in feed:
            errs.append(f"missing {k}")
    for k in ("status", "difficulty"):
        if not isinstance((feed.get("filters") or {}).get(k), list):
            errs.append(f"filters.{k} is not a list")
    for i in feed.get("ideas", []):
        for k in ("number", "title", "url", "state", "labels"):
            if k not in i:
                errs.append(f"idea {i.get('number')}: missing {k}")
        if not str(i.get("url", "")).startswith(f"https://github.com/{feed.get('repo')}/issues/"):
            errs.append(f"idea {i.get('number')}: bad url")
        if BANNED & set(i):
            errs.append(f"idea {i.get('number')}: identity field present")
        if not i.get("difficulty"):
            errs.append(f"idea {i.get('number')}: published without review (no difficulty label)")
    return errs


def check_links(html):
    errs = []
    for ref in re.findall(r'(?:href|src)="([^"]+)"', html):
        if re.match(r"(https://|#|mailto:)", ref):
            continue
        if ref.startswith("/") or "://" in ref:
            errs.append(f"not base-aware: {ref}")
        elif not (SITE / ref.split("?")[0].split("#")[0]).exists():
            errs.append(f"missing file: {ref}")
    return errs


if __name__ == "__main__":
    errs = [] if (SITE / "index.html").exists() else ["site/index.html is missing"]
    errs += [e for page in sorted(SITE.glob("*.html")) for e in check_links(page.read_text())]
    try:
        errs += check_feed(json.loads((SITE / "ideas.json").read_text()))
    except (OSError, ValueError) as e:
        errs.append(f"feed unreadable: {e}")
    print("\n".join(errs) or "ok")
    sys.exit(1 if errs else 0)
