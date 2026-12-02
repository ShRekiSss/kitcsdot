import unittest

from core.gsi_parser import GSITracker

ME = "76561198000000001"
FRIEND = "76561198000000002"


def payload(phase="live", ct=2, t=1, round_no=3):
    return {
        "map": {
            "name": "de_mirage", "mode": "competitive", "phase": phase,
            "round": round_no,
            "team_ct": {"score": ct}, "team_t": {"score": t},
        },
        "player": {
            "steamid": ME, "name": "Me", "team": "CT",
            "match_stats": {"kills": 8, "deaths": 2, "assists": 1, "damage": 900, "score": 30},
            "weapons": {"weapon_ak47": {"name": "AK-47", "kills": 5}},
        },
        "allplayers": {
            FRIEND: {"name": "Friend", "team": "T",
                     "match_stats": {"kills": 4, "deaths": 7, "assists": 0, "damage": 500, "score": 10}},
        },
    }


class TestGSIParser(unittest.TestCase):
    def setUp(self):
        self.matches = []
        self.live = []
        self.tracker = GSITracker(
            {ME: "Team A", FRIEND: "Team B"},
            self.matches.append,
            on_players=self.live.append,
            my_steam_id=ME,
        )

    def test_live_info(self):
        self.tracker.handle(payload())
        self.assertTrue(self.live)
        info = self.live[-1]
        self.assertEqual(info["map"], "de_mirage")
        self.assertEqual((info["ct"], info["t"]), (2, 1))
        self.assertEqual(info["round"], 3)
        players = {p["steam_id"]: p for p in info["players"]}
        self.assertEqual(len(players), 2)
        self.assertTrue(players[ME]["me"])
        self.assertEqual(players[ME]["team"], "Team A")
        self.assertEqual(players[FRIEND]["team"], "Team B")

    def test_finalize_on_gameover(self):
        self.tracker.handle(payload())
        self.tracker.handle(payload(phase="gameover"))
        self.assertEqual(len(self.matches), 1)
        match = self.matches[0]
        self.assertEqual(match.game, "cs2")
        self.assertEqual(match.score, "2:1")
        self.assertEqual(match.winner, "CT")
        self.assertEqual(set(match.teams), {"Team A", "Team B"})
        self.assertEqual(len(match.players), 2)

        me = next(p for p in match.players if p.steam_id == ME)
        self.assertTrue(me.won)
        self.assertEqual(me.kills, 8)
        self.assertAlmostEqual(me.adr, 300.0)  # 900 / 3 раунда

    def test_no_duplicate_finalize(self):
        self.tracker.handle(payload())
        self.tracker.handle(payload(phase="gameover"))
        self.tracker.handle(payload(phase="gameover"))
        self.assertEqual(len(self.matches), 1)

    def test_gameover_without_match(self):
        self.tracker.handle(payload(phase="gameover"))
        self.assertEqual(self.matches, [])

    def test_rounds_take_max(self):
        self.tracker.handle(payload(round_no=5))
        self.tracker.handle(payload(round_no=2))
        self.assertEqual(self.tracker.current["round"], 5)


if __name__ == "__main__":
    unittest.main()
