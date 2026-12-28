"""Язык, оформление и номер последнего открытого слота."""

import csv
import os

defaults = ("ru", 0, 1, 0, 0)


def load_settings(root: str) -> tuple[str, int, int, int, int]:
    """Читает общие настройки, не затрагивая игровые слоты."""
    try:
        path = os.path.join(root, "settings.csv")
        with open(path, encoding="utf-8", newline="") as f:
            (row,) = list(csv.reader(f, strict=True))
        language, dark, animation, slot, imported = row
        if (
            language in ("ru", "en")
            and dark in ("0", "1")
            and animation in ("0", "1")
            and slot.isascii() and slot.isdecimal()
            and imported in ("0", "1")
        ):
            return (
                language,
                int(dark),
                int(animation),
                int(slot),
                int(imported),
            )
    except (OSError, ValueError, csv.Error):
        pass
    return defaults


def save_settings(
    root: str,
    language: str,
    dark: int,
    animation: int,
    slot: int,
    imported: int,
) -> bool:
    """Атомарно обновляет общие настройки."""
    path = os.path.join(root, "settings.csv")
    try:
        with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow((language, dark, animation, slot, imported))
            f.flush()
            os.fsync(f.fileno())
        os.replace(path + ".tmp", path)
    except OSError:
        return False
    return True
