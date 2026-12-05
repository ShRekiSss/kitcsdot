"""Полупрозрачные «?»-значки и всплывающие подсказки «где что искать».

Значки намеренно рисуются приглушённым цветом: они не отвлекают, но при
наведении мышкой показывают, в какой вкладке живёт нужная настройка или данные.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import theme

BADGE_FG = "#6d768d"   # «полупрозрачный» вид на тёмном фоне
BADGE_HOVER = theme.ACCENT

HELP: dict[str, str] = {
    "index": (
        "КУДА ИДТИ ЗА ДАННЫМИ\n\n"
        "• Обзор — KPI, форма последних матчей, быстрый запуск.\n"
        "• Живой матч — игроки CS2 из локального GSI-сервера.\n"
        "• Команды — составы и привязка Steam ID64.\n"
        "• Матчи — история и статистика игроков выбранного матча.\n"
        "• Статистика — winrate команд и личные встречи.\n"
        "• Турнир (А), Аналитика (Б), Техника (В) — модули конкурсного задания\n"
        "  «Технологии компьютерного спорта»: документы, Excel, презентации и отчёты.\n"
        "• Настройки — Steam.exe, API-ключ, Steam ID, GSI-порт и путь.\n\n"
        "Данные берутся из OpenDota (Dota 2), Steam Web API (CS2) и GSI (живой CS2)."
    ),
    "nav_dashboard": "Обзор: сводка по командам, последние матчи, быстрый запуск Dota 2 / CS2 и обновление статистики.",
    "nav_live": "Живой матч: подключённые игроки CS2, счёт, раунд и урон в реальном времени. Нужны запущенный GSI-сервер и установленный GSI-конфиг.",
    "nav_teams": "Команды: создайте команды и добавьте Steam ID64 игроков. Без этого матчи не попадают в сводку и личные встречи.",
    "nav_matches": "Матчи: полная история и статистика игроков. Выберите матч в верхней таблице — снизу откроется статистика.",
    "nav_stats": "Статистика: winrate/KDA команд и личные встречи (выберите две команды).",
    "nav_tournament": "Модуль А конкурсного задания: положение о турнире, сетка на 8 команд, смета, презентация спонсору и заявка. Все файлы — Word/Excel/PowerPoint.",
    "nav_contest_analytics": "Модуль Б: демо-данные пилотного турнира, очистка от дублей, сводные таблицы и диаграммы в Excel, презентация с выводами (до 5 слайдов).",
    "nav_tech": "Модуль В: чек-лист подготовки рабочего места, хронометраж устранения неисправности, акт техсостояния, отчёт и блиц-опрос по охране труда.",
    "contest_tournament": "Заполните параметры турнира и список из 8 команд, нажмите «Показать сетку», затем «Сформировать пакет документов». Файлы сохранятся в папке contest/турнир.",
    "contest_analytics": "Сначала создайте демо-данные, затем очистите и проанализируйте их, после чего сформируйте Excel-отчёт и презентацию. Файлы — в папке contest/аналитика.",
    "contest_tech": "Отметьте выполненные пункты подготовки, запустите хронометраж при диагностике неисправности, заполните отчёт и нажмите «Сформировать документы».",
    "ui_show_contest": "По умолчанию пункты «Турнир (А)», «Аналитика (Б)» и «Техника (В)» скрыты, чтобы не загромождать меню. Галочка применяется сразу — сохранять настройки не нужно.",
    "nav_settings": "Настройки: путь к Steam, Steam Web API-ключ, ваш Steam ID64, порт и путь GSI, лимит матчей Dota.",
    "kpi_matches": "Сколько матчей сохранено в matches.json (источники: OpenDota, Steam API, GSI). История — вкладка «Матчи».",
    "kpi_winrate": "Доля побед только в матчах, где участвуют две и более настроенные команды. Составы — вкладка «Команды».",
    "kpi_kda": "(Убийства + ассисты) / смерти по всем сохранённым матчам. Разбор по игрокам — вкладка «Матчи».",
    "kpi_live": "Игроки, которых сейчас видит локальный GSI-сервер CS2. Список — «Живой матч», порт — «Настройки» → GSI порт.",
    "act_launch_dota": "Запуск Dota 2 через steam.exe. Путь к Steam: «Настройки» → Steam.exe (кнопка «Найти Steam»).",
    "act_launch_cs2": "Запуск CS2. Для живой статистики сначала установите GSI-конфиг и перезапустите игру.",
    "act_fetch_dota": "Тянет последние матчи из OpenDota по вашему Steam ID. ID и лимит — «Настройки» → Ваш Steam ID / Лимит матчей Dota.",
    "act_fetch_cs2": "Пожизненная статистика CS2 из Steam Web API. Нужен API-ключ: «Настройки» → Steam Web API ключ или кнопка «Открыть API-ключ».",
    "act_refresh": "Обновляет обзор, историю матчей и статистику из уже загруженных данных.",
    "gsi_status": "Статус локального GSI-приёмника CS2. Порт и автозапуск меняются в «Настройки» → GSI.",
    "sidebar_gsi": "GSI-сервер слушает 127.0.0.1:<порт>/<путь>. Если выключен — проверьте «Настройки» → Запускать GSI-сервер при старте.",
    "recent": "Последние сохранённые матчи. Зелёный/красный квадрат — победа/поражение команды. Источник и счёт — во вкладке «Матчи».",
    "teams_winrate": "Winrate команд по матчам с двумя и более командами. Составы редактируются во вкладке «Команды».",
    "live_banner": "Нет активного матча, если CS2 не шлёт GSI-пакеты. Проверьте: GSI-сервер запущен, конфиг установлен, CS2 перезапущена.",
    "live_players": "Кто сейчас в матче: команда привязывается по Steam ID64 во вкладке «Команды». «Вы» — ваш Steam ID из Настроек.",
    "teams_table": "Двойной клик по строке команды добавляет игрока. Steam ID64 можно взять из «Настройки» → «Мой профиль / SteamID» или «Найти аккаунты Steam».",
    "steam_launch": "Запускает клиент Steam (не браузер). При первом запуске лаунчер сам стартует Steam, если API-ключ ещё не задан.",
    "settings_steam_path": "Путь к steam.exe. Обычно находится автоматически; кнопка «Найти Steam» ниже ищет в реестре Windows.",
    "settings_api_key": "Ключ создаётся на steamcommunity.com/dev/apikey. Кнопка «Открыть API-ключ» ниже откроет страницу. Без ключа CS2-статистика недоступна.",
    "settings_my_steam_id": "Ваш 17-значный SteamID64. Возьмите ссылку профиля или нажмите «Мой профиль / SteamID» / «Найти аккаунты Steam» ниже.",
    "settings_gsi_port": "Порт локального HTTP-приёмника CS2 (по умолчанию 33000). После смены нажмите «Перезапустить GSI» и переустановите GSI-конфиг.",
    "settings_gsi_path": "URL-путь, куда CS2 шлёт GSI-пакеты (по умолчанию /cs2). Должен совпадать с uri в gamestate_integration_launcher.cfg.",
    "settings_limit": "Сколько последних матчей Dota 2 запрашивать из OpenDota (1–500). Больше матчей — дольше загрузка.",
    "settings_autostart": "Поднимать GSI-сервер автоматически при запуске лаучера. Иначе его нужно включать вручную.",
    "matches_table": "Выберите строку матча — ниже покажется статистика его игроков. Фильтр сверху: Все / dota / cs2 / manual.",
    "matches_players": "Статистика игроков выбранного матча: KDA, урон, GPM/XPM (Dota), ADR/HS%/оружие (CS2).",
    "stats_summary": "Сводка по командам считается только по матчам с двумя и более привязанными командами.",
    "stats_h2h": "Личные встречи: выберите две команды из списка и нажмите «Показать». Команды задаются во вкладке «Команды».",
}


def text_for(key: str, fallback: str | None = None) -> str:
    """Возвращает текст подсказки по ключу (или сам ключ как текст)."""
    return HELP.get(key, fallback if fallback is not None else key)


class Tooltip:
    """Небольшое всплывающее окно со semi-transparent фоном."""

    def __init__(self, widget: tk.Misc, key: str, *, text: str | None = None,
                 delay: int = 220, width: int = 340):
        self.widget = widget
        self.text = text if text is not None else text_for(key)
        self.delay = delay
        self.width = width
        self.tip: tk.Toplevel | None = None
        self._after: str | None = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")
        widget.bind("<Destroy>", self._hide, add="+")

    def _schedule(self, _event=None) -> None:
        self._cancel()
        try:
            self._after = self.widget.after(self.delay, self._show)
        except Exception:
            pass

    def _cancel(self) -> None:
        if self._after:
            try:
                self.widget.after_cancel(self._after)
            except Exception:
                pass
            self._after = None

    def _show(self) -> None:
        self._after = None
        if self.tip or not self.widget.winfo_exists():
            return
        tip = tk.Toplevel(self.widget)
        self.tip = tip
        tip.withdraw()
        tip.overrideredirect(True)
        try:
            tip.attributes("-alpha", 0.96)
            tip.attributes("-topmost", True)
        except tk.TclError:
            pass
        frame = tk.Frame(tip, bg=theme.ELEVATED, highlightthickness=1,
                         highlightbackground=theme.BORDER)
        frame.pack(padx=1, pady=1)
        tk.Label(frame, text=self.text, bg=theme.ELEVATED, fg=theme.FG,
                 font=(theme.FONT, 9), wraplength=self.width, justify="left",
                 padx=10, pady=8).pack()
        tip.update_idletasks()
        x = self.widget.winfo_pointerx() + 14
        y = self.widget.winfo_pointery() + 18
        w, h = tip.winfo_width(), tip.winfo_height()
        x = max(4, min(x, tip.winfo_screenwidth() - w - 4))
        y = max(4, min(y, tip.winfo_screenheight() - h - 4))
        tip.geometry(f"+{x}+{y}")
        tip.deiconify()

    def _hide(self, _event=None) -> None:
        self._cancel()
        if self.tip:
            try:
                self.tip.destroy()
            except tk.TclError:
                pass
            self.tip = None


def attach(widget: tk.Misc, key: str, *, text: str | None = None,
           delay: int = 220, width: int = 340) -> Tooltip:
    """Приклеить подсказку к любому виджету."""
    return Tooltip(widget, key, text=text, delay=delay, width=width)


def badge(parent: tk.Misc, key: str, *, text: str | None = None,
          bg: str | None = None) -> tk.Label:
    """Маленький приглушённый «?» рядом с заголовком/полем."""
    if bg is None:
        try:
            bg = parent.cget("bg")
        except Exception:
            bg = theme.SURFACE
    label = tk.Label(parent, text=" ? ", bg=bg, fg=BADGE_FG,
                     font=(theme.FONT, 9, "bold"), cursor="question_arrow",
                     padx=2)
    label.bind("<Enter>", lambda _e: label.configure(fg=BADGE_HOVER), add="+")
    label.bind("<Leave>", lambda _e: label.configure(fg=BADGE_FG), add="+")
    attach(label, key, text=text)
    return label


# --- Простая методичка «тыкни → скопируй → вставь» ---------------------------

GUIDE_TITLE = "Методичка kitcsdot: куда тыкать, что копировать, куда вставлять"

GUIDE_STEPS: list[tuple[str, str]] = [
    (
        "1. Открой Настройки",
        "В левом меню нажми «Настройки». Все поля находятся на одной странице.\n"
        "Если рядом с заголовком видишь приглушённый «?» — наведи на него мышку:\n"
        "там написано, где взять значение.",
    ),
    (
        "2. Steam Web API ключ — скопируй и вставь",
        "При первом запуске kitcsdot сам запускает клиент Steam — браузер\n"
        "автоматически не открывается. Когда понадобится ключ, нажми\n"
        "«Открыть API-ключ» (вручную) → steamcommunity.com/dev/apikey →\n"
        "скопируй ключ → вставь в «Steam Web API ключ» → «Сохранить настройки».\n"
        "Без ключа вкладка CS2 (Steam API) не загрузит статистику.",
    ),
    (
        "3. Свой Steam ID64 — откуда взять",
        "Вариант А: нажми «Мой профиль / SteamID», скопируй цифры из адреса\n"
        "profile/7656119... и вставь в «Ваш Steam ID (64)».\n"
        "Вариант Б: нажми «Найти аккаунты Steam» → введи номер аккаунта →\n"
        "Steam ID подставится автоматически.",
    ),
    (
        "4. Steam.exe — путь подставится сам",
        "Нажми «Найти Steam» — лаунчер найдёт steam.exe в реестре и вставит путь.\n"
        "Если не нашёл — скопируй путь вручную (например, из свойств ярлыка Steam)\n"
        "и вставь в поле «Steam.exe».",
    ),
    (
        "5. Команды и игроки",
        "Левое меню → «Команды» → «Добавить команду» → введи название.\n"
        "Кликни строку команды → «Добавить игрока» → вставь Steam ID64 игрока.\n"
        "Нажми «Сохранить». Без этого матчи не попадут в обзор и статистику.",
    ),
    (
        "6. Обновить статистику",
        "Вернись на «Обзор» и нажми «⟳ OpenDota» (Dota 2) и/или\n"
        "«⟳ Steam API» (пожизненная статистика CS2). Результат — статус внизу.\n"
        "Подробности по каждому матчу — вкладка «Матчи».",
    ),
    (
        "7. Живой матч CS2 (GSI)",
        "В «Настройках» проверь GSI порт 33000 и путь /cs2.\n"
        "Нажми «Установить GSI-конфиг» в блоке «Помощь» → перезапусти CS2,\n"
        "если она была открыта. Затем открой вкладку «Живой матч».\n"
        "После окончания карты матч сам сохранится и откроется вкладка «Матчи».",
    ),
    (
        "8. Если что-то не видно",
        "Наведи на любой «?» — подсказка скажет, где лежит нужная настройка.\n"
        "Кнопка «⟳ Обновить» в шапке пересчитывает сводку из загруженных данных.\n"
        "GSI в шапке должен быть зелёным: иначе проверь настройки и конфиг CS2.",
    ),
]


def show_guide(parent: tk.Misc | None = None) -> tk.Toplevel:
    """Открывает окно с пошаговой методичкой."""
    window = tk.Toplevel(parent)
    window.title(GUIDE_TITLE)
    window.geometry("780x620")
    window.minsize(560, 420)
    window.configure(bg=theme.BG)
    try:
        from core.assets import asset_path
        window.iconbitmap(asset_path("cat_icon.ico"))
    except Exception:
        pass

    wrapper = tk.Frame(window, bg=theme.BG)
    wrapper.pack(fill="both", expand=True, padx=14, pady=14)
    text = tk.Text(wrapper, bg=theme.SURFACE, fg=theme.FG, wrap="word",
                   font=(theme.FONT, 10), padx=16, pady=12,
                   highlightthickness=1, highlightbackground=theme.BORDER)
    scroll = ttk.Scrollbar(wrapper, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scroll.set)
    text.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    text.tag_configure("step", foreground=theme.ACCENT,
                       font=(theme.FONT, 12, "bold"), spacing1=14, spacing3=6)
    text.tag_configure("body", foreground=theme.FG, spacing3=6)
    for title, body in GUIDE_STEPS:
        text.insert("end", title + "\n", "step")
        text.insert("end", body + "\n", "body")
    text.configure(state="disabled")

    footer = tk.Frame(window, bg=theme.BG)
    footer.pack(fill="x", padx=14, pady=(0, 14))
    ttk.Button(footer, text="Понятно", command=window.destroy).pack(side="right")
    return window
