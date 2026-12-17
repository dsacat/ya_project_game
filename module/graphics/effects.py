"""Пиксельные эффекты поверх карты и игрового поля."""

from module.graphics.canvas import draw_box
from module.screens.tree_map import node_position

gold = (255, 198, 71)


class ScreenEffects:
    """Рисует короткие эффекты после действий игрока.

    На карте запоминает ключи, чтобы искры двигались вместе с узлами.
    """

    def __init__(self, window) -> None:
        """Привязывает эффекты к игровому окну.

        :param window: Окно с методами box и pos.
        :type window
        :return: None; создаёт таймеры эффектов.
        :rtype: None
        """
        self.window = window
        self.clear()

    def clear(self) -> None:
        """Убирает все эффекты без изменения игры.

        :return: None; обнуляет таймеры.
        :rtype: None
        """
        self.key = ""
        self.opened = []
        self.purchase = self.hit = 0.0
        self.combo = False

    def update(self, dt: float) -> None:
        """Отсчитывает время только на текущем экране.

        :param dt: Время с прошлого кадра в секундах.
        :type dt: float
        :return: None; завершает старые эффекты.
        :rtype: None
        """
        w = self.window
        if not w.game.animation:
            self.clear()
            return
        if w.page == "map":
            self.purchase = max(0.0, self.purchase - dt)
        else:
            self.purchase = 0.0
        if w.page == "home":
            self.hit = max(0.0, self.hit - dt)
        else:
            self.hit = 0.0

    def buy(self, k: str, opened: list[str]) -> None:
        """Запускает искры и подсветку новых связей.

        :param k: Ключ купленного улучшения.
        :type k: str
        :param opened: Ключи открывшихся после покупки узлов.
        :type opened: list[str]
        :return: None; запоминает начало и концы связей.
        :rtype: None
        """
        if self.window.game.animation:
            self.key = k
            self.opened = opened
            self.purchase = 0.56

    def map(self) -> None:
        """Рисует искры и след на линии до открытого узла.

        :return: None; выводит эффект под значками и подписями.
        :rtype: None
        """
        w = self.window
        if not w.game.animation or not self.purchase:
            return
        t = 1 - self.purchase / 0.56
        x, y = node_position(w, self.key)
        r = 47 + round(11 * (2 * t - t * t)) * 2
        s = 6 - 2 * int(3 * t)
        for a in (-1, 1):
            for b in (-1, 1):
                u, v = x + a * r, y + b * (r - 16)
                if 4 < u < 1096 and 64 < v < 560:
                    draw_box(w, u, v, s, s, gold)
                u, v = x + a * (r - 21), y + b * r
                if 4 < u < 1096 and 64 < v < 560:
                    draw_box(w, u, v, s, s, w.good)
        for k in self.opened:
            a, b = node_position(w, k)
            for i, size in enumerate((8, 5, 3)):
                p = t - i * 0.045
                if p < 0:
                    continue
                u = x + round((a - x) * p)
                v = y + round((b - y) * p)
                if 5 < u < 1095 and 65 < v < 559:
                    draw_box(w, u, v, size, size, gold if not i else w.good)

    def result(self, coin: bool = True) -> None:
        """Выделяет результат броска и продолжающуюся серию.

        :param coin: True, если бросали монету.
        :type coin: bool
        :return: None; запускает подсветку результата.
        :rtype: None
        """
        g = self.window.game
        if g.animation:
            self.combo = coin and g.gain > 0 and g.streak >= 2
            self.hit = 0.32

    def home(self) -> None:
        """Подчёркивает результат, не перекрывая цифры и кнопки.

        :return: None; рисует эффекты на главном экране.
        :rtype: None
        """
        w = self.window
        if not w.game.animation:
            return
        if not self.hit or (w.game.remaining and not w.landing):
            return
        t = 1 - self.hit / 0.32
        c = w.good if w.game.gain > 0 else w.red
        for a in (-1, 1):
            x = 550 + a * (22 + 3 * round(36 * t))
            y = 184 if w.game.death_count else 191
            draw_box(w, x, y, 6 + 4 * round(8 * (1 - t)), 3, c)
            if self.combo:
                x = 770 + a * (84 + round(12 * t))
                y = 56 + round(17 * t)
                s = 3 + 2 * round(4 * (1 - t))
                draw_box(w, x, y, s, 3, gold)
                draw_box(w, x, y, 3, s, gold)
