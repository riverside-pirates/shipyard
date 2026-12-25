# Idea Incubator

A static page that lists open `idea` issues. GitHub Issues stay the only source of truth; nothing here is hand-edited.

```
Issues (label: idea) -> Actions: scripts/feed.py -> site/ideas.json -> GitHub Pages (site/)
```

- `site/` the page (plain HTML/CSS/JS, relative paths only, so it works under `/shipyard/`).
- `scripts/feed.py` fetches open issues labelled `idea` (paginated, retried on 429/5xx), writes `site/ideas.json`. `ideas.json` is gitignored; it is built on every run and deployed, never committed.
- `scripts/validate.py` checks the feed shape and that the page's links are relative and exist.
- `.github/workflows/pages.yml` runs on issue events, weekdays on a schedule, pushes to `main`, and manually. Pull requests run tests and a dry-run build only.

## Map view
`site/overworld.html` shows the same ideas on a map of campus. Each stop is a place; a stop with a `label` holds the ideas that carry that label, and ideas that match no stop land at the Front Gate. The level design is `map/levels.json`; see `map/README.md`. `site/overworld.json` is built on every run, like the feed, and never committed.

## Submit an idea
Use the **Submit an idea** button, or New issue > Improvement Idea. The form adds the `idea` label. The page shows What to improve as the idea, Why it matters as the problem, and Proposed approach as next steps.

## Privacy and moderation
- Issues are public. Never put names, emails or GitHub handles in an idea.
- The feed never contains authors, assignees, comments or node IDs. `Pitched by` lines are dropped, and `@mentions` and emails are stripped from text.
- Review step: the form adds `idea` by itself, so a new idea is **not** shown until someone with triage rights adds a difficulty label (`easy`, `medium`, `hard`, `legendary`). Read it first: check for names, contact info, or anything that shouldn't be on a school page. The page says how many ideas are waiting.
- Limit: approval sticks to the issue, not to its text. The author can still edit an approved idea, and the page picks up the new text on the next run. If something looks off, open the issue's "edited" menu to see what changed, and remove the difficulty label to pull it.
- To hide an idea later: remove its difficulty label or its `idea` label, or close the issue. It leaves the page on the next run (issue events trigger one).
- Only bullets and form sections the parser knows are shown (problem, idea, next steps). Anything else in an issue body, such as a "Caution" bullet, stays on GitHub only.

## From idea to bounty
For whoever has triage rights. Students pick their own job from the four in the README; nothing here is graded or counted.

1. Open [ideas, most votes first](https://github.com/riverside-pirates/shipyard/issues?q=is%3Aissue+is%3Aopen+label%3Aidea+label%3Aeasy%2Cmedium%2Chard%2Clegendary+-label%3Abounty+sort%3Areactions-%2B1-desc).
2. On the idea you pick, add `bounty` and `available`, and add acceptance criteria in a comment. It now shows under [open bounties](https://github.com/riverside-pirates/shipyard/issues?q=is%3Aissue+is%3Aopen+label%3Abounty+no%3Aassignee).
3. When a student claims it in a comment, assign them and swap `available` for `claimed`.
4. No pull request after five class days: check in with the student. If they hand it back, unassign them and swap `claimed` for `available`. No penalty.

Keep a few `easy` bounties open, each small enough for one class period.

A bounty filed straight from the Bounty form gets only `bounty` and `available`, so it stays off the site and the map. To show it there, add `idea`, a difficulty label, and `### Problem` and `### Start small` sections in plain text (the site does not render markdown).

## Labels and filters
Difficulty and status filters come from `labels.json` (`difficulty` and `status` lists), passed through the feed. Edit `labels.json`, then make the same change on GitHub. An idea with no status label shows as "not a bounty yet". The `idea` label name is `IDEA_LABEL` in `scripts/feed.py`. The `kind` list records the `idea` and `bounty` labels so the file matches GitHub; the feed does not read it.

## Run locally
```
python -m unittest discover -s tests
python scripts/feed.py          # optional: set GITHUB_TOKEN to avoid rate limits
python map/build_map.py
python scripts/validate.py
python -m http.server -d site 8000
```
To test under a sub-path, serve a folder that contains `site/` renamed `shipyard/`, and open `/shipyard/`.

## Deployment
One-time, by a repo admin: Settings > Pages > Source: **GitHub Actions**. After that the workflow builds and deploys with `GITHUB_TOKEN` (`contents: read`, plus `pages: write` and `id-token: write` on the deploy job only). No secrets reach the browser.

## If something fails
- GitHub API down or rate-limited: the generator retries, then fails the run without writing. The previously deployed site stays up. Re-run from Actions > Idea Incubator > Run workflow, or wait for the next scheduled run.
- Feed missing or invalid in the browser: the page shows an error and a link to the issues on GitHub.
- A malformed issue body: that issue still appears with title, labels and state; unreadable fields are left out.
- The footer shows when the feed was generated.
- GitHub pauses scheduled workflows after 60 days with no repo activity. Issue events and manual runs still work; re-enable the schedule from the Actions tab.
