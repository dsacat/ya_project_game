"""Экономика, броски и сбросы."""


import math
import random
from copy import copy
from time import time_ns

from monetka.gameplay.progression import bonus, coin_base, costs
from monetka.storage.csv_save import save_game

from . import upgrade_levels
from .catalog import branch, dice_guard, dice_pace, nodes, objects


session = time_ns()
coin_turn_time = 0.12
gods = (
    ("Бог ручьёв", "Шанс орла выше на 2 п. п."),
    ("Бог холмов", "Штраф за решку меньше на 0,05."),
    ("Бог рощ", "+15% за орла после решки."),
    ("Бог долин", "+20% за первого орла в забеге."),
    ("Бог полей", "+25% за каждого пятого орла."),
    ("Бог ветров", "Время броска монеты меньше на 10%."),
    ("Бог тумана", "Штраф на кубиках меньше на 0,04."),
    ("Бог дождя", "+10% за победу на чётной грани."),
    ("Бог грома", "+20% за максимальную грань кубика."),
    ("Бог льда", "+15% за младшую выигрышную грань."),
    ("Бог пламени", "+15% к выигрышу с комбо."),
    ("Бог металла", "+10% за орла на серебряной монете."),
    ("Бог зеркал", "+25% за повтор выигрышной грани."),
    ("Бог дорог", "Время броска кубиков меньше на 10%."),
    ("Бог морей", "+30% за победу на каждом десятом броске предмета."),
    ("Бог глубин", "+25% к выигрышу при отрицательном балансе."),
    ("Бог сумерек", "+15% за победу на нечётной грани."),
    ("Бог ночи", "С «Тайным отблеском» шанс death на монете +0,10 п. п."),
    ("Бог снов", "Со «Сбоем грани» шанс death на кубиках +0,10 п. п."),
    ("Бог луны", "Начальная цена осколка ниже на 2,50 монеты."),
    ("Бог рассвета", "+25% к выигрышам на первых 10 бросках предмета."),
    ("Бог солнца", "Начальная цена звезды ниже на один осколок."),
    ("Бог звёзд", "+25% за победу на броске № 4, 9, 16, 25…"),
    ("Бог небес", "+20% к выигрышам на D6."),
    ("Бог времени", "Каждый death даёт ещё +5 п. п. к множителю выигрыша."),
    ("Бог вечности", "+50% за каждого орла с одиннадцатого в серии."),
    ("Бог судьбы", "???"),
)


def weight(key: str) -> int:
    """Оценивает силу эффекта в процентах от цены своего ряда."""
    if key.startswith("open"):
        return 165
    if key.startswith("b") and key[1].isdigit():
        _, row, column = key.split("_")
        if column == "5":
            return (125, 100, 120, 145, 155, 150)[int(row)]
        return (115, 150, 100, 120, 135)[int(column)]
    return {
        "seed": 150, "auto": 160, "sun": 225, "gold": 175,
        "legacy": 130, "flow": 125, "dust": 145, "ray": 155,
        "combo_double": 155, "combo_echo": 135, "combo_ladder": 145,
        "combo_rhythm": 120, "death_boost": 135,
    }.get(key, 100)


def price_table() -> dict[str, tuple[int, ...]]:
    """Считает цены по ряду дерева и валюте, не меняя ключи сохранений."""
    table = {}
    for key, node in nodes.items():
        if key in costs:
            table[key] = costs[key]
            continue
        row = node.row
        amount = node.cost
        rate = weight(key)
        values = []
        for level in range(node.limit):
            old = (21 * amount + 9) // 10
            if key == "start":
                value = 1
            elif node.tree == 0 and 3 <= row <= 30:
                # В чеканке цена от ×7, через каждые семь рядов ещё ×1.
                value = (old * (46 + row) + 6) // 7
            elif node.tree == 0 and row >= 31:
                base = round(350000 * 1.14 ** (row - 31))
                value = base + math.isqrt(base * old)
                value = value * (100 + 32 * level) // 100
            elif node.tree and row >= 3:
                if node.tree == 1:
                    base = 6 + row * 3 + row ** 2 // 30
                else:
                    base = 5 + row + row ** 2 // 80
                value = base + math.isqrt(base * old) // 2
                value += (base * level) // 3
            else:
                value = old
            values.append((value * rate + 99) // 100)
            amount = (amount * 8 + 4) // 5
        table[key] = tuple(values)

    # Общая карточка продолжает дорожать при переходе к следующему ключу.
    for keys in upgrade_levels.groups.values():
        last = 0
        for key in keys:
            values = []
            for value in table[key]:
                last = max(value, last + max(1, last // 20))
                values.append(last)
            table[key] = tuple(values)
    return table


prices = price_table()


def price(k: str, level: int) -> int:
    """Считает цену уровня. Надбавка не действует на «Начало».

    :param k: Ключ улучшения в каталоге.
    :type k: str
    :param level: Уже купленный уровень выбранного улучшения.
    :type level: int
    :return: Цена в сотых долях баланса или в целых единицах другой
        валюты.
    :rtype: int
    """
    return prices[k][level]


def money(a: int) -> str:
    """Форматирует сумму для экрана с запятой и знаком минуса.

    :param a: Сумма в сотых долях, может быть отрицательной.
    :type a: int
    :return: Готовая строка с двумя знаками после запятой.
    :rtype: str
    """
    s = f"{abs(a) // 100:,}".replace(",", " ")
    return ("−" if a < 0 else "") + s + f",{abs(a) % 100:02d}"


def required(n: int) -> int:
    """Считает порог серии для следующего перерождения.

    :param n: Число завершённых перерождений.
    :type n: int
    :return: Требуемое число орлов подряд, от 12 до 30.
    :rtype: int
    """
    k = 0
    while k < 18 and n >= k + 1:
        k += 1
        n -= k
    return 12 + k


def units(a: int, cost: int) -> int:
    """Считает доступные единицы при линейном росте цены.

    :param a: Запас в тех же единицах, в которых задана цена.
    :type a: int
    :param cost: Цена первой единицы в целых долях исходной валюты.
    :type cost: int
    :return: Число целых единиц, доступное при заданном запасе.
    :rtype: int
    """
    return (math.isqrt(1 + 8 * (max(0, a) // cost)) - 1) // 2


class Game:
    """Держит игровое состояние и применяет правила.

    Хранит баланс в сотых долях, уровни, статистику и настройки.
    Управляет активным предметом, таймером, валютами сброса и
    сохранением. Окно запускает бросок через start, обновляет его через
    update, а покупку выполняет через buy.
    """

    fields = (
        "balance",
        "heads",
        "tosses",
        "streak",
        "best",
        "dark",
        "animation",
        "shards",
        "stars",
        "rebirths",
        "item",
        "automatic",
        "d6",
    )
    god_count = len(gods)
    altar_fields = ("slain", "returns", "departed", "ending", "pending")
    history = ("last_face", "coin_run", "coin_pattern")
    history += ("last_tool", "last_success", "last_win")

    def __init__(self) -> None:
        """Создаёт новый игровой экземпляр с начальными настройками.

        :return: None; инициализирует счётчики, уровни и настройки.
        :rtype: None
        """
        self.slot_name = ""
        self.starter = 7
        self.dark = 0
        self.animation = 1
        self.level = {k: 0 for k in nodes}
        self.error = ""
        self.blocked = False
        self.shards = self.stars = self.rebirths = 0
        self.slain = self.returns = self.departed = 0
        self.ending = self.pending = 0
        self.new_run()

    def new_run(self) -> None:
        """
        Обнуляет состояние забега, не трогая постоянные валюты и уровни.

        :return: None; сбрасывает баланс, предмет, таймер и статистику.
        :rtype: None
        """
        self.remaining = 0
        self.last_tool = -1
        self.last_success = self.last_win = 0
        self.next_side = 0
        self.pending_death = self.death_count = 0
        self.last_face = self.coin_pattern = self.coin_run = 0
        self.combo_name = ""
        self.result = ""
        self.gain = 0
        self.balance = self.heads = self.tosses = self.streak = self.best = 0
        self.item = self.d6 = self.auto = 0
        self.face = 1


    def available(self, k: str) -> bool:
        """Проверяет только требования к разблокировке покупок.

        :param k: Ключ улучшения в каталоге.
        :type k: str
        :return: True, если уровни всех обязательных узлов достаточны.
        :rtype: bool
        """
        return all(
            self.level[a] >= b for a, b in nodes[k].parents.items()
        )

    def funds(self, tree: int) -> int:
        """Возвращает баланс нужного дерева улучшений.

        :param tree: Номер дерева: 0 — монетки, 1 — осколков, 2 — звёзд.
        :type tree: int
        :return: Сотые доли баланса, целые осколки или целые звёзды.
        :rtype: int
        """
        return [self.balance, self.shards, self.stars][tree]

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
            and not self.pending
            and i < n.limit
            and self.available(k)
            and self.funds(n.tree) >= price(k, i)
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
        if nodes[k].tree == 0:
            self.balance -= a
        elif nodes[k].tree == 1:
            self.shards -= a
        else:
            self.stars -= a
        self.level[k] += 1
        return True

    def select(self, s: int) -> bool:
        """Меняет активный предмет и убирает показ прошлого результата.

        :param s: Код предмета: 0 — монетка, 6, 8 и 12 — кубики.
        :type s: int
        :return: True, если выбранный предмет доступен и бросок не идёт.
        :rtype: bool
        """
        if (
            self.remaining
            or self.pending
            or s not in objects
            or s
            and not self.level[f"open{s}"]
        ):
            return False
        if s != self.item:
            self.last_face = self.coin_pattern = self.coin_run = 0
            self.death_count = 0
            self.combo_name = ""
        self.item = s
        self.result = ""
        self.face = 1
        return True

    def reset_price(self, tree: int) -> int:
        """Считает базовую стоимость единицы новой валюты.

        :param tree: Уровень сброса: 1 — перерождение, 2 — вознесение.
        :type tree: int
        :return: Для осколка — сотые доли баланса; для звезды — осколки.
        :rtype: int
        """
        if tree == 1:
            discount = 15000 * self.level["dust"] + 250 * (self.slain >= 20)
            return 100000 - discount
        return 1000 - (self.slain >= 22)

    def award(self, tree: int) -> int:
        """Показывает награду сброса по текущему остатку валюты.

        :param tree: Уровень сброса: 1 — перерождение, 2 — вознесение.
        :type tree: int
        :return: Число осколков или звёзд без проверки порога серии.
        :rtype: int
        """
        n = units(self.funds(tree - 1), self.reset_price(tree))
        n *= self.multiplier()
        return n

    def reset(self, tree: int) -> bool:
        """Начисляет новую валюту и сбрасывает нижние уровни прогресса.

        :param tree: Уровень сброса: 1 — перерождение, 2 — вознесение.
        :type tree: int
        :return: True, если хватило валюты и выполнены требования
            сброса.
        :rtype: bool
        """
        if self.remaining or self.pending or tree not in (1, 2):
            return False
        n = self.award(tree)
        if not n or self.best < self.required_streak(tree):
            return False
        if tree == 1:
            self.shards += n
            self.rebirths += 1
        else:
            self.stars += n
            self.shards = self.rebirths = 0
        self.clear_run(tree)
        return True

    def clear_run(self, tree: int) -> None:
        """Сбрасывает забег и уровни ниже выбранного дерева.

        :param tree: Номер дерева, с которого сохраняются покупки.
        :type tree: int
        :return: None. Достижения алтаря остаются в профиле.
        :rtype: None
        """
        for k in nodes:
            if nodes[k].tree < tree:
                self.level[k] = 0
        self.new_run()
        self.starter = 0
        self.returns = self.departed = 0

    def multiplier(self) -> int:
        """Считает постоянный множитель дохода всех трёх валют.

        :return: Один плюс число побеждённых богов до последнего.
        :rtype: int
        """
        return 1 + min(self.slain, len(gods) - 1)

    def offering(self) -> tuple[int, int, int]:
        """Считает цену следующей жертвы в трёх валютах.

        :return: Сотые доли монет, осколки и звёзды.
        :rtype: tuple[int, int, int]
        """
        n = (self.slain + 1) ** 2
        return 100_000_000 * n, 1200 * n, 40 * n

    def required_streak(self, tree: int) -> int:
        """Для вознесения и алтаря удваивает порог перерождения."""
        return required(self.rebirths) * (1 if tree == 1 else 2)

    def affordable(self) -> bool:
        """Проверяет рекорд забега и все три цены жертвы."""
        if self.ending or self.best < self.required_streak(2):
            return False
        return all(self.funds(i) >= a for i, a in enumerate(self.offering()))

    def keep_returns(self) -> bool:
        """Сохраняет отметки выхода у последнего бога из старых CSV."""
        if self.ending or self.slain != len(gods) - 1:
            return False
        # До 0.9.1 порог был в десять раз ниже, серия не требовалась.
        return all(self.funds(i) >= a // 10
                   for i, a in enumerate(self.offering()))

    def remainder(self) -> int:
        """Вычисляет награду с остатка монет после оплаты жертвы.

        :return: Число осколков с прежним множителем.
        :rtype: int
        """
        a = self.funds(0) - self.offering()[0]
        return units(a, self.reset_price(1)) * self.multiplier()

    def sacrifice(self, path: str) -> bool:
        """Оплачивает одну жертву и записывает новое перерождение.

        :param path: Путь к сохранению игрока.
        :type path: str
        :return: True, если весь переход записан в профиль.
        :rtype: bool
        """
        if self.blocked or self.remaining or not self.affordable():
            return False
        g = copy(self)
        g.level = self.level.copy()
        _, shards, stars = self.offering()
        g.shards += self.remainder() - shards
        g.stars -= stars
        g.slain += 1
        g.rebirths += 1
        g.clear_run(1)
        if g.slain == len(gods):
            g.ending = g.pending = 1
        save_game(g, path)
        if g.error:
            self.error = g.error
            return False
        self.__dict__.update(vars(g))
        return True

    def leave(self, path: str) -> None:
        """Отмечает выход из игры при доступной последней жертве.

        :param path: Путь к сохранению игрока.
        :type path: str
        :return: None. Счётчик меняется при следующем запуске.
        :rtype: None
        """
        if self.slain == len(gods) - 1 and self.affordable():
            self.departed = session
            save_game(self, path)

    def reopen(self, path: str) -> None:
        """Засчитывает выход из прошлого процесса ровно один раз.

        :param path: Путь к загруженному профилю.
        :type path: str
        :return: None. При третьем запуске закрепляет выбор в CSV.
        :rtype: None
        """
        if not self.departed or self.departed == session:
            return
        if self.slain != len(gods) - 1 or not self.affordable():
            return
        g = copy(self)
        g.departed = 0
        g.returns += 1
        if g.returns == 3:
            g.ending = 2
            g.pending = 1
            g.returns = 0
        save_game(g, path)
        if g.error:
            self.error = g.error
        else:
            self.__dict__.update(vars(g))

    def extra(self, r: int) -> int:
        """Читает специальный узел активного предмета в выбранном ряду.

        :param r: Номер ряда (от 0) в ветке предмета.
        :type r: int
        :return: Купленный уровень крайнего правого узла ряда.
        :rtype: int
        """
        return self.level.get(branch(self.item, r, 5), 0)

    def death_key(self) -> str:
        """Находит ключ шанса death для выбранного предмета.

        :return: Ключ шанса монетки или кубиков.
        :rtype: str
        """
        return "death_dice" if self.item else "death_coin"

    def death_chance(self) -> int:
        """Считает шанс первого death.

        :return: Число успешных значений из 10 000.
        :rtype: int
        """
        key = self.death_key()
        p = bonus[key][self.level[key]]
        if p and self.slain >= (19 if self.item else 18):
            p += 10
        return p

    def death_cap(self) -> int:
        """Считает предел числа death за бросок.

        :return: Единица плюс уровень повтора для активного предмета.
        :rtype: int
        """
        return 1 + self.level[self.death_key() + "_cap"]

    def death_denominator(self, i: int) -> int:
        """Считает делитель шанса при проверке очередного повтора.

        :param i: Номер повтора после первого death, начиная с 1.
        :type i: int
        :return: База в заданной степени с округлением до целого.
        :rtype: int
        """
        b = 10 - self.level["death_base"]
        step = 1 - 0.25 * self.level["death_step"]
        e = max(1, 1 + (i - 1) * step - self.level["death_exp"])
        return round(b**e)

    def roll_death(self) -> int:
        """Проверяет первый death и продолжает до первого отказа.

        :return: Число срабатываний в предстоящем броске.
        :rtype: int
        """
        p = self.death_chance()
        if not p or random.randrange(10000) >= p:
            return 0
        n = 1
        while n < self.death_cap():
            if random.randrange(self.death_denominator(n)):
                break
            n += 1
        return n

    def death_gain(self, a: int, n: int) -> int:
        """Применяет множитель n раз и округляет один раз в конце.

        :param a: Обычный результат броска в сотых долях баланса.
        :type a: int
        :param n: Сколько раз сработал death.
        :type n: int
        :return: Изменение баланса в сотых долях со знаком.
        :rtype: int
        """
        if not n:
            return a
        bonus = self.level[self.death_key() + "_bonus"]
        bonus += self.level["death_boost"] + (self.slain >= 25)
        p = 110 + 5 * bonus if a >= 0 else 99
        b = 100**n
        k = (abs(a) * p**n + b // 2) // b
        return k if a >= 0 else -k

    def chance(self) -> float:
        """Считает шанс орла по купленным улучшениям.

        :return: Процент с точностью до сотых.
        :rtype: float
        """
        lv = self.level
        chance = (
            4800
            + bonus["luck"][lv["luck"]]
            + bonus["charm"][lv["charm"]]
            + bonus["patron"][lv["patron"]]
            + 200 * (self.slain >= 1)
            + 75 * lv[branch(0, 0, 5)]
        )
        if self.starter:
            chance = max(5500, chance)
        return chance / 100

    def duration(self, extra: int = 0) -> float:
        """Считает игровое время броска; настройка анимации не влияет.

        :param extra: Сколько условных уровней ускорения добавить к
            купленным.
        :type extra: int
        :return: Число секунд с округлением до сотых.
        :rtype: float
        """
        lv = self.level
        t = (500 - bonus["speed"][lv["speed"] + extra]) / 100
        t *= (
            dice_pace.get(self.item, 0.95) ** self.extra(2)
            * 0.9 ** lv["flow"]
            * 0.8 ** lv["ray"]
        )
        if self.slain >= (14 if self.item else 6):
            t *= 0.9
        return round(t, 2)

    def penalty(self, face: int = 0) -> int:
        """Считает потерю за проигрыш с учётом купленных защит.

        :param face: Проигрышная грань, 0 — показать верхнюю границу.
        :return: Положительная сумма в сотых долях баланса.
        :rtype: int
        """
        lv = self.level
        gift = 4 * (self.slain >= 7) if self.item else 5 * (self.slain >= 2)
        silver = self.last_success and self.last_tool == self.item
        a = (
            99
            - bonus["shield"][lv["shield"]]
            - 10 * lv["silver"] * silver
            - dice_guard.get(self.item, 3) * self.extra(1)
            - gift
        )
        return max(1, a)

    def count(self) -> int:
        """Возвращает число законченных бросков активного предмета.

        :return: Счётчик монетки либо выбранного вида кубика.
        :rtype: int
        """
        return self.d6 if self.item else self.tosses

    def combo_state(self, face: int) -> tuple[str, int]:
        """Проверяет сочетания, которые завершаются этой победой.

        :param face: Грань кубика или 1 для орла.
        :type face: int
        :return: Подпись активных комбо и добавка в сотых долях.
        :rtype: tuple[str, int]
        """
        lv = self.level
        names = []
        a = 0
        if self.item:
            if face <= self.item // 2:
                return "", 0
            if lv["combo_echo"] and self.last_face == face:
                names.append("Эхо граней")
                a += bonus["combo_echo"][lv["combo_echo"]] * face
            if (
                lv["combo_ladder"]
                and self.item // 2 < self.last_face == face - 1
            ):
                names.append("Лесенка")
                a += bonus["combo_ladder"][lv["combo_ladder"]] * face
        else:
            if (lv["combo_rhythm"] and self.coin_run == 3
                    and self.coin_pattern == 2):
                names.append("Ритм монетки")
                a += bonus["combo_rhythm"][lv["combo_rhythm"]]
            if lv["combo_double"] and self.streak % 2:
                names.append("Двойной орёл")
                a += bonus["combo_double"][lv["combo_double"]]
        return " + ".join(names), a

    def combo_bonus(self, face: int) -> int:
        """Возвращает только надбавку от комбо перед броском.

        :param face: Грань кубика или 1 для орла.
        :type face: int
        :return: Добавка к выигрышу в сотых долях.
        :rtype: int
        """
        return self.combo_state(face)[1]

    def favor(self, face: int, combo: bool) -> int:
        """Складывает проценты от даров за текущую победу.

        :param face: Выигрышная грань или 1 для орла.
        :type face: int
        :param combo: Сработало ли хотя бы одно комбо.
        :type combo: bool
        :return: Прибавка в процентах до общего множителя алтаря.
        :rtype: int
        """
        k = self.slain
        s = self.item
        n = self.count() + 1
        a = 0
        if s:
            if k >= 8 and face % 2 == 0:
                a += 10
            if k >= 9 and face == s:
                a += 20
            if k >= 10 and face == s // 2 + 1:
                a += 15
            if k >= 13 and face == self.last_face:
                a += 25
            if k >= 17 and face % 2:
                a += 15
            if k >= 24 and s == 6:
                a += 20
        else:
            if k >= 3 and self.tosses and not self.streak:
                a += 15
            if k >= 4 and not self.heads:
                a += 20
            if k >= 5 and (self.heads + 1) % 5 == 0:
                a += 25
            if k >= 12 and self.level["silver"]:
                a += 10
            if k >= 26 and self.streak >= 10:
                a += 50
        if k >= 11 and combo:
            a += 15
        if k >= 15 and n % 10 == 0:
            a += 30
        if k >= 16 and self.balance < 0:
            a += 25
        if k >= 21 and n <= 10:
            a += 25
        if k >= 23 and n > 1 and math.isqrt(n) ** 2 == n:
            a += 25
        return a

    def reward(self, face: int = 1) -> int:
        """Считает выигрыш следующего броска в текущем состоянии.

        :param face: Число на выигрышной грани; для монетки не
            учитывается.
        :type face: int
        :return: Размер выигрыша в сотых долях баланса.
        :rtype: int
        """
        lv = self.level
        s = self.item
        i = list(objects).index(s)
        n = self.count() + 1
        streak = self.streak
        chain = min(streak + 1, 10)
        if s:
            a = face * 95
            cond = [
                True,
                face % 2 == 0,
                face % 2 == 1,
                face == s,
                face <= s // 2 + 2,
                n % 3 == 0,
            ]
            m = face
        else:
            a = coin_base(lv)
            series = bonus["combo"][lv["combo"]]
            a += series * chain + 100 * lv["open0"]
            cond = [
                True,
                chain >= 2,
                chain >= 4,
                n % 3 == 0,
                chain == 1,
                (self.heads + 1) % 5 == 0,
            ]
            m = chain
        b = 100
        for r in range(6):
            if cond[r]:
                v = [lv.get(branch(s, r, c), 0) for c in range(5)]
                z = (i + 1) * (r + 2)
                a += z * (25 * v[0] + 5 * m * v[2])
                a += round(
                    z * 40 * math.log(1 + max(0, self.balance) / 1000) * v[3]
                )
                a += round(z * 8 * math.sqrt(min(n, 10000)) * v[4])
                b += (8 + 2 * r - i) * v[1]
        if s:
            if face == s // 2 + 1:
                a += 300 * i * self.extra(0)
        combo = self.combo_bonus(face)
        a += combo
        c = 100 + 50 * lv["seed"] + 40 * lv["legacy"]
        total = (a * b * c * (1 + lv["sun"] + lv["gold"]) + 5000) // 10000
        if self.slain >= 3:
            total += (total * self.favor(face, bool(combo)) + 50) // 100
        return total * self.multiplier()

    def start(self) -> bool:
        """Запускает таймер, если бросок ещё не идёт.

        :return: True, если таймер запущен; иначе False.
        :rtype: bool
        """
        if self.remaining or self.pending:
            return False
        self.remaining = self.duration()
        self.pending_death = self.roll_death()
        return True

    def update(self, dt: float) -> bool:
        """Уменьшает таймер. По его окончании считает один результат.

        :param dt: Время с прошлого обновления в секундах.
        :type dt: float
        :return: True, когда бросок завершён и изменены баланс и
            статистика.
        :rtype: bool
        """
        if not self.remaining:
            if self.auto:
                self.start()
            return False
        # Таймер идёт независимо от настройки анимации.
        self.remaining = max(0, self.remaining - dt)
        if self.remaining < 0.000000001:
            self.remaining = 0
        if (
            not self.item
            and not self.next_side
            and self.remaining <= coin_turn_time
        ):
            chance = round(100 * self.chance())
            roll = random.randint(1, 10000)
            self.next_side = 1 if roll <= chance else 2
        if self.remaining:
            return False
        s = self.item
        if s:
            face = s + 1 - random.randint(1, s)
            won = face >= s // 2 + 1
            self.face = face
            self.result = f"D{s}   ·   {face}"
            value = self.reward(face) if won else -self.penalty(face)
        else:
            won = self.next_side == 1
            face = self.next_side
            self.result = "Орёл" if won else "Решка"
            value = self.reward() if won else -self.penalty()
        self.combo_name = self.combo_state(face)[0] if won else ""
        self.death_count = self.pending_death
        self.pending_death = 0
        value = self.death_gain(value, self.death_count)
        self.last_tool = s
        self.last_success = int(won)
        self.last_win = value if won else 0
        self.gain = value
        self.balance += self.gain
        if s:
            self.last_face = face
            self.d6 += 1
        else:
            self.next_side = 0
            if won:
                self.heads += 1
                self.streak += 1
                self.best = max(self.best, self.streak)
            else:
                self.streak = 0
            self.tosses += 1
            if self.starter:
                self.starter -= 1
            self.coin_run = min(3, self.coin_run + 1)
            self.coin_pattern = (self.coin_pattern << 1 | won) & 7
        return True
