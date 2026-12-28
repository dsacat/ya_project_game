"""Перерождения, вознесения и алтарь."""

from monetka.gameplay.formatting import number
from monetka.gameplay.game import gods, money
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from monetka.window import Window


def reset_screen(view: "Window") -> None:
    """Рисует экран сброса, требования и размер новой награды.

    :return: None; выводит вкладки, справку и кнопки сброса.
    :rtype: None
    """
    g = view.game
    view.button("back", "Назад", 90, 612, 130)
    view.button(
        "cycle1", "Перерождение", 421, 612, 236, main=view.tree == 1
    )
    view.button("cycle2", "Вознесение", 684, 612, 236, main=view.tree == 2)
    view.button("altar", "Алтарь", 932, 612, 204)
    n = g.award(view.tree)
    a = g.reset_price(view.tree)
    m = g.multiplier()
    base = n // m
    first = "Цена первого осколка" if view.tree == 1 else "Цена первой звезды"
    unit = "монет" if view.tree == 1 else "осколков"
    cost = a * (base + 1) * (base + 2) // 2
    ok = not g.remaining and n > 0
    if view.tree == 1:
        title = "Осколки"
        note = (
            "Сбросятся баланс, статистика и основное дерево. "
            "Бонусы осколков и звёзд останутся."
        )
        source = "Доступно монет"
    else:
        title = "Звёзды"
        note = (
            "Сбросятся забег, осколки, их дерево и счётчик перерождений. "
            "Бонусы звёзд останутся."
        )
        source = "Свободно осколков"
    need = g.required_streak(view.tree)
    ok = ok and g.best >= need
    color = view.good if g.best >= need else view.red
    view.text(f"Орлов подряд за забег — рекорд {number(g.best)}, нужно {need}",
              550, 305, 16, color, True)
    limits = "12 до 30" if view.tree == 1 else "24 до 60"
    view.text(f"Порог растёт с {limits} после 1, 3, 6, 10… перерождений.",
              550, 282, 11, view.mute)
    view.image("moon" if view.tree == 1 else "star", 550, 512, 82, 82)
    view.text(
        f"{title}: {number(g.funds(view.tree))}",
        550,
        441,
        23,
        view.fg,
        True,
        width=800,
    )
    view.frame(550, 371, 1010, 78, view.paper)
    for x, name, value in (
        (211, source, g.funds(view.tree - 1)),
        (550, first, a),
        (889, "До следующей единицы", cost - g.funds(view.tree - 1)),
    ):
        view.text(name, x, 388, 13, view.mute)
        view.text(number(value, view.tree == 1), x, 355, 15, view.fg,
                  True, width=310)
    view.text(
        f"Алтарь ×{m}. Каждая следующая единица дороже на "
        f"{number(a, view.tree == 1)} {unit}. После сброса цена начальная.",
        550,
        264,
        12,
        view.mute,
        width=1000,
    )
    view.text(note, 550, 229, 13, view.fg, width=1000)
    label = f"Сбросить и получить {number(n)}"
    if g.remaining:
        label = "Идёт бросок"
    elif not n:
        label = "Не хватает средств"
    elif not ok:
        label = "Нужна серия орлов"
    view.button("reset", label, 550, 155, 480, 56, True, ok)
    view.button("extra", "Дерево улучшений", 550, 76, 268, 46)


def altar_screen(view: "Window") -> None:
    """Показывает цену жертвы и отдельное подтверждение.

    :return: None. Рисует алтарь или итог сделанного выбора.
    :rtype: None
    """
    g = view.game
    view.button("back", "Назад", 90, 612, 130)
    view.text("Алтарь", 550, 612, 24, view.fg, True)
    view.text(f"Убито богов: {g.slain} / {len(gods)}",
              932, 612, 14, view.mute, True)
    view.box(550, 565, 1100, 2, view.line)
    m = g.multiplier()
    if m > 1 and view.page != "confirm":
        view.button("gifts", f"Дары · {m - 1}", 285, 612, 198)
    if g.ending:
        view.image("crown", 550, 415, 96, 96)
        view.text("Выбор сделан", 550, 310, 24, view.fg, True)
        view.text(f"Доход всех трёх валют навсегда ×{m}",
                  550, 250, 16, view.good, True)
        view.button("back", "К перерождению", 550, 126, 276, 50, True)
        return
    name, gift = gods[g.slain]
    view.image("crown", 550, 527, 54, 54)
    view.text(name, 550, 475, 22, view.fg, True)
    if g.slain < len(gods) - 1:
        effect = f"Доход монет, осколков и звёзд навсегда ×{m} → ×{m + 1}"
        view.text(effect, 550, 432, 16, view.good, True, width=990)
        view.text(gift, 550, 395, 14, view.fg, width=990)
    else:
        view.text(gift, 550, 416, 18, view.good, True)
    for i, (name, icon) in enumerate([
        ("Монеты", "heads"), ("Осколки", "moon"), ("Звёзды", "star")
    ]):
        x = 206 + 344 * i
        cost, a = g.offering()[i], g.funds(i)
        color = view.good if a >= cost else view.red
        view.frame(x, 303, 318, 128, view.paper, color, 3)
        view.image(icon, x - 100, 337, 34, 34)
        view.text(name, x, 337, 13, view.fg, True)
        view.text(money(cost) if not i else number(cost),
                  x, 302, 18, color, True, width=280)
        amount = number(a, i == 0)
        view.text(f"Есть: {amount}", x, 267, 13, view.mute, width=284)
    need = g.required_streak(2)
    color = view.good if g.best >= need else view.red
    view.text(f"Орлов подряд за забег — рекорд {number(g.best)}, нужно {need}",
              550, 206, 15, color, True, width=990)
    view.text("Сбросятся забег и основное дерево. "
              f"Осколки за остаток монет: {number(g.remainder())}.",
              550, 173, 13, view.mute, width=1000)
    if view.page == "confirm":
        view.text("Потратить все три суммы и переродиться? "
                  "Отменить выбор будет нельзя.",
                  550, 132, 13, view.red, True, width=1020)
        # Двойной клик по первой кнопке не должен оплатить жертву.
        view.button("back", "Отмена", 270, 79, 226, 48)
        view.button("sacrifice", "Убить бога", 830, 79, 226, 48, True,
                    g.affordable() and not g.remaining and not g.blocked)
    else:
        label = "Принести жертву"
        if g.blocked:
            label = "Нужно рабочее сохранение"
        elif g.remaining:
            label = "Идёт бросок"
        elif g.best < need:
            label = f"Нужна серия из {need}"
        elif not g.affordable():
            label = "Не хватает средств"
        view.button("offer", label, 550, 92, 300, 54, True,
                    g.affordable() and not g.remaining and not g.blocked)


def gifts_screen(view: "Window") -> None:
    """Показывает уже полученные дары по семь на странице.

    :return: None. Рисует список постоянных эффектов без покупок.
    :rtype: None
    """
    m = view.game.multiplier()
    count = m - 1
    start = 7 * view.gift_page
    pages = (count + 6) // 7
    view.button("back", "Назад", 90, 612, 130)
    view.text("Дары алтаря", 550, 612, 24, view.fg, True)
    view.text(f"Получено: {count}", 930, 612, 14, view.mute, True)
    view.box(550, 565, 1100, 2, view.line)
    view.text(f"Доход монет, осколков и звёзд ×{m}",
              550, 523, 17, view.good, True)
    for i in range(start, min(count, start + 7)):
        name, gift = gods[i]
        y = 465 - (i - start) * 51
        if (i - start) % 2 == 0:
            view.frame(550, y, 1020, 49, view.paper)
        view.text(f"{i + 1}. {name}", 56, y, 14, view.fg, True,
                  "left", 236)
        view.text(gift, 308, y, 14, view.fg, side="left", width=740)
    view.text("Проценты даров к выигрышу складываются до умножения. "
              "Дары сохраняются при сбросах.", 550, 106, 12, view.mute,
              width=1010)
    view.button("earlier", "<", 392, 51, 74, enabled=start > 0)
    view.text(f"{view.gift_page + 1} / {pages}", 550, 51, 15,
              view.fg, True)
    view.button("later", ">", 708, 51, 74, enabled=start + 7 < count)
