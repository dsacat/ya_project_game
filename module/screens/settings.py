"""Экран выбора языка, темы и анимации."""

from module.graphics.canvas import draw_box, draw_button, draw_label


def draw_settings(window) -> None:
    """Рисует общие настройки языка, темы и анимации."""
    draw_box(window, 550, 326, 764, 520, window.paper)
    draw_box(window, 550, 586, 764, 3, window.line)
    draw_label(window, "Настройки", 550, 533, 30, window.fg, True)
    g = window.game
    rows = (
        (
            "language",
            "Язык",
            "Язык меняет все надписи в игре.",
            "Русский / EN" if window.language == "ru" else "English / RU",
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
        draw_box(window, 550, y, 644, 79, window.bg)
        draw_label(window, title, 250, y + 14, 17, window.fg, True, "left")
        draw_label(
            window, note, 250, y - 15, 13, window.mute, side="left", width=350
        )
        draw_button(window, key, value, 742, y, 212, 43)
    draw_button(window, "back", "Назад", 550, 137, 246, 48, True)
