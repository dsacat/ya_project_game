"""Описание и покупка выбранного улучшения."""

from module.gameplay.catalog import nodes
from module.gameplay.coin import throw_duration
from module.gameplay.formatting import money, seconds
from module.gameplay.upgrades import price
from module.graphics.canvas import (
    draw_box,
    draw_button,
    draw_image,
    draw_label,
)


def draw_upgrade_panel(window) -> None:
    """Показывает требования, эффект, цену и кнопку выбранного узла.

    :return: None; рисует панель с заданной при выборе стороны.
    :rtype: None
    """
    x = window.panel_x
    g = window.game
    k = window.selected
    n = nodes[k]
    level = g.level[k]
    draw_box(window, x, 312, 392, 490, window.fg)
    draw_box(window, x, 312, 386, 484, window.paper)
    draw_image(window, n.icon, x - 145, 511, 46, 46)
    draw_label(window, n.title, x - 108, 514, 14, window.fg, True, "left", 232)
    draw_button(window, "close", "×", x + 157, 512, 38, 36)
    draw_label(
        window,
        window.translate(
            "Уровень {level} из {limit}", level=level, limit=n.limit
        ),
        x - 165,
        465,
        12,
        window.mute,
        True,
        "left",
    )
    if k == "speed" and level < n.limit:
        text = window.translate(
            "Время броска: {before} → {after}.",
            before=seconds(throw_duration(g), window.language),
            after=seconds(throw_duration(g, 1), window.language),
        )
    else:
        text = window.translate(n.text)
    lines = [""]
    for word in text.split():
        if len(lines[-1]) + len(word) > 31:
            lines.append("")
        lines[-1] += word + " "
    for i, s in enumerate(lines):
        draw_label(
            window,
            s,
            x - 165,
            429 - 22 * i,
            12,
            window.fg,
            side="left",
            width=335,
        )
    draw_label(
        window,
        "Требования" if n.parents else "Без требований",
        x - 165,
        310,
        12,
        window.mute,
        True,
        "left",
    )
    for i, (p, need) in enumerate(n.parents.items()):
        y = 277 - 32 * i
        color = window.good if g.level[p] >= need else window.red
        draw_label(
            window,
            nodes[p].title,
            x - 165,
            y,
            12,
            color,
            side="left",
            width=254,
        )
        draw_label(
            window,
            f"{g.level[p]} / {need}",
            x + 162,
            y,
            12,
            color,
            True,
            "right",
        )
    if level == n.limit:
        title = "Изучено"
    else:
        cost = price(k, level)
        draw_label(window, "Цена", x - 165, 194, 13, window.fg, True, "left")
        draw_label(
            window,
            money(cost, window.language),
            x + 165,
            194,
            16,
            window.fg,
            True,
            "right",
            252,
        )
        if g.remaining:
            title = "Идёт бросок"
        elif not g.available(k):
            title = "Нужны улучшения"
        elif g.balance < cost:
            title = "Не хватает средств"
        else:
            title = "Купить"
    draw_button(window, "buy", title, x, 130, 328, 50, True, g.can_buy(k))
