"""Цены улучшений."""

from module.gameplay.catalog import nodes


def price(k: str, level: int) -> int:
    """Вычисляет цену следующего уровня.

    :param k: Ключ улучшения в каталоге.
    :type k: str
    :param level: Уже купленный уровень выбранного улучшения.
    :type level: int
    :return: Цена в сотых долях баланса.
    :rtype: int
    """
    a = nodes[k].cost
    for i in range(level):
        a = (a * 8 + 4) // 5
    return a
