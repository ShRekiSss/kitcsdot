import unittest


class TestUIImports(unittest.TestCase):
    def test_modules_import(self):
        import ui.app  # noqa: F401
        import ui.components  # noqa: F401
        import ui.page_dashboard  # noqa: F401
        import ui.tab_live  # noqa: F401
        import ui.tab_matches  # noqa: F401
        import ui.tab_settings  # noqa: F401
        import ui.tab_stats  # noqa: F401
        import ui.tab_teams  # noqa: F401
        import ui.theme  # noqa: F401

    def test_theme_tokens(self):
        from ui import theme
        for name in ("BG", "SURFACE", "ACCENT", "FG", "MUTED", "GREEN", "RED"):
            self.assertTrue(getattr(theme, name).startswith("#"))

    def test_dashboard_class(self):
        from ui.page_dashboard import DashboardPage
        self.assertTrue(callable(DashboardPage))


if __name__ == "__main__":
    unittest.main()
