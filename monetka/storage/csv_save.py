"""Проверка, чтение и атомарная запись профиля."""

import csv
import os
from typing import TYPE_CHECKING
from monetka.gameplay.catalog import nodes, objects
if TYPE_CHECKING:
    from monetka.gameplay.game import Game


def save_values(g: "Game") -> dict[str, int | str]:
    """Собирает значения для записи CSV в установленном порядке.

    :return: Поля состояния и уровни по их строковым ключам.
    :rtype: dict[str, int | str]
    """
    values = (
        g.balance,
        g.heads,
        g.tosses,
        g.streak,
        g.best,
        g.dark,
        g.animation,
        g.shards,
        g.stars,
        g.rebirths,
        g.item,
        g.auto,
        g.d6,
    )
    d = dict(zip(g.fields, map(int, values)))
    d.update(g.level)
    for k in g.altar_fields + g.history:
        d[k] = getattr(g, k)
    d["starter_left"] = g.starter
    d["slot_name"] = g.slot_name
    return d


def valid(g: "Game") -> bool:
    """Проверяет согласованность счётчиков, настроек и дерева.

    :return: True, если состояние проходит проверки сохранения.
    :rtype: bool
    """
    if g.pending not in (0, 1) or g.ending not in (0, 1, 2):
        return False
    if g.ending:
        if g.slain != g.god_count + 1 - g.ending:
            return False
    elif g.pending or not 0 <= g.slain < g.god_count:
        return False
    if not 0 <= g.returns < 3 or g.departed < 0:
        return False
    if g.returns or g.departed:
        if not g.keep_returns():
            return False
    if not 0 <= g.streak <= g.best <= g.heads <= g.tosses:
        return False
    if g.heads > (g.tosses - g.heads) * g.best + g.streak:
        return False
    if g.streak < g.best and g.streak + g.best > g.heads:
        return False
    if g.dark not in (0, 1) or g.animation not in (0, 1):
        return False
    if not 0 <= g.last_face <= g.item:
        return False
    if not 0 <= g.coin_run <= min(g.tosses, 3):
        return False
    if not 0 <= g.coin_pattern < 2**g.coin_run:
        return False
    if (
        not 0 <= g.auto <= g.level["auto"]
        or g.item not in objects
    ):
        return False
    if g.last_face and not g.count():
        return False
    if g.coin_run:
        n = min(g.coin_run, g.streak)
        mask = (1 << min(n + 1, g.coin_run)) - 1
        if g.item or g.coin_pattern & mask != (1 << n) - 1:
            return False
        ones = g.coin_pattern.bit_count()
        tails = g.tosses - g.heads
        if ones > g.heads or g.coin_run - ones > tails:
            return False
    if (
        min(
            g.d6,
            g.shards,
            g.stars,
            g.rebirths,
        )
        < 0
    ):
        return False
    if (g.d6 or g.item == 6) and not g.level["open6"]:
        return False
    for k, i in g.level.items():
        if not 0 <= i <= nodes[k].limit or i and not g.available(k):
            return False
    if g.last_tool not in (-1, 0, 6) or g.last_success not in (0, 1):
        return False
    if g.last_win < 0 or bool(g.last_win) != bool(g.last_success):
        return False
    if g.last_tool == -1:
        return not g.last_success
    return bool(g.d6 if g.last_tool else g.tosses)


def load_game(g: "Game", path: str) -> None:
    """
    Читает CSV; при ошибке оставляет чистое состояние и защищает
    файл.

    :param path: Путь к файлу CSV этой версии игры.
    :type path: str
    :return: None; загружает состояние или записывает сообщение об
        ошибке.
    :rtype: None
    """
    if not os.path.exists(path):
        return
    try:
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f, strict=True))
        g.__init__()
        g.starter = 0
        data = {}
        for row in rows:
            if len(row) != 2 or row[0] in data:
                raise ValueError
            data[row[0]] = row[1]
        name = data.pop("slot_name", "")
        if len(name) > 24 or name and not name.isprintable():
            raise ValueError
        g.slot_name = name
        if "starter_left" in data:
            value = data.pop("starter_left")
            if value not in tuple("01234567"):
                raise ValueError
            g.starter = int(value)
        elif "starter" in data:
            value = data.pop("starter")
            if value not in tuple("0123"):
                raise ValueError
            g.starter = int(value) + 4 if value != "0" else 0

        fields = set(g.fields) | set(g.altar_fields) | set(g.history)
        short = set(g.fields[:7]) | {
            "start", "luck", "reward", "shield", "speed", "charm",
            "combo", "boost", "silver", "death_coin",
        }
        keys = set(data)
        if keys not in (short, short - {"death_coin"}):
            if not fields | set(nodes) <= keys:
                raise ValueError
        for k, v in data.items():
            if len(v) > 40 or str(int(v)) != v:
                raise ValueError
            value = int(v)
            if k in nodes:
                g.level[k] = value
            elif k == "automatic":
                g.auto = value
            elif k in fields:
                setattr(g, k, value)
            elif value != (-1 if k in ("next_tool", "follow_tool") else 0):
                # Сохранение более полной версии нельзя обрезать с потерей покупок.
                raise ValueError
        if not valid(g):
            raise ValueError
        g.face = g.last_face or 1
    except (ValueError, OSError, csv.Error, IndexError):
        g.__init__()
        g.blocked = True
        g.error = "Ошибка чтения CSV. Игра без сохранения."


def save_game(g: "Game", path: str) -> None:
    """
    Пишет CSV во временный файл и заменяет оригинал одной операцией.

    :param path: Путь к файлу CSV, который нужно записать.
    :type path: str
    :return: None; пропускает повреждённый файл, сообщает об ошибке
        записи.
    :rtype: None
    """
    if g.blocked:
        return
    if (g.returns or g.departed) and not g.keep_returns():
        g.returns = g.departed = 0
    try:
        with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(save_values(g).items())
            f.flush()
            os.fsync(f.fileno())
        # Меняем основной файл только после записи временного.
        os.replace(path + ".tmp", path)
        g.error = ""
    except OSError:
        g.error = "Не удалось сохранить CSV."
