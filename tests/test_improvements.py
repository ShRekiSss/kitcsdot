"""Тесты улучшенного бекенда и системы подсказок."""
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from core import config, http_client, opendota, storage
from core.gsi_parser import GSITracker
from core.gsi_server import GSIServer
from core.models import Match, PlayerStats
from tests.test_opendota import DETAILS


class FakeResponse:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return b'{"ok": true}'


class TestConfigImprovements(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "config.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_defaults_are_independent(self):
        first = config.load_config(self.path)
        first["gsi"]["port"] = 12345
        first["teams"][0]["name"] = "Changed"
        second = config.default_config()
        self.assertEqual(second["gsi"]["port"], 33000)
        self.assertEqual(second["teams"][0]["name"], "Команда A")

    def test_normalize_clamps_values(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"gsi": {"port": 99999, "path": "cs2"},
                       "opendota": {"matches_limit": 0},
                       "ui": {"refresh_seconds": 1}}, f)
        cfg = config.load_config(self.path)
        self.assertEqual(cfg["gsi"]["port"], 65535)
        self.assertEqual(cfg["gsi"]["path"], "/cs2")
        self.assertEqual(cfg["opendota"]["matches_limit"], 1)
        self.assertEqual(cfg["ui"]["refresh_seconds"], 5)

    def test_corrupt_config_is_backed_up(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("broken")
        cfg = config.load_config(self.path)
        self.assertEqual(cfg["dota_app_id"], 570)
        self.assertTrue(os.path.exists(self.path + ".corrupt"))

    def test_atomic_save_leaves_no_temp_files(self):
        cfg = config.load_config(self.path)
        config.save_config(cfg, self.path)
        leftovers = [n for n in os.listdir(self.tmp.name) if n.startswith(".kitcsdot-")]
        self.assertEqual(leftovers, [])


class TestStorageImprovements(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "matches.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_load_skips_bad_records_and_duplicates(self):
        good = Match(id="1", game="dota", players=[PlayerStats(name="x", kills=2)]).to_dict()
        bad_player = Match(id="2", game="dota").to_dict()
        bad_player["players"] = ["not a dict", {"name": "y", "kills": "oops"}]
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([good, good, bad_player, "junk", None], f)
        loaded = storage.load_matches(self.path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual([m.id for m in loaded], ["1", "2"])
        self.assertEqual(loaded[1].players[0].kills, 0)

    def test_add_matches_counts_changes(self):
        matches = [Match(id="1", score="old")]
        changed = storage.add_matches(matches, [
            Match(id="1", score="new"), Match(id="1", score="new"), Match(id="2")
        ])
        self.assertEqual(changed, 2)
        self.assertEqual(len(matches), 2)
        self.assertEqual(matches[0].score, "new")


class TestHttpClientRetries(unittest.TestCase):
    def test_retries_on_server_error(self):
        error = urllib.error.HTTPError("https://api.test", 503, "busy", {}, None)
        with patch("core.http_client.urllib.request.urlopen", side_effect=[error, FakeResponse()]) as request, \
                patch("core.http_client.time.sleep"):
            result = http_client.get_json("https://api.test", retries=1)
        self.assertEqual(result, {"ok": True})
        self.assertEqual(request.call_count, 2)

    def test_client_error_is_not_retried(self):
        error = urllib.error.HTTPError("https://api.test", 403, "forbidden", {}, None)
        with patch("core.http_client.urllib.request.urlopen", side_effect=error) as request:
            with self.assertRaises(http_client.HTTPClientError):
                http_client.get_json("https://api.test", retries=2)
        self.assertEqual(request.call_count, 1)


class TestOpenDotaBatch(unittest.TestCase):
    def setUp(self):
        opendota._hero_names_cache = {1: "Anti-Mage", 2: "Axe"}
        opendota.clear_cache()

    def test_known_matches_are_skipped(self):
        summary = [{"match_id": 1}, {"match_id": 2}]
        progress = []
        with patch.object(opendota, "fetch_player_matches", return_value=summary), \
                patch.object(opendota, "fetch_match_details",
                             side_effect=lambda mid: {**DETAILS, "match_id": mid}):
            found = opendota.fetch_recent(
                "76561198000000000", {}, limit=2, known_ids=["dota_1"],
                on_progress=lambda d, t: progress.append((d, t)),
            )
        self.assertEqual([m.id for m in found], ["dota_2"])
        self.assertEqual(progress, [(1, 1)])


class TestGSIImprovements(unittest.TestCase):
    def setUp(self):
        from tests.test_gsi_parser import payload
        self.payload = payload
        self.matches = []
        self.tracker = GSITracker({}, self.matches.append)

    def test_new_map_resets_score(self):
        self.tracker.handle(self.payload(ct=7, t=2))
        self.assertEqual(self.tracker.info["ct"], 7)
        data = self.payload(phase="warmup", ct=0, t=0, round_no=1)
        data["map"]["name"] = "de_dust2"
        self.tracker.handle(data)
        self.assertEqual(self.tracker.info["map"], "de_dust2")
        self.assertEqual((self.tracker.info["ct"], self.tracker.info["t"]), (0, 0))

    def test_malformed_stats_do_not_crash(self):
        from tests.test_gsi_parser import ME
        data = self.payload()
        data["player"]["match_stats"]["kills"] = "oops"
        self.tracker.handle(data)
        me = next(p for p in self.tracker.info["players"] if p["steam_id"] == ME)
        self.assertEqual(me["kills"], 0)


class TestGSIServerHardening(unittest.TestCase):
    def setUp(self):
        self.server = GSIServer(0, "cs2", lambda _p: None)
        self.server.start()

    def tearDown(self):
        self.server.stop()

    def test_path_is_normalized_and_wrong_path_rejected(self):
        self.assertEqual(self.server.path, "/cs2")
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.server.port}/other",
            data=b'{"x":1}', method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(caught.exception.code, 404)

    def test_health_endpoint(self):
        with urllib.request.urlopen(
            f"http://127.0.0.1:{self.server.port}/cs2", timeout=5
        ) as response:
            data = json.loads(response.read().decode("utf-8"))
        self.assertTrue(data["ok"])
        self.assertEqual(data["path"], "/cs2")


class TestFrozenPaths(unittest.TestCase):
    def test_exe_uses_appdata(self):
        import sys
        from core import paths
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(sys, "frozen", True, create=True), \
                    patch.dict(os.environ, {"APPDATA": tmp}):
                self.assertEqual(paths.user_data_dir(), os.path.join(tmp, "kitcsdot"))
            self.assertTrue(os.path.isdir(os.path.join(tmp, "kitcsdot")))


class TestSteamFirstRun(unittest.TestCase):
    def _app(self, cfg: dict):
        from ui.app import LauncherApp
        app = object.__new__(LauncherApp)
        app.cfg = cfg
        return app

    def test_first_run_launches_steam_not_browser(self):
        app = self._app({"steam_api_key": "", "first_run_browser_opened": False,
                         "steam_path": r"C:\Steam\steam.exe"})
        with patch("ui.app.config_module.save_config"), \
                patch("ui.app.steam_detect.ensure_steam", return_value=True) as ensure, \
                patch("webbrowser.open") as browser:
            app._maybe_start_steam()
        ensure.assert_called_once_with(r"C:\Steam\steam.exe")
        browser.assert_not_called()
        self.assertTrue(app.cfg["first_run_browser_opened"])

    def test_flag_prevents_repeat(self):
        app = self._app({"steam_api_key": "", "first_run_browser_opened": True,
                         "steam_path": r"C:\Steam\steam.exe"})
        with patch("ui.app.config_module.save_config") as save, \
                patch("ui.app.steam_detect.ensure_steam") as ensure:
            app._maybe_start_steam()
        ensure.assert_not_called()
        save.assert_not_called()


class TestContestVisibility(unittest.TestCase):
    def test_hidden_by_default(self):
        self.assertFalse(config.default_config()["ui"]["show_contest_modules"])
        cfg = config.normalize_config({"ui": {"show_contest_modules": True}})
        self.assertTrue(cfg["ui"]["show_contest_modules"])

    def test_apply_visibility_hides_nav_and_leaves_page(self):
        from ui.app import CONTEST_KEYS, LauncherApp

        class FakeItem:
            def __init__(self):
                self.mapped = True

            def winfo_ismapped(self):
                return self.mapped

            def pack(self, **_kwargs):
                self.mapped = True

            def pack_forget(self):
                self.mapped = False

        app = object.__new__(LauncherApp)
        app.cfg = {"ui": {"show_contest_modules": False}}
        app.current_page = "tournament"
        app.nav_buttons = {key: FakeItem() for key in CONTEST_KEYS}
        switched = []
        app.show_page = lambda page: switched.append(page)

        app.apply_contest_visibility()
        self.assertFalse(any(item.mapped for item in app.nav_buttons.values()))
        self.assertEqual(switched, ["dashboard"])

        app.cfg["ui"]["show_contest_modules"] = True
        app.apply_contest_visibility()
        self.assertTrue(all(item.mapped for item in app.nav_buttons.values()))


class TestHelpSystem(unittest.TestCase):
    def test_guide_and_keys(self):
        from ui import help as help_ui
        required = (
            "index", "nav_dashboard", "nav_settings", "kpi_matches",
            "steam_launch", "settings_api_key", "settings_my_steam_id", "settings_gsi_path",
            "act_fetch_dota", "matches_table", "live_banner",
        )
        for key in required:
            self.assertTrue(help_ui.text_for(key).strip())
        self.assertGreater(len(help_ui.GUIDE_STEPS), 5)
        self.assertEqual(help_ui.text_for("unknown", "fallback"), "fallback")


if __name__ == "__main__":
    unittest.main()
