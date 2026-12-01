"""Открытие нужных страниц Steam в браузере."""
from __future__ import annotations

import webbrowser

URLS = {
    "api_key": "https://steamcommunity.com/dev/apikey",
    "profile": "https://steamcommunity.com/my/profile",
    "steamid": "https://steamcommunity.com/dev/steamid",
}


def open_page(name: str) -> str:
    url = URLS.get(name, "")
    if url:
        webbrowser.open(url)
    return url


def open_api_key() -> str:
    return open_page("api_key")


def open_profile() -> str:
    return open_page("profile")
