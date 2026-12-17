"""Состояние монетки и покупки улучшений."""

from module.gameplay.catalog import nodes
from module.gameplay.upgrades import price


class CoinGame:
    """Держит игровое состояние и применяет правила.

    Хранит баланс в сотых долях, уровни, статистику и настройки.
    Покупает улучшения; бросок и сохранение работают отдельно.
    """

    fields = (
        "balance",
        "heads",
        "tosses",
        "streak",
        "best",
        "dark",
        "animation",
    )

    def __init__(self) -> None:
        """Создаёт новый игровой экземпляр с начальными настройками.

        :return: None; инициализирует счётчики, уровни и настройки.
        :rtype: None
        """
        self.reset()

    def reset(self) -> None:
        """Возвращает баланс, уровни и настройки к начальным."""
        self.dark = 0
        self.animation = 1
        self.level = {k: 0 for k in nodes}
        self.error = ""
        self.blocked = False
        self.remaining = 0
        self.pending_death = self.death_count = 0
        self.result = ""
        self.gain = 0
        self.balance = self.heads = self.tosses = self.streak = self.best = 0

    def available(self, k: str) -> bool:
        """Проверяет только требования к разблокировке покупок.

        :param k: Ключ улучшения в каталоге.
        :type k: str
        :return: True, если уровни всех обязательных узлов достаточны.
        :rtype: bool
        """
        return all(self.level[a] >= b for a, b in nodes[k].parents.items())

    def can_buy(self, k: str) -> bool:
        """Проверяет уровень, деньги, требования и отсутствие броска.

        :param k: Ключ улучшения в каталоге.
        :type k: str
        :return: True, если сейчас можно купить следующий уровень.
        :rtype: bool
        """
        n = nodes[k]
        i = self.level[k]
        return (
            not self.remaining
            and i < n.limit
            and self.available(k)
            and self.balance >= price(k, i)
        )

    def buy(self, k: str) -> bool:
        """
        Списывает цену и увеличивает уровень. Бонусы считаются по
        уровням.

        :param k: Ключ улучшения в каталоге.
        :type k: str
        :return: True при покупке; False, если состояние не менялось.
        :rtype: bool
        """
        if not self.can_buy(k):
            return False
        a = price(k, self.level[k])
        self.balance -= a
        self.level[k] += 1
        return True
