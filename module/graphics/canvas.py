"""Координаты холста, текст, изображения и кнопки."""

import os

import arcade

from module.config import RGB, game_title, root
from module.graphics.theme import gold, ink


def canvas_position(window, x: float, y: float) -> tuple[float, float]:
    """Преобразует точку логического холста в координаты окна.

    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :return: Пара координат в пикселях окна.
    :rtype: tuple[float, float]
    """
    return (
        window.width / 2 + (x - 550) * window.unit,
        window.height / 2 + (y - 330) * window.unit,
    )


def window_to_canvas(window, x: float, y: float) -> tuple[float, float]:
    """Преобразует пиксели окна в координаты логического холста.

    :param x: Положение указателя по горизонтали в пикселях.
    :type x: float
    :param y: Положение указателя по вертикали в пикселях.
    :type y: float
    :return: Пара координат на холсте 1100 × 660.
    :rtype: tuple[float, float]
    """
    window.unit = max(0.001, min(window.width / 1100, window.height / 660))
    return (
        550 + (x - window.width / 2) / window.unit,
        330 + (y - window.height / 2) / window.unit,
    )


def canvas_rectangle(
    window,
    x: float,
    y: float,
    w: float,
    h: float,
) -> arcade.types.Rect:
    """Строит прямоугольник из центра и размера на холсте.

    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :param w: Ширина в логических единицах.
    :type w: float
    :param h: Высота в логических единицах.
    :type h: float
    :return: Прямоугольник в пикселях окна.
    :rtype: arcade.types.Rect
    """
    a, b = canvas_position(window, x, y)
    return arcade.rect.XYWH(
        round(a), round(b), round(w * window.unit), round(h * window.unit)
    )


def draw_box(window, x: float, y: float, w: float, h: float, c: RGB) -> None:
    """Рисует заливку прямоугольника без контура.

    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :param w: Ширина в логических единицах.
    :type w: float
    :param h: Высота в логических единицах.
    :type h: float
    :param c: Цвет заливки: три целых канала от 0 до 255.
    :type c: RGB
    :return: None; выводит прямоугольник в текущий кадр.
    :rtype: None
    """
    arcade.draw_rect_filled(canvas_rectangle(window, x, y, w, h), c)


def draw_image(
    window,
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    color: RGB = (255, 255, 255),
    alpha: int = 255,
) -> None:
    """
    Рисует текстуру с пиксельным масштабированием и кэшем загрузки.

    :param name: Имя файла текстуры в папке textures без расширения.
    :type name: str
    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :param w: Ширина в логических единицах.
    :type w: float
    :param h: Высота в логических единицах.
    :type h: float
    :param color: Оттенок спрайта; белый оставляет цвета как есть.
    :type color: RGB
    :param alpha: Непрозрачность от 0 до 255 включительно.
    :type alpha: int
    :return: None; выводит спрайт в текущий кадр.
    :rtype: None
    """
    if name not in window.images:
        path = os.path.join(root, "textures", name + ".png")
        window.images[name] = arcade.load_texture(path)
    arcade.draw_texture_rect(
        window.images[name],
        canvas_rectangle(window, x, y, w, h),
        color=arcade.types.Color(*color),
        alpha=alpha,
        pixelated=True,
    )


def draw_label(
    window,
    s: str | int,
    x: float,
    y: float,
    size: float = 13,
    c: RGB | None = None,
    bold: bool = False,
    side: str = "center",
    width: float = 0,
    stable: bool = False,
) -> None:
    """Рисует подпись, при необходимости уменьшая шрифт по ширине.

    :param s: Текст либо целое число для преобразования в текст.
    :type s: str | int
    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :param size: Базовый размер шрифта до масштабирования.
    :type size: float
    :param c: Цвет подписи; None — основной цвет темы.
    :type c: RGB | None
    :param bold: Рисовать полужирным, если True.
    :type bold: bool
    :param side: Горизонтальная привязка: left, center или right.
    :type side: str
    :param width: Предел ширины в логических единицах; 0 — без
        предела.
    :type width: float
    :param stable: Хранить подпись карты по её содержимому.
    :type stable: bool
    :return: None; выводит текст в текущий кадр.
    :rtype: None
    """
    s = window.translate(str(s))
    a, b = canvas_position(window, x, y)
    i = window.index
    window.index += 1
    color = c or window.fg
    f = max(6, round(size * window.unit, 1))
    slot = (s, size, width) if stable else i
    key = (slot, side, bold, s == game_title)
    if key not in window.labels:
        window.labels[key] = arcade.Text(
            s,
            a,
            b,
            color,
            f,
            font_name=(
                "Kenney Pixel" if s == game_title else ("Arial", "DejaVu Sans")
            ),
            bold=bold,
            anchor_x=side,
            anchor_y="center",
        )
    t = window.labels[key]
    pos = round(a), round(b)
    if t.position != pos:
        t.position = pos
    if t.text != s:
        t.text = s
    if tuple(t.color)[:3] != tuple(color)[:3]:
        t.color = color
    spec = (s, f, width * window.unit)
    if window.label_sizes.get(key) != spec:
        t.font_size = f
        if width:
            for _ in range(3):
                if t.content_width <= width * window.unit:
                    break
                f *= 0.96 * width * window.unit / t.content_width
                t.font_size = max(1, f)
        window.label_sizes[key] = spec
    t.draw()


def draw_button(
    window,
    key: str,
    title: str,
    x: float,
    y: float,
    w: float,
    h: float = 40,
    main: bool = False,
    enabled: bool = True,
) -> None:
    """
    Рисует кнопку и добавляет активную область для обработки клика.

    :param key: Идентификатор действия.
    :type key: str
    :param title: Текст на кнопке.
    :type title: str
    :param x: Координата по горизонтали в логических единицах.
    :type x: float
    :param y: Координата по вертикали в логических единицах.
    :type y: float
    :param w: Ширина в логических единицах.
    :type w: float
    :param h: Высота в логических единицах.
    :type h: float
    :param main: Выделить основное действие цветом, если True.
    :type main: bool
    :param enabled: Регистрировать действие мыши, если True.
    :type enabled: bool
    :return: None; обновляет текущий кадр и список активных кнопок.
    :rtype: None
    """
    a, b = window.mouse
    hover = abs(a - x) <= w / 2 and abs(b - y) <= h / 2
    edge = window.fg if enabled else window.line
    bg = gold if main and enabled else window.paper
    fg = ink if main and enabled else window.fg
    if not enabled:
        bg, fg = window.dim, window.mute
    else:
        window.buttons.append((key, x, y, w, h))
        if hover:
            bg = (255, 220, 112) if main else window.dim
    draw_box(window, x, y - 2, w, h + 4, edge)
    draw_box(window, x, y, w - 4, h - 4, bg)
    draw_label(window, title, x, y, 14 if main else 12, fg, True, width=w - 15)
