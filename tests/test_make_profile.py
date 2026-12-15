"""Tests for tools/make_profile.py. Run with: python -m unittest discover -s tests"""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import make_profile  # noqa: E402

CATALOGUE = make_profile.read_catalogue(os.path.join(HERE, "fixtures", "catalogue.json"))


class ListsTest(unittest.TestCase):
    def setUp(self):
        self.text = make_profile.lists(CATALOGUE)

    def test_categories_in_order(self):
        heads = [l for l in self.text.splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## Lessons", "## Games", "## Tools", "## Make your own"])

    def test_rows_and_links(self):
        self.assertIn("| **LIT: Lessons In Typing** | Learn to touch type, one lesson at a time. | "
                      "[Play](https://faya.togetherings.org/lit/) · [Code](https://github.com/togetherings-org/lit) |",
                      self.text)
        self.assertIn("[Try it](https://faya.togetherings.org/talking-pages/)", self.text)       # a tool
        self.assertIn("[Learn more](https://faya.togetherings.org/edugame-hub/)", self.text)     # a listing
        self.assertIn("| **Wiki BLAZE** |", self.text)
        self.assertNotIn("[Play](https://faya.togetherings.org/wiki-blaze/", self.text)          # no site of its own

    def test_server_games_note(self):
        self.assertIn("Wiki BLAZE, BeaconHunt, and Smoke Signals play on an Edugame Hub server.", self.text)

    def test_join(self):
        self.assertEqual(make_profile.join(["A"]), "A")
        self.assertEqual(make_profile.join(["A", "B"]), "A and B")
        self.assertEqual(make_profile.join(["A", "B", "C"]), "A, B, and C")

    def test_pipes_are_escaped(self):
        cat = {"items": [{"category": "game", "title": {"en": "X"}, "description": {"en": "a | b"},
                          "repo_url": "https://github.com/x/x"}]}
        self.assertIn("a \\| b", make_profile.lists(cat))


class PageTest(unittest.TestCase):
    def test_only_the_part_between_the_markers_changes(self):
        page = "# Top\n\nHand-written.\n\n%s\nold lists\n%s\n\n## Plans\n\nAlso by hand.\n" % (
            make_profile.START, make_profile.END)
        new = make_profile.update(page, CATALOGUE)
        self.assertTrue(new.startswith("# Top\n\nHand-written.\n\n" + make_profile.START))
        self.assertTrue(new.endswith(make_profile.END + "\n\n## Plans\n\nAlso by hand.\n"))
        self.assertNotIn("old lists", new)
        self.assertEqual(make_profile.update(new, CATALOGUE), new)         # running it again changes nothing

    def test_markers_are_needed(self):
        with self.assertRaises(SystemExit):
            make_profile.update("# No markers\n", CATALOGUE)

    def test_check_says_when_its_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "README.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("%s\nold\n%s\n" % (make_profile.START, make_profile.END))
            self.assertEqual(make_profile.main(["--check", "--readme", path, "--catalogue",
                                                os.path.join(HERE, "fixtures", "catalogue.json")]), 1)


if __name__ == "__main__":
    unittest.main()
