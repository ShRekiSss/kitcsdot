import unittest

from core import opendota
from core.http_client import steam32_to_steam64


DETAILS = {
    "match_id": 123,
    "radiant_win": True,
    "duration": 3000,
    "start_time": 1700000000,
    "game_mode_name": "All Pick",
    "players": [
        {"account_id": 111, "player_slot": 0, "personaname": "Radiant Guy",
         "kills": 10, "deaths": 2, "assists": 5, "hero_id": 1,
         "gold_per_min": 600, "xp_per_min": 700, "hero_damage": 20000},
        {"account_id": 222, "player_slot": 128, "personaname": "Dire Guy",
         "kills": 3, "deaths": 8, "assists": 1, "hero_id": 2,
         "gold_per_min": 300, "xp_per_min": 350, "hero_damage": 8000},
    ],
}


class TestOpenDota(unittest.TestCase):
    def setUp(self):
        opendota._hero_names_cache = {1: "Anti-Mage", 2: "Axe"}
        self.team_map = {steam32_to_steam64(111): "Team A"}

    def test_build_match(self):
        match = opendota.build_dota_match(DETAILS, self.team_map)
        self.assertEqual(match.id, "dota_123")
        self.assertEqual(match.game, "dota")
        self.assertEqual(match.duration_sec, 3000)
        self.assertEqual(match.winner, "Radiant")
        self.assertEqual(match.teams, ["Team A"])
        self.assertEqual(len(match.players), 2)

        radiant = match.players[0]
        self.assertEqual(radiant.team, "Team A")
        self.assertEqual(radiant.hero, "Anti-Mage")
        self.assertEqual(radiant.name, "Radiant Guy")
        self.assertTrue(radiant.won)
        self.assertEqual(radiant.gpm, 600)

        dire = match.players[1]
        self.assertEqual(dire.team, "")
        self.assertFalse(dire.won)

    def test_steam_id_mapping(self):
        match = opendota.build_dota_match(DETAILS, self.team_map)
        self.assertEqual(match.players[0].steam_id, steam32_to_steam64(111))


if __name__ == "__main__":
    unittest.main()
