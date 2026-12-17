"""Карта улучшений и связи узлов."""

import arcade

from module.gameplay.catalog import nodes
from module.gameplay.formatting import number
from module.graphics.canvas import (
    canvas_position,
    draw_box,
    draw_button,
    draw_image,
    draw_label,
)
from module.graphics.theme import gold
from module.screens.upgrade_panel import draw_upgrade_panel

row_height = 146
caption_offset = 54
caption_height = 26
tile_top = 37


def node_position(window, k: str) -> tuple[float, float]:
    """Находит центр узла на холсте с учётом сдвига карты.

    :param k: Ключ улучшения в каталоге.
    :type k: str
    :return: Координаты центра в логических единицах.
    :rtype: tuple[float, float]
    """
    n = nodes[k]
    return 550 + window.dx + n.x, 448 + window.dy - n.row * row_height


def draw_tree_nodes(window) -> None:
    """Рисует узлы, связи и фон внутри видимой области карты.

    :return: None; рисует элементы, в том числе частично видимые.
    :rtype: None
    """
    g = window.game
    points = [
        canvas_position(window, x, y)
        for x in range(int(window.dx) % 40, 1100, 40)
        for y in range(int(window.dy) % 40 + 60, 570, 40)
    ]
    arcade.draw_points(points, window.line, max(1, 2 * window.unit))
    visible = []
    for k, n in nodes.items():
        x, y = node_position(window, k)
        for p, level in n.parents.items():
            a, b = node_position(window, p)
            # Связь начинается под подписью и заканчивается у верхней
            # границы следующего значка, не проходя сквозь текст.
            b -= caption_offset + caption_height / 2
            top = y + (43 if k == window.selected else tile_top)
            if (
                max(x, a) < 0
                or min(x, a) > 1100
                or max(top, b) < 60
                or min(top, b) > 564
            ):
                continue
            c = window.good if g.level[p] >= level else window.line
            arcade.draw_line(
                *canvas_position(window, a, b),
                *canvas_position(window, x, top),
                c,
                max(2, 3 * window.unit),
            )
        if -100 < x < 1200 and 16 < y < 632:
            visible.append(k)
    window.fx.map()
    for k in visible:
        n = nodes[k]
        x, y = node_position(window, k)
        level = g.level[k]
        open_node = g.available(k)
        edge = window.fg if open_node else window.line
        bg = window.paper if open_node else window.dim
        if level:
            edge = window.good
        if level == n.limit:
            bg = window.good
        if k == window.selected:
            draw_box(window, x, y, 86, 86, gold)
        draw_box(window, x, y - 2, 74, 78, edge)
        draw_box(window, x, y, 66, 66, bg)
        draw_image(
            window, n.icon, x, y + 6, 40, 40, alpha=255 if open_node else 100
        )
        c = (
            window.bg
            if level == n.limit
            else window.fg if open_node else window.mute
        )
        draw_label(
            window,
            f"{level}/{n.limit}" if open_node else "закрыто",
            x,
            y - 23,
            10,
            c,
            True,
            width=65,
            stable=True,
        )
        w = 196
        draw_box(
            window,
            x,
            y - caption_offset,
            w,
            caption_height,
            window.paper if open_node else window.dim,
        )
        draw_label(
            window,
            n.title,
            x,
            y - caption_offset,
            11,
            window.fg if open_node else window.mute,
            True,
            width=w - 4,
            stable=True,
        )


def tree_canvas_limits(window) -> tuple[int, int]:
    """Находит видимую часть карты для отрисовки и кликов.

    :return: Левая и правая границы карты без панели улучшения.
    :rtype: tuple[int, int]
    """
    if not window.selected:
        return 0, 1100
    if window.panel_x < 550:
        return window.panel_x + 196, 1100
    return 0, window.panel_x - 196


def draw_tree(window) -> None:
    """Рисует карту улучшений, связи, навигацию и панель выбора.

    :return: None; выводит карту и её кнопки в текущий кадр.
    :rtype: None
    """
    g = window.game
    left, right = tree_canvas_limits(window)
    a, b = canvas_position(window, left, 60)
    c, d = canvas_position(window, right, 564)
    fw, fh = window.get_framebuffer_size()
    a, c = round(a * fw / window.width), round(c * fw / window.width)
    b, d = round(b * fh / window.height), round(d * fh / window.height)
    scissor = window.ctx.scissor
    window.ctx.scissor = (a, b, max(0, c - a), max(0, d - b))
    try:
        draw_tree_nodes(window)
    finally:
        window.ctx.scissor = scissor
    draw_box(window, 550, 612, 1100, 96, window.paper)
    draw_box(window, 550, 564, 1100, 2, window.line)
    draw_button(window, "back", "Назад", 90, 612, 130)
    draw_button(window, "center", "В начало", 255, 612, 155)
    draw_label(window, "Улучшения", 550, 612, 17, window.fg, True)
    draw_label(window, "Баланс", 941, 630, 11, window.mute)
    draw_label(
        window,
        number(g.balance, True, window.language),
        941,
        602,
        17,
        window.fg if g.balance >= 0 else window.red,
        True,
        width=260,
    )
    draw_box(window, 550, 30, 1100, 60, window.paper)
    draw_box(window, 550, 939, 2200, 560, window.bg)
    draw_box(window, 550, -279, 2200, 560, window.bg)
    draw_box(window, -360, 330, 720, 660, window.bg)
    draw_box(window, 1460, 330, 720, 660, window.bg)
    draw_box(window, 550, 60, 1100, 2, window.line)
    draw_label(
        window,
        "Колесо, перетаскивание или WASD   ·   "
        "Выбери значок   ·   Esc: закрыть",
        550,
        29,
        12,
        window.mute,
        width=1040,
    )
    if window.selected:
        draw_upgrade_panel(window)
