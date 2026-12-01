"""Точка входа лаучера статистики Dota 2 / CS2."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import LauncherApp

if __name__ == "__main__":
    LauncherApp().mainloop()
