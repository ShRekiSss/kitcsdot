import json
import os
import tempfile
import unittest

from core import config


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "config.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_defaults_created(self):
        cfg = config.load_config(self.path)
        self.assertTrue(os.path.exists(self.path))
        self.assertEqual(cfg["cs2_app_id"], 730)
        self.assertEqual(len(cfg["teams"]), 2)
        self.assertIn("gsi", cfg)

    def test_merge_partial(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"steam_api_key": "abc", "gsi": {"port": 40000}}, f)
        cfg = config.load_config(self.path)
        self.assertEqual(cfg["steam_api_key"], "abc")
        self.assertEqual(cfg["gsi"]["port"], 40000)
        # недостающие ключи подтянулись из умолчаний
        self.assertEqual(cfg["gsi"]["path"], "/cs2")
        self.assertEqual(cfg["ui"]["refresh_seconds"], 30)

    def test_save(self):
        cfg = config.load_config(self.path)
        cfg["my_steam_id"] = "123"
        config.save_config(cfg, self.path)
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["my_steam_id"], "123")

    def test_corrupt_falls_back(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("broken")
        cfg = config.load_config(self.path)
        self.assertEqual(cfg["dota_app_id"], 570)


if __name__ == "__main__":
    unittest.main()
