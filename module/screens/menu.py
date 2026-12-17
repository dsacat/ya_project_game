"""Главное меню и карточки сохранений."""

from module.config import game_title
from module.gameplay.formatting import number
from module.graphics.canvas import (
    draw_box,
    draw_button,
    draw_image,
    draw_label,
)
from module.storage.slots import slot_numbers


def draw_menu(window) -> None:
    """Рисует меню, предлагая только доступные игровые действия."""
    tr = window.translate
    draw_image(
        window, "night" if window.game.dark else "day", 550, 330, 1100, 660
    )
    draw_box(window, 258, 334, 416, 505, window.paper)
    draw_box(window, 786, 334, 560, 505, window.paper)
    draw_box(window, 258, 587, 416, 3, window.line)
    draw_box(window, 786, 587, 560, 3, window.line)

    draw_image(window, "animation/gold/end_01_heads", 258, 503, 128, 128)
    draw_label(window, game_title, 258, 405, 34, width=372)
    draw_button(
        window,
        "continue",
        "Продолжить",
        258,
        320,
        300,
        58,
        True,
        bool(window.continue_slot()),
    )
    draw_button(window, "settings", "Настройки", 258, 244, 300, 53)
    draw_button(window, "quit", "Выход", 258, 175, 300, 46)
    draw_label(window, "Сохранения", 786, 542, 26, window.fg, True)
    draw_label(
        window,
        "Автосохранение после бросков и покупок",
        786,
        507,
        13,
        window.mute,
        width=550,
    )
    for slot in slot_numbers:
        status, game = window.slots[slot]
        y = 425 - 101 * (slot - 1)
        draw_box(window, 786, y, 512, 84, window.bg)
        draw_label(
            window,
            tr("Слот {slot}", slot=slot),
            554,
            y + 15,
            17,
            window.fg,
            True,
            "left",
        )
        if status == "ready":
            s = tr(
                "Баланс {balance}  ·  Броски: {tosses}",
                balance=number(game.balance, True, window.language),
                tosses=number(game.tosses, language=window.language),
            )
            if window.last_slot == slot:
                draw_label(
                    window,
                    "Последняя игра",
                    777,
                    y + 15,
                    11,
                    window.good,
                    width=188,
                )
        elif status == "empty":
            s = "Пустой слот"
        else:
            s = "Файл не читается"
        draw_label(
            window,
            s,
            554,
            y - 16,
            13,
            window.red if status == "damaged" else window.mute,
            side="left",
            width=321,
        )
        action = {
            "ready": "Загрузить",
            "empty": "Создать",
            "damaged": "Защищён",
        }
        draw_button(
            window,
            f"slot:{slot}",
            action[status],
            958,
            y,
            132,
            42,
            enabled=status != "damaged",
        )
    if window.legacy_status == "ready" and not window.imported:
        if window.empty_slot():
            draw_button(
                window,
                "import",
                "Перенести старое сохранение",
                681,
                134,
                310,
                40,
            )
            draw_label(
                window,
                "Копия в первый пустой слот",
                947,
                134,
                11,
                window.mute,
                width=192,
            )
        else:
            draw_label(window, "Для переноса нужен пустой слот", 786, 134)
    elif window.legacy_status == "damaged":
        draw_label(window, "Старое сохранение не читается", 786, 134)
