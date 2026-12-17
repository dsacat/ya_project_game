"""Главный экран и статистика."""

from module.config import game_title
from module.gameplay.coin import (
    heads_chance,
    heads_reward,
    tails_penalty,
    throw_duration,
)
from module.gameplay.formatting import number, seconds, signed
from module.graphics.canvas import (
    draw_box,
    draw_button,
    draw_image,
    draw_label,
)
from module.graphics.coin_animation import draw_coin


def draw_home(window) -> None:
    """Рисует главный экран с балансом, предметом и статистикой.

    :return: None; выводит игровой экран и кнопки управления.
    :rtype: None
    """
    g = window.game
    draw_image(window, "night" if g.dark else "day", 550, 293, 1100, 404)
    draw_box(window, 550, 625, 1100, 70, window.paper)
    draw_box(window, 550, 590, 1100, 2, window.line)
    draw_label(window, game_title, 224, 625, 37, width=398)
    draw_button(window, "menu", "Главное меню", 540, 625, 172)
    draw_label(
        window,
        window.translate("СЛОТ {slot}", slot=window.slot),
        730,
        625,
        14,
        window.mute,
        True,
        width=140,
    )
    draw_button(window, "map", "Улучшения", 964, 625, 208, main=True)
    draw_label(window, "БАЛАНС", 550, 552, 12, window.mute, True)
    draw_label(
        window,
        number(g.balance, True, window.language),
        550,
        512,
        32,
        window.red if g.balance < 0 else window.fg,
        True,
        width=410,
    )
    chance = f"{heads_chance(g)}%"
    reward = signed(heads_reward(g), window.language)
    label = "За орла"
    for y, title, value, color in [
        (468, "Шанс орла", chance, window.fg),
        (385, label, reward, window.good),
        (302, "Штраф", signed(-tails_penalty(g), window.language), window.red),
    ]:
        draw_label(window, title, 196, y, 13, window.mute)
        draw_label(window, value, 196, y - 30, 19, color, True, width=270)
    draw_label(window, "Время броска", 901, 468, 13, window.mute)
    draw_label(
        window,
        seconds(throw_duration(g), window.language),
        901,
        438,
        19,
        window.fg,
        True,
    )
    draw_label(window, "Серия при орле", 901, 385, 13, window.mute)
    draw_label(
        window,
        number(g.streak + 1, language=window.language),
        901,
        355,
        19,
        window.fg,
        True,
        width=290,
    )
    draw_label(window, "Шанс решки", 901, 302, 13, window.mute)
    draw_label(
        window, f"{100 - heads_chance(g)}%", 901, 272, 19, window.fg, True
    )
    draw_coin(window)
    label = seconds(g.remaining, window.language) if g.remaining else "Бросить"
    draw_box(window, 550, 209, 408, 36, window.paper)
    if g.remaining and not window.landing:
        draw_label(window, "Бросок…", 550, 209, 15, window.fg, True)
    elif g.result:
        result = window.translate(g.result)
        color = window.good if g.gain > 0 else window.red
        if g.death_count:
            draw_box(window, 550, 207, 408, 48, window.paper)
            draw_label(
                window,
                f"{result}  ·  death ×{g.death_count}",
                550,
                218,
                13,
                window.fg,
                True,
                width=392,
            )
            draw_label(
                window,
                signed(g.gain, window.language),
                550,
                196,
                15,
                color,
                True,
                width=392,
            )
        else:
            draw_label(
                window,
                result + "    " + signed(g.gain, window.language),
                550,
                209,
                17,
                color,
                True,
                width=392,
            )
    else:
        draw_label(
            window, "Клик по монете или пробел", 550, 209, 12, window.fg
        )
    draw_button(
        window, "roll", label, 550, 151, 246, 54, True, not g.remaining
    )
    if g.remaining:
        w = 238 * (1 - g.remaining / throw_duration(g))
        draw_box(window, 431 + w / 2, 130, w, 5, window.good)
    draw_box(window, 550, 46, 1100, 92, window.paper)
    draw_box(window, 550, 92, 1100, 2, window.line)
    stats = [
        ("Броски монеты", g.tosses),
        ("Орлы", g.heads),
        ("Решки", g.tosses - g.heads),
        ("Серия", g.streak),
        ("Рекорд", g.best),
    ]
    for i, (title, value) in enumerate(stats):
        x = 110 + i * 220
        if i:
            draw_box(window, x - 110, 46, 2, 44, window.line)
        draw_label(window, title, x, 63, 12, window.mute)
        draw_label(
            window,
            number(value, language=window.language),
            x,
            32,
            18,
            window.fg,
            True,
            width=180,
        )
