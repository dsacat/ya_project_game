"""Имена слотов и перенос сохранения из предыдущего архива."""

import csv
import os

from monetka.gameplay.game import Game
from monetka.storage.csv_save import load_game, save_values


def slot_numbers(root: str) -> list[int]:
    """Собирает номера существующих слотов, включая старые сохранения."""
    try:
        files = os.listdir(os.path.join(root, "saves"))
    except FileNotFoundError:
        return []
    numbers = []
    for name in files:
        if name.startswith("slot_") and name.endswith(".csv"):
            s = name[5:-4]
            if s.isascii() and s.isdecimal() and not s.startswith("0"):
                numbers.append(int(s))
    return sorted(numbers)


def slot_path(root: str, slot: int) -> str:
    """Возвращает путь к CSV конкретного слота."""
    return os.path.join(root, "saves", f"slot_{slot}.csv")


def read_profile(path: str) -> tuple[str, Game]:
    """Возвращает состояние файла и загруженную игру."""
    game = Game()
    if not os.path.lexists(path):
        return "empty", game
    if os.path.islink(path) or not os.path.isfile(path):
        return "damaged", game
    load_game(game, path)
    return ("damaged" if game.blocked else "ready"), game


def create_slot(root: str, slot: int, game: Game) -> bool:
    """Записывает новый слот и никогда не заменяет существующий."""
    path = slot_path(root, slot)
    created = False
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "x", encoding="utf-8", newline="") as f:
            created = True
            csv.writer(f).writerows(save_values(game).items())
            f.flush()
            os.fsync(f.fileno())
    except OSError:
        if created:
            try:
                os.unlink(path)
            except OSError:
                pass
        return False
    return True
