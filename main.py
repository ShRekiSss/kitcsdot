"""Точка входа лаучера статистики Dota 2 / CS2."""
import ctypes
import os
import sys

# Делаем окно чётким при масштабировании Windows (125%, 150%).
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import LauncherApp

if __name__ == "__main__":
    LauncherApp().mainloop()
