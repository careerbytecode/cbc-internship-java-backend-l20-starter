"""Level 15 Innovator: 6 tests for your own idea (Try other values), against your real server. Run: python tools/run_tests.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.idea import Server, fields, install, practice, scored, values_for   # after the sys.path line, so Python finds tools/


class IdeaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        install(); cls.s = Server().__enter__(); cls.x = practice(1)[0][0]; cls.f = fields()[0]

    @classmethod
    def tearDownClass(cls):
        cls.s.__exit__()

    def test_tries_other_values(self):
        st, r = self.s.post("/api/whatif", {"input": self.x, "field": self.f})
        self.assertEqual(st, 200); self.assertTrue(r["tries"]); self.assertNotIn(self.x[self.f], [t["value"] for t in r["tries"]])

    def test_changed_first(self):
        tries = self.s.post("/api/whatif", {"input": self.x, "field": self.f})[1]["tries"]
        flags = [t["changed"] for t in tries]; self.assertEqual(flags, sorted(flags, reverse=True))

    def test_rank_every_field(self):
        r = self.s.post("/api/whatif", {"input": self.x})[1]["rank"]; self.assertEqual(sorted(x["field"] for x in r), sorted(fields()))

    def test_bad_requests_are_400(self):
        for body in ({"input": self.x, "field": "nope"}, {"input": {}, "field": self.f}, {"input": self.x, "limit": 11}):
            self.assertEqual(self.s.post("/api/whatif", body)[0], 400, body)

    def test_needs_the_key(self):
        self.assertEqual(self.s.post("/api/whatif", {"input": self.x, "field": self.f}, key=False)[0], 401)

    def test_rice_and_values(self):
        self.assertTrue(scored()[0][1].startswith("Try other values")); self.assertLessEqual(len(values_for(self.f, 5)), 5)


if __name__ == "__main__":
    unittest.main()
