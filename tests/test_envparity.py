import unittest

from envparity import check, parse_env

EXAMPLE = "A=\nB=\nexport C=1\n# comment\n"


class ParseTests(unittest.TestCase):
    def test_quotes_comments_export(self):
        vals, dups = parse_env('export A="x # y"\nB=1 # note\nC=\'q\'\nA=2\n')
        self.assertEqual(vals, {"A": "2", "B": "1", "C": "q"})
        self.assertEqual(dups, ["A"])


class CheckTests(unittest.TestCase):
    def test_missing_fails(self):
        report, failed = check(EXAMPLE, "A=1\nB=2\n")
        self.assertEqual(report["missing"], ["C"])
        self.assertTrue(failed)

    def test_extra_only_fails_when_strict(self):
        _, failed = check(EXAMPLE, "A=1\nB=2\nC=3\nD=4\n")
        self.assertFalse(failed)
        _, failed = check(EXAMPLE, "A=1\nB=2\nC=3\nD=4\n", strict=True)
        self.assertTrue(failed)

    def test_ignore_and_require_values(self):
        report, failed = check(EXAMPLE, "A=\nB=2\n", ignore=["C"], require_values=True)
        self.assertEqual(report["empty"], ["A"])
        self.assertTrue(failed)

    def test_ok(self):
        _, failed = check(EXAMPLE, "A=1\nB=2\nC=3\n")
        self.assertFalse(failed)


if __name__ == "__main__":
    unittest.main()
