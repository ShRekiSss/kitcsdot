import os
import tempfile
import unittest

from core import storage
from core.models import Match, PlayerStats


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "matches.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty(self):
        self.assertEqual(storage.load_matches(self.path), [])

    def test_save_load(self):
        matches = [Match(id="1", game="dota", players=[PlayerStats(name="x", kills=2)])]
        storage.save_matches(matches, self.path)
        loaded = storage.load_matches(self.path)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].id, "1")
        self.assertEqual(loaded[0].players[0].kills, 2)

    def test_upsert_replace_and_append(self):
        matches = [Match(id="1", game="dota", score="old")]
        storage.upsert_match(matches, Match(id="1", game="dota", score="new"))
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].score, "new")
        storage.upsert_match(matches, Match(id="2", game="cs2"))
        self.assertEqual(len(matches), 2)

    def test_corrupt_file(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not json")
        self.assertEqual(storage.load_matches(self.path), [])


if __name__ == "__main__":
    unittest.main()
