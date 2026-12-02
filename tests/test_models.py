import unittest

from core.models import Match, PlayerStats, TeamSummary


class TestModels(unittest.TestCase):
    def test_kda(self):
        p = PlayerStats(kills=10, deaths=2, assists=5)
        self.assertEqual(p.kda, 7.5)
        self.assertEqual(PlayerStats(kills=1, deaths=0).kda, 1.0)

    def test_roundtrip(self):
        match = Match(
            id="dota_1", game="dota", date="2026-01-01", teams=["A", "B"],
            winner="A", score="", source="opendota",
            players=[PlayerStats(name="p1", team="A", kills=3, deaths=1, assists=2)],
        )
        restored = Match.from_dict(match.to_dict())
        self.assertEqual(restored.id, "dota_1")
        self.assertEqual(restored.teams, ["A", "B"])
        self.assertEqual(restored.players[0].kills, 3)
        # поле kda не должно ломать восстановление
        self.assertAlmostEqual(restored.players[0].kda, 5.0)

    def test_team_summary(self):
        s = TeamSummary("A", matches=4, wins=3)
        self.assertEqual(s.winrate, 75.0)
        self.assertEqual(TeamSummary("B").winrate, 0.0)


if __name__ == "__main__":
    unittest.main()
