"""Главное меню и карточки сохранений."""

from monetka.config import game_title
from monetka.gameplay.formatting import number

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from monetka.window import Window


def draw_menu(w: "Window") -> None:
    """Рисует меню, предлагая только доступные игровые действия."""
    tr = w.translate
    w.image(
        "night" if w.game.dark else "day", 550, 330, 1100, 660
    )
    w.frame(258, 334, 416, 505, w.paper)
    w.frame(786, 334, 560, 505, w.paper)

    w.image("animation/gold/end_01_heads", 258, 503, 128, 128)
    w.text(game_title, 258, 405, 34, width=372)
    w.button(
        "continue",
        "Продолжить",
        258,
        320,
        300,
        58,
        True,
        bool(w.continue_slot()),
    )
    w.button("settings", "Настройки", 258, 244, 300, 53)
    w.button("quit", "Выход", 258, 175, 300, 46)
    w.text("Сохранения", 786, 549, 24, w.fg, True)
    w.text("Автосохранение после бросков и покупок",
           786, 516, 12, w.mute, width=500)
    if w.dialog:
        w.buttons.clear()
        game = w.slots[w.target][1]
        title = w.slot_title(w.target, game)
        w.text(title, 786, 437, 19, w.fg, True, width=472)
        rename = w.dialog == "rename"
        if rename:
            w.text("Название слота", 786, 382, 15, w.mute)
            w.frame(786, 335, 460, 48, w.bg)
            label = w.name_text + "|" if w.name_text else "Введи название"
            w.text(label, 786, 335, 17, width=430)
        else:
            w.text("Удалить сохранение?", 786, 370, 20, w.red, True)
            w.text("Прогресс будет потерян.", 786, 322, 15, w.mute)
        w.button("cancel", "Отмена", 665, 235, 210, 44)
        label = "Сохранить" if rename else "Удалить"
        w.button("confirm", label, 907, 235, 210, 44, rename,
                 not rename or bool(w.name_text.strip()))
        return

    start = w.slot_offset
    total = len(w.slots)
    if not total:
        w.text("Пока нет сохранений", 786, 356, 17, w.mute)
    for i, slot in enumerate(w.slot_ids[start:start + 3]):
        status, game = w.slots[slot]
        y = 448 - 99 * i
        w.frame(786, y, 512, 89, w.bg)
        title = w.slot_title(slot, game)
        w.text(title, 545, y + 18, 16, w.fg, True, "left", 246)
        if status == "ready":
            tosses = game.tosses + game.d6
            info = tr(
                "Баланс {balance}  ·  Броски: {tosses}",
                balance=number(game.balance, True, w.language),
                tosses=number(tosses, language=w.language),
            )
            if slot == w.last_slot:
                w.text("Последняя игра", 858, y + 18, 11,
                       w.good, width=116)
            w.text(info, 545, y - 18, 12, w.mute, side="left", width=237)
            w.button(f"slot:{slot}", "Загрузить", 979, y + 20, 106, 30)
            w.button(f"rename:{slot}", "Переименовать",
                     865, y - 17, 148, 29)
            w.button(f"delete:{slot}", "Удалить", 990, y - 17, 84, 29)
        else:
            w.text("Файл не читается", 545, y - 18, 13, w.red, side="left")
            w.text("Защищён", 966, y, 14, w.mute)
    w.button("new", "+ " + tr("Новый слот"), 657, 168, 246, 42, True)
    if total > 3:
        w.button("up", "<", 821, 168, 44, 38, enabled=start > 0)
        count = f"{start + 1}–{start + 3} / {total}"
        w.text(count, 918, 168, 13, w.fg, True, width=135)
        w.button("down", ">", 1015, 168, 44, 38, enabled=start + 3 < total)
    if w.legacy_status == "ready" and not w.imported:
        w.button("import", "Перенести старое сохранение", 786, 111, 410, 35)
    elif w.legacy_status == "damaged":
        w.text("Старое сохранение не читается", 786, 111, 13, w.red)
