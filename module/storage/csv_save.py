"""Чтение, проверка и запись сохранения."""

import csv
import os

from module.gameplay.catalog import nodes


def save_values(game) -> dict[str, int]:
    """Собирает значения для записи CSV в установленном порядке.

    :return: Поля состояния и уровни по их строковым ключам.
    :rtype: dict[str, int]
    """
    values = (
        game.balance,
        game.heads,
        game.tosses,
        game.streak,
        game.best,
        game.dark,
        game.animation,
    )
    d = dict(zip(game.fields, map(int, values)))
    d.update(game.level)
    return d


def validate_save(game) -> bool:
    """Проверяет согласованность счётчиков, настроек и дерева.

    :return: True, если состояние проходит проверки сохранения.
    :rtype: bool
    """
    if not 0 <= game.streak <= game.best <= game.heads <= game.tosses:
        return False
    if game.heads > (game.tosses - game.heads) * game.best + game.streak:
        return False
    if game.streak < game.best and game.streak + game.best > game.heads:
        return False
    if game.dark not in (0, 1) or game.animation not in (0, 1):
        return False
    for k, i in game.level.items():
        if not 0 <= i <= nodes[k].limit or i and not game.available(k):
            return False
    return True


def load_game(game, path: str) -> None:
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
        keys = [r[0] for r in rows]
        current = list(save_values(game))
        if keys != current or any(len(r) != 2 for r in rows):
            raise ValueError
        game.reset()
        values = []
        for k, v in rows:
            if len(v) > 40 or str(int(v)) != v:
                raise ValueError
            if k in game.level:
                game.level[k] = int(v)
            else:
                values.append(int(v))
        (
            game.balance,
            game.heads,
            game.tosses,
            game.streak,
            game.best,
            game.dark,
            game.animation,
        ) = values
        if not validate_save(game):
            raise ValueError
    except (ValueError, OSError, csv.Error, IndexError):
        game.reset()
        game.blocked = True
        game.error = "Ошибка чтения CSV. Игра без сохранения."


def save_game(game, path: str) -> None:
    """
    Пишет CSV во временный файл и заменяет оригинал одной операцией.

    :param path: Путь к файлу CSV, который нужно записать.
    :type path: str
    :return: None; пропускает повреждённый файл, сообщает об ошибке
        записи.
    :rtype: None
    """
    if game.blocked:
        return
    try:
        with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(save_values(game).items())
            f.flush()
            os.fsync(f.fileno())
        # Меняем основной файл только после записи временного.
        os.replace(path + ".tmp", path)
        game.error = ""
    except OSError:
        game.error = "Не удалось сохранить CSV."
