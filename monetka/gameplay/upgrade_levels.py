"""Общие карточки уровней со старой стоимостью и требованиями."""

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .game import Game


groups = {'b0_1_2': ('b0_1_2', 'b0_2_2'),
 'b0_1_3': ('b0_1_3', 'b0_2_3'),
 'b0_1_4': ('b0_1_4', 'b0_2_4'),
 'seed': ('seed', 'legacy'),
 'sun': ('sun', 'gold')}
headings = {'b0_1_2': 'Серия: Звено', 'b0_1_3': 'Серия: Вклад', 'b0_1_4': 'Серия: Опыт'}
anchors = {key: head for head, keys in groups.items() for key in keys}
hidden = {key for key, head in anchors.items() if key != head}


def next_level(game: "Game", head: str) -> str:
    """Выбирает доступный старый ключ покупки из общей карточки."""
    from .catalog import nodes

    pending = [k for k in groups[head] if game.level[k] < nodes[k].limit]
    for k in pending:
        if game.available(k):
            return k
    return pending[0] if pending else head


def next_key(game: "Game", key: str) -> str:
    """Возвращает ключ следующего уровня выбранной карточки."""
    return next_level(game, key) if key in groups else key
