"""Автоматический поиск Steam и локальных аккаунтов."""
from __future__ import annotations

import os
import subprocess
from typing import List, Tuple

STEAM_KEYS = [
    (r"Software\Valve\Steam", "SteamPath"),
    (r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
    (r"SOFTWARE\Valve\Steam", "InstallPath"),
]

CANDIDATES = [
    r"C:\Program Files (x86)\Steam\steam.exe",
    r"C:\Program Files\Steam\steam.exe",
    r"D:\Steam\steam.exe",
    r"D:\Program Files\Steam\steam.exe",
    r"E:\Steam\steam.exe",
]


def find_steam() -> str:
    """Ищет steam.exe в реестре Windows и стандартных путях."""
    try:
        import winreg  # type: ignore
        roots = [winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE]
        for root in roots:
            for subkey, value in STEAM_KEYS:
                try:
                    with winreg.OpenKey(root, subkey) as key:
                        folder, _ = winreg.QueryValueEx(key, value)
                        exe = os.path.join(str(folder), "steam.exe")
                        if os.path.exists(exe):
                            return exe
                except OSError:
                    continue
    except ImportError:
        pass

    for path in CANDIDATES:
        if os.path.exists(path):
            return path
    return ""


def local_accounts(steam_path: str) -> List[Tuple[str, str, str]]:
    """Возвращает (SteamID64, AccountName, PersonaName) из loginusers.vdf."""
    if not steam_path:
        return []
    vdf = os.path.join(os.path.dirname(steam_path), "userdata", "loginusers.vdf")
    if not os.path.exists(vdf):
        return []
    try:
        with open(vdf, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except OSError:
        return []

    accounts: List[Tuple[str, str, str]] = []
    sid, account, persona, pending = "", "", "", ""
    for raw in lines:
        line = raw.strip()
        if sid:
            if line == "}":
                accounts.append((sid, account, persona))
                sid, account, persona = "", "", ""
            elif line.startswith('"AccountName"'):
                account = _vdf_value(line)
            elif line.startswith('"PersonaName"'):
                persona = _vdf_value(line)
            continue
        # SteamID может стоять на одной строке с "{", а может — строкой выше.
        if line == "{" and pending:
            sid, account, persona, pending = pending, "", "", ""
        elif line.endswith("{"):
            key = line[:-1].strip().strip('"')
            if key.isdigit() and len(key) >= 17:
                sid, account, persona, pending = key, "", "", ""
        elif line.startswith('"') and line.endswith('"'):
            key = line.strip('"')
            if key.isdigit() and len(key) >= 17:
                pending = key
            else:
                pending = ""
    return accounts


def _vdf_value(line: str) -> str:
    parts = line.split('"')
    return parts[3] if len(parts) > 3 else ""


def is_steam_running() -> bool:
    """Проверяет, запущен ли steam.exe через tasklist."""
    try:
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq steam.exe"],
            capture_output=True, text=True, timeout=8,
        )
        return "steam.exe" in (result.stdout or "").lower()
    except Exception:
        return False


def ensure_steam(steam_path: str) -> bool:
    """Если Steam не запущен — открывает его. Возвращает True, если запустили."""
    if is_steam_running():
        return False
    if steam_path and os.path.exists(steam_path):
        subprocess.Popen([steam_path], close_fds=True)
        return True
    return False
