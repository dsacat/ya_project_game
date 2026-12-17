"""Имена слотов и перенос сохранения из предыдущего архива."""

import csv
import os

from module.gameplay.state import CoinGame
from module.storage.csv_save import load_game, save_values

slot_numbers = (1, 2, 3)


def slot_path(root: str, slot: int) -> str:
    """Возвращает путь к CSV конкретного слота."""
    return os.path.join(root, "saves", f"slot_{slot}.csv")


def read_profile(path: str) -> tuple[str, CoinGame]:
    """Возвращает состояние файла и загруженную игру."""
    game = CoinGame()
    if not os.path.lexists(path):
        return "empty", game
    if os.path.islink(path) or not os.path.isfile(path):
        return "damaged", game
    load_game(game, path)
    return ("damaged" if game.blocked else "ready"), game


def create_slot(root: str, slot: int, game: CoinGame) -> bool:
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
