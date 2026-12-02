import unittest

from core.analyzer import format_duration, head_to_head, team_summaries
from core.models import Match, PlayerStats


def make_match(mid, teams, winner, k=10, d=5, a=3):
    players = []
    for i, team in enumerate(teams):
        players.append(PlayerStats(steam_id=str(i), team=team, kills=k, deaths=d, assists=a, damage=100))
    return Match(id=mid, game="dota", date=f"2026-01-0{mid}", teams=teams,
                 winner=winner, players=players)


class TestAnalyzer(unittest.TestCase):
    def setUp(self):
        self.matches = [
            make_match(1, ["A", "B"], "A"),
            make_match(2, ["A", "B"], "B"),
            make_match(3, ["A", "C"], "A", k=4, d=1, a=2),
            make_match(4, ["A"], "A"),  # не между командами
        ]

    def test_team_summaries(self):
        s = team_summaries(self.matches)
        self.assertEqual(s["A"].matches, 3)
        self.assertEqual(s["A"].wins, 2)
        self.assertEqual(s["A"].losses, 1)
        self.assertAlmostEqual(s["A"].winrate, 66.7)
        self.assertEqual(s["B"].matches, 2)
        self.assertEqual(s["B"].wins, 1)
        # матч с одной командой не учитывается
        self.assertNotIn("__none__", s)

    def test_game_filter(self):
        self.assertEqual(team_summaries(self.matches, game="cs2"), {})

    def test_head_to_head(self):
        h2h = head_to_head(self.matches, "A", "B")
        self.assertEqual(h2h["total"], 2)
        self.assertEqual(h2h["wins"], {"A": 1, "B": 1})
        self.assertEqual(h2h["matches"][0].id, 2)  # сортировка по дате desc

    def test_format_duration(self):
        self.assertEqual(format_duration(0), "00:00")
        self.assertEqual(format_duration(125), "02:05")


if __name__ == "__main__":
    unittest.main()
