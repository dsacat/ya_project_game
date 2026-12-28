"""Игровой экран, баланс и статистика."""

from monetka.config import game_title
from monetka.gameplay.catalog import objects
from monetka.gameplay.formatting import number, percent, seconds, signed
from monetka.graphics.token import token
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from monetka.window import Window


def die_table(view: "Window") -> None:
    """Показывает выплаты за все грани до особых ходов и расчёта долгов."""
    g = view.game
    low = g.item // 2 + 1
    tr = view.translate
    title = tr("Грань и выплата")
    view.frame(196, 362, 330, 255, view.paper)
    view.text(f"D{g.item} · {title}", 196, 465, 14, view.fg, True)
    hint = tr("Выигрыш на гранях {lo}–{hi}", lo=low, hi=g.item)
    view.text(hint, 196, 438, 12, view.mute, width=304)
    half = g.item // 2
    for face in range(1, g.item + 1):
        col, row = divmod(face - 1, half)
        x = 51 + col * 154
        y = 408 - row * 27
        won = face >= low
        amount = g.reward(face) if won else -g.penalty(face)
        color = view.good if won else view.red
        view.text(str(face), x, y, 13, view.fg, True, "left")
        view.text(signed(amount), x + 131, y, 13, color, True, "right", 97)
    view.text(tr("До особых бонусов и списаний"), 196, 250,
              10, view.mute, width=308)


def home(view: "Window") -> None:
    """Рисует главный экран с балансом, предметом и статистикой.

    :return: None; выводит игровой экран и кнопки управления.
    :rtype: None
    """
    g = view.game
    view.image("night" if g.dark else "day", 550, 293, 1100, 404)
    view.box(550, 625, 1100, 70, view.paper)
    view.box(550, 590, 1100, 2, view.line)
    view.text(game_title, 224, 625, 37, width=398)
    view.button("menu", view.translate("Главное меню"), 540, 625, 170)
    view.text(view.slot_title(view.slot, g), 730, 625, 13,
              view.mute, True, width=185)
    view.button("map", "Улучшения", 964, 625, 208, main=True)
    title = "БАЛАНС"
    view.text(title, 550, 552, 12, view.mute, True)
    view.text(
        number(g.funds(0), True),
        550,
        512,
        32,
        view.red if g.funds(0) < 0 else view.fg,
        True,
        width=410,
    )
    if g.item:
        die_table(view)
    else:
        chance = percent(g.chance(), view.language)
        chance_title = view.translate("Шанс орла")
        label = view.translate("За орла")
        if g.starter:
            hint = view.translate(
                "Осталось счастливых бросков: {n}/7", n=g.starter,
            )
            view.text(hint, 196, 412, 11, view.good, True, width=290)
        for y, title, value, color in [
            (468, chance_title, chance, view.fg),
            (385, label, signed(g.reward()), view.good),
            (302, view.translate("За решку"), signed(-g.penalty()), view.red),
        ]:
            view.text(title, 196, y, 13, view.mute)
            view.text(value, 196, y - 30, 19, color, True, width=300)
    view.text("Время броска", 901, 468, 13, view.mute)
    view.text(seconds(g.duration()), 901, 438, 19, view.fg, True)
    view.button(
        "object",
        objects[g.item] + ("   >" if g.level["open6"] else ""),
        901,
        367,
        205,
        enabled=bool(g.level["open6"] and not g.remaining),
    )
    if g.level["auto"]:
        view.button(
            "auto", "Авто: " + ("вкл" if g.auto else "выкл"), 901, 306, 205
        )
    else:
        hint = (
            "Нажми для смены" if g.level["open6"] else "Открой D6 на карте"
        )
        view.text(hint, 901, 314, 12, view.mute)
    view.button("cycles", "Перерождение", 901, 157, 212)
    if g.combo_name and (not g.remaining or view.landing):
        view.box(194, 157, 346, 35, view.paper)
        view.text(
            "Комбо: " + g.combo_name,
            194,
            157,
            13,
            view.good,
            True,
            width=330,
        )
    token(view)
    label = seconds(g.remaining) if g.remaining else "Бросить"
    view.box(550, 209, 408, 36, view.paper)
    if g.remaining and not view.landing:
        view.text("Бросок…", 550, 209, 15, view.fg, True)
    elif g.result:
        result = f"D{g.item}: выпало {g.face}" if g.item else g.result
        color = view.good if g.gain > 0 else view.fg
        if g.gain < 0:
            color = view.red
        payment = signed(g.gain)
        view.text(f"{result}    {payment}", 550, 209, 17,
                  color, True, width=392)
    else:
        view.text("Клик по предмету или пробел", 550, 209, 12, view.fg)
    view.button("roll", label, 550, 151, 246, 54, True, not g.remaining)
    if g.remaining:
        w = 238 * (1 - g.remaining / g.duration())
        view.box(431 + w / 2, 130, w, 5, view.good)
    view.box(550, 46, 1100, 92, view.paper)
    view.box(550, 92, 1100, 2, view.line)
    if g.item:
        stats = [
            (view.translate("Броски D6"), g.d6),
            ("Броски монеты", g.tosses),
            ("Рекорд серии орлов", g.best),
            (view.translate("Число граней"), g.item),
            (view.translate("Выпало"), g.last_face or "—"),
        ]
    else:
        stats = [
            ("Броски монеты", g.count()), ("Орлы", g.heads),
            ("Решки", g.tosses - g.heads), ("Серия", g.streak),
            ("Рекорд", g.best),
        ]
    for i, (title, value) in enumerate(stats):
        x = 110 + i * 220
        if i:
            view.box(x - 110, 46, 2, 44, view.line)
        view.text(title, x, 63, 12, view.mute)
        amount = value if isinstance(value, str) else number(value)
        view.text(amount, x, 32, 18, view.fg, True, width=180)
