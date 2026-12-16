import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import feed, validate

LABELS = {"difficulty": [{"name": "easy"}, {"name": "hard"}], "status": [{"name": "available"}]}
SEEDED = """- **Pitched by:** a student and Mr. B
- **Problem:** I need to know what's due.
- **Twist from Mr. B:** Pull dates from course repos. Ask @octocat or a@b.com.
- **Start small:** One page.

_From the brainstorm._"""
FORM = "### What to improve\n\nthe thing\n\n### Why it matters\n\nbecause\n\n### Proposed approach\n\n_No response_"


class T(unittest.TestCase):
    def test_seeded(self):
        p = feed.parse_body(SEEDED)
        self.assertEqual(p["problem"], "I need to know what's due.")
        self.assertEqual(p["next"], "One page.")
        self.assertNotIn("octocat", p["idea"]); self.assertNotIn("a@b.com", p["idea"])
        self.assertNotIn("Pitched", str(p)); self.assertNotIn("a student and", str(p))

    def test_form(self):
        p = feed.parse_body(FORM)
        self.assertEqual(p, {"idea": "the thing", "problem": "because"})

    def test_malformed(self):
        for b in (None, "", "garbage \x00 ###", "- **Problem:**"):
            self.assertIsInstance(feed.parse_body(b), dict)

    def test_issue_and_feed(self):
        issue = {"number": 3, "title": "Idea: Dock", "html_url": "https://github.com/o/r/issues/3", "state": "open",
                 "labels": [{"name": "idea"}, {"name": "hard"}], "body": SEEDED,
                 "user": {"login": "secret"}, "assignees": [{"login": "x"}]}
        f = feed.build([issue], LABELS)
        self.assertEqual(f["ideas"][0]["title"], "Dock")
        self.assertEqual(f["ideas"][0]["difficulty"], "hard")
        self.assertIsNone(f["ideas"][0]["status"])
        self.assertNotIn("secret", str(f))
        f["repo"] = "o/r"
        self.assertEqual(validate.check_feed(f), [])
        del f["ideas"][0]["url"]
        self.assertTrue(validate.check_feed(f))

    def test_review_step(self):
        mk = lambda n, labels: {"number": n, "title": f"Idea: {n}", "html_url": f"https://github.com/o/r/issues/{n}", "state": "open",
                                "labels": [{"name": l} for l in labels], "body": "### What to improve\n\nMy name is Sam Student"}
        f = feed.build([mk(1, ["idea"]), mk(2, ["idea", "easy"]), mk(3, ["idea", "available"])], LABELS)
        self.assertEqual([i["number"] for i in f["ideas"]], [2])          # only the one with a difficulty label
        self.assertEqual((f["pending_review"], f["source_issue_count"]), (2, 3))
        f["repo"] = "o/r"
        self.assertEqual(validate.check_feed(f), [])
        f["ideas"][0]["difficulty"] = None
        self.assertTrue(any("without review" in e for e in validate.check_feed(f)))
        f["ideas"][0].update(difficulty="easy", user={"login": "x"})
        self.assertTrue(any("identity" in e for e in validate.check_feed(f)))
        f["filters"] = {}
        self.assertTrue(any("filters.status" in e for e in validate.check_feed(f)))

    def test_italic_line_in_form_answer(self):
        p = feed.parse_body("### What to improve\n\nfirst line\n_really_\nlast line\n\n### Why it matters\n\n_No response_")
        self.assertEqual(p, {"idea": "first line\n_really_\nlast line"})

    def test_bullets_inside_a_form_answer_stay_text(self):
        p = feed.parse_body("### Proposed approach\n\nPlan:\n- **Step 1:** build the page\n- **Problem:** not a field here\n\n### What to improve\n\nsearch")
        self.assertEqual(p, {"next": "Plan:\n- **Step 1:** build the page\n- **Problem:** not a field here", "idea": "search"})

    def test_unknown_form_section_is_dropped_whole(self):
        p = feed.parse_body("### What to improve\n\nsearch\n\n### Your name\n\nSam Student")
        self.assertEqual(p, {"idea": "search"})

    def test_pitched_by_never_leaks(self):
        for body in ("- **Problem:** slow\n- **Pitched by**: Sam Student\n- **Idea:** packs",          # colon outside the bold
                     "- **Problem:** slow\n- Pitched by Sam Student\n- **Idea:** packs",               # plain list item
                     "- **Problem:** slow\nPitched by: Sam Student\n- **Idea:** packs",                # bare line
                     "- **Problem:** slow\n- **Pitched by:**\n  Sam Student\n- **Idea:** packs",       # name on the next line
                     "### Why it matters\n\nslow\npitched by Sam Student\n\n### What to improve\n\npacks"):
            p = feed.parse_body(body)
            self.assertNotIn("Sam", str(p), body)
            self.assertEqual((p["problem"], p["idea"]), ("slow", "packs"), body)

    def test_links(self):
        self.assertTrue(validate.check_links('<a href="/abs.css">'))
        self.assertEqual(validate.check_links('<a href="#x"><a href="https://github.com/x">'), [])


unittest.main() if __name__ == "__main__" else None
