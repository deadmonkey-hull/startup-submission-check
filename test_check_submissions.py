import json
import unittest
from pathlib import Path

from check_submissions import check

SUBMISSIONS = json.loads(Path(__file__).with_name("submissions.json").read_text(encoding="utf-8"))


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.complete, self.incomplete, self.duplicate = check(SUBMISSIONS)

    def test_complete_goes_to_review(self):
        self.assertEqual(self.complete["status"], "ready_for_review")
        self.assertEqual(self.complete["problems"], [])

    def test_missing_stage_is_named(self):
        self.assertEqual(self.incomplete["status"], "needs_information")
        self.assertEqual(self.incomplete["problems"], [{"field": "development_stage", "problem": "missing"}])

    def test_duplicate_points_to_the_first_one(self):
        self.assertEqual(self.duplicate["status"], "possible_duplicate")
        self.assertEqual(self.duplicate["duplicate_of"], "sub-001")
        self.assertEqual(self.duplicate["matched_on"], ["domain", "name"])

    def test_reviewer_never_sees_badge_interest(self):
        self.assertNotIn("badge_interest", json.dumps(check(SUBMISSIONS)))

    def test_empty_websites_are_not_duplicates(self):
        a = {**SUBMISSIONS[0], "website": ""}
        b = {**SUBMISSIONS[1], "website": ""}
        self.assertEqual([r["duplicate_of"] for r in check([a, b])], [None, None])


if __name__ == "__main__":
    unittest.main()
