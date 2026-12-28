"""Экран выбора языка, темы и анимации."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from monetka.window import Window


def draw_settings(w: "Window") -> None:
    """Рисует общие настройки языка, темы и анимации."""
    w.image("night" if w.game.dark else "day", 550, 330, 1100, 660)
    w.frame(550, 326, 764, 520, w.paper)
    w.text("Настройки", 550, 533, 30, w.fg, True)
    g = w.game
    rows = (
        (
            "language",
            "Язык",
            "Язык меню и настроек.",
            "Русский / EN" if w.language == "ru" else "English / RU",
        ),
        (
            "theme",
            "Тема",
            "Цвета меню и игровых экранов.",
            "Тёмная" if g.dark else "Светлая",
        ),
        (
            "animation",
            "Анимация",
            "Не влияет на время броска.",
            "Включена" if g.animation else "Выключена",
        ),
    )
    for i, (key, title, note, value) in enumerate(rows):
        y = 425 - i * 95
        w.frame(550, y, 644, 79, w.bg)
        w.text(title, 250, y + 14, 17, w.fg, True, "left")
        w.text(
            note, 250, y - 15, 13, w.mute, side="left", width=350
        )
        w.button(key, value, 742, y, 212, 43)
    w.button("back", "Назад", 550, 137, 246, 48, True)
