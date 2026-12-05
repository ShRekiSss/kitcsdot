"""Тесты конкурсных модулей А, Б и В."""
import os
import tempfile
import unittest

from contest import analytics, cleaning, demo_data, excel_report, pptx_report, tech, tournament
from contest.demo_data import TEAMS


class TestDemoAndCleaning(unittest.TestCase):
    def test_demo_and_cleaning(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = demo_data.generate_demo(tmp)
            self.assertEqual(len(paths), 4)
            for path in paths.values():
                self.assertTrue(os.path.exists(path))

            data = cleaning.clean_dataset(paths)
            report = data["report"]
            self.assertGreater(report["participants_duplicates"], 0)
            self.assertGreater(report["matches_duplicates"], 0)
            self.assertEqual(len(data["participants"]), 16)
            self.assertEqual(len(data["matches"]), 24)
            self.assertEqual(cleaning.duration_seconds("35:10"), 2110)
            self.assertEqual(cleaning.duration_seconds(" 42 "), 2520)

    def test_analytics_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = demo_data.generate_demo(tmp)
            metrics = analytics.analyze(cleaning.clean_dataset(paths))
            self.assertEqual(metrics["participants"], 16)
            self.assertEqual(metrics["teams"], 8)
            self.assertEqual(metrics["matches"], 24)
            self.assertEqual(len(metrics["top_longest"]), 5)
            self.assertTrue(metrics["matches_by_hour"])
            self.assertTrue(metrics["incidents_by_type"])
            self.assertTrue(metrics["viewer_dynamics"])
            self.assertIn("Участников", analytics.summary_text(metrics))


class TestBrackets(unittest.TestCase):
    def test_single_elimination(self):
        bracket = tournament.make_bracket(TEAMS, "Single Elimination")
        self.assertEqual(sum(len(pairs) for _, pairs in bracket), 7)
        self.assertEqual(len(bracket), 3)

    def test_double_elimination(self):
        bracket = tournament.make_bracket(TEAMS, "Double Elimination")
        self.assertGreater(sum(len(pairs) for _, pairs in bracket), 7)

    def test_round_robin(self):
        bracket = tournament.make_bracket(TEAMS, "Round Robin")
        self.assertEqual(sum(len(pairs) for _, pairs in bracket), 28)


class TestOfficeFiles(unittest.TestCase):
    def test_excel_and_presentation_open(self):
        from openpyxl import load_workbook
        from pptx import Presentation

        with tempfile.TemporaryDirectory() as tmp:
            paths = demo_data.generate_demo(os.path.join(tmp, "demo"))
            data = cleaning.clean_dataset(paths)
            metrics = analytics.analyze(data)

            xlsx = excel_report.build_excel(data, metrics, os.path.join(tmp, "report.xlsx"))
            wb = load_workbook(xlsx)
            self.assertIn("Сводка", wb.sheetnames)
            self.assertIn("Топ-5 матчей", wb.sheetnames)
            self.assertGreater(len(wb["Сводные таблицы"]._charts), 0)

            pptx = pptx_report.build_presentation(metrics, os.path.join(tmp, "slides.pptx"))
            prs = Presentation(pptx)
            self.assertEqual(len(prs.slides), 5)

    def test_tournament_and_tech_documents(self):
        from docx import Document

        with tempfile.TemporaryDirectory() as tmp:
            params = {"name": "Кубок Профессионалов", "discipline": "CS2",
                      "format": "Single Elimination", "teams": TEAMS}
            paths = tournament.build_package(params, os.path.join(tmp, "module_a"))
            self.assertEqual(len(paths), 4)
            for path in paths.values():
                self.assertTrue(os.path.exists(path))
            doc = Document(paths["regulation"])
            self.assertTrue(any("ПОЛОЖЕНИЕ" in p.text for p in doc.paragraphs))

            forms = tech.build_forms(
                os.path.join(tmp, "module_v"),
                [{"number": 1, "equipment": "ПК", "condition": "исправно"}],
                {"fault": "Сбой драйвера"}, "01:23")
            self.assertEqual(len(forms), 4)
            for path in forms.values():
                self.assertTrue(os.path.exists(path))
            self.assertEqual(tech.format_elapsed(83), "01:23")


if __name__ == "__main__":
    unittest.main()
