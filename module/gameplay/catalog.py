"""Каталог улучшений и их зависимости."""

nodes = {}


class Upgrade:
    """Описывает один узел дерева улучшений.

    Хранит имя, значок, место на карте, цену и предел уровня. В parents
    перечислены требуемые уровни по ключам. Купленные уровни хранит
    CoinGame, а не каталог.
    """

    def __init__(
        self,
        key: str,
        title: str,
        icon: str,
        x: float,
        row: int,
        cost: int,
        limit: int,
        parents: dict[str, int],
        text: str,
    ) -> None:
        """Создаёт описание узла и регистрирует его в общем каталоге.

        :param key: Уникальный ключ нового улучшения.
        :type key: str
        :param title: Название, видимое на карте и в панели.
        :type title: str
        :param icon: Имя PNG-текстуры значка без расширения.
        :type icon: str
        :param x: Горизонтальное смещение узла от центра карты.
        :type x: float
        :param row: Номер ряда карты; 0 соответствует её началу.
        :type row: int
        :param cost: Начальная цена в валюте дерева.
        :type cost: int
        :param limit: Предельный уровень покупки.
        :type limit: int
        :param parents: Ключи обязательных узлов и минимальные уровни.
        :type parents: dict[str, int]
        :param text: Русское описание эффекта.
        :type text: str
        :return: None; заполняет поля и добавляет узел под его ключом.
        :rtype: None
        """
        self.title = title
        self.icon = icon
        self.x = x
        self.row = row
        self.cost = cost
        self.limit = limit
        self.parents = parents
        self.text = text
        nodes[key] = self


Upgrade(
    "start", "Начало", "flag", 0, 0, 1, 1, {}, "Открывает первые четыре ветки."
)
Upgrade(
    "luck",
    "Повышение удачи",
    "leaf",
    -330,
    1,
    15,
    6,
    {"start": 1},
    "Шанс орла +3 п. п. за уровень.",
)
Upgrade(
    "reward",
    "Награда за орла",
    "plus",
    -110,
    1,
    20,
    8,
    {"start": 1},
    "За орла ещё +0,50 за уровень.",
)
Upgrade(
    "shield",
    "Снижение штрафов",
    "shield",
    110,
    1,
    12,
    6,
    {"start": 1},
    "Потеря на решке меньше на 0,12 за уровень.",
)
Upgrade(
    "speed",
    "Быстрый бросок",
    "bolt",
    330,
    1,
    25,
    10,
    {"start": 1},
    "Время броска ×0,85 за уровень.",
)
Upgrade(
    "charm",
    "Талисман",
    "star",
    -310,
    2,
    95,
    1,
    {"luck": 2, "reward": 1},
    "Шанс орла +4 п. п.",
)
Upgrade(
    "combo",
    "Серия",
    "flame",
    -105,
    2,
    90,
    4,
    {"reward": 2},
    "Ещё +0,20 за каждого орла в серии, до 10 орлов. За уровень.",
)
Upgrade(
    "boost",
    "Крупный номинал",
    "crown",
    105,
    2,
    150,
    3,
    {"reward": 2, "shield": 1},
    "Базовая награда за орла +25% за уровень.",
)
Upgrade(
    "silver",
    "Лунное серебро",
    "moon",
    315,
    2,
    350,
    1,
    {"speed": 2, "shield": 2},
    "Серебряная монетка. Штраф за решку меньше на 0,10.",
)

Upgrade(
    "death_coin",
    "Тайный отблеск",
    "moon",
    0,
    3,
    220,
    8,
    {"charm": 1},
    "Шанс первого death +0,05 п. п. за уровень. "
    "Каждый death: выигрыш ×1,10, штраф ×0,99.",
)
