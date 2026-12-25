"""The API contract test (Level 13 Architect): openapi.json lists every real route with the app's version. Fix drift with
python tools/contract.py after an update (day 11 shows how). CareerByteCode Team."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.contract import check   # noqa: E402


class ContractTest(unittest.TestCase):
    def test_openapi_matches_the_app(self):
        c = check()
        self.assertEqual(c["missing"], [], "routes the app has but openapi.json does not list")
        self.assertEqual(c["extra"], [], "routes openapi.json lists but the app does not have")
        self.assertEqual(c["version"][0], c["version"][1], "openapi.json version differs from the code")


if __name__ == "__main__":
    unittest.main()
