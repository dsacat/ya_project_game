"""Вывод чисел и времени в интерфейсе."""


def money(a: int, language: str = "ru") -> str:
    """Форматирует сумму для экрана с запятой и знаком минуса.

    :param a: Сумма в сотых долях, может быть отрицательной.
    :type a: int
    :return: Готовая строка с двумя знаками после запятой.
    :rtype: str
    """
    s = f"{abs(a) // 100:,}"
    point = "." if language == "en" else ","
    if language == "ru":
        s = s.replace(",", " ")
    return ("−" if a < 0 else "") + s + f"{point}{abs(a) % 100:02d}"


def seconds(t: float, language: str = "ru") -> str:
    """Форматирует время для русской подписи в интерфейсе.

    :param t: Длительность в секундах.
    :type t: float
    :return: Длительность с двумя знаками после запятой и суффиксом «с».
    :rtype: str
    """
    if language == "en":
        return f"{t:.2f} s"
    return f"{t:.2f} с".replace(".", ",")


def number(a: int, coins: bool = False, language: str = "ru") -> str:
    """Форматирует число с учётом места на экране.

    :param a: Сумма или значение счётчика.
    :type a: int
    :param coins: Передана сумма в сотых долях монеты.
    :type coins: bool
    :return: Число с пробелами или приближённая запись от 16 цифр.
    :rtype: str
    """
    if abs(a) < 10 ** (17 if coins else 15):
        if coins:
            return money(a, language)
        s = f"{a:,}"
        return s if language == "en" else s.replace(",", " ")
    base, power = f"{abs(a):.5e}".split("e")
    base = base.rstrip("0").rstrip(".")
    if language == "ru":
        base = base.replace(".", ",")
    sign = "−" if a < 0 else ""
    return f"≈{sign}{base} × 10^{int(power) - 2 * coins}"


def signed(a: int, language: str = "ru") -> str:
    """Добавляет знак плюса к положительному изменению баланса.

    :param a: Сумма в сотых долях, может быть отрицательной.
    :type a: int
    :return: Сумма с плюсом, минусом или без знака для нуля.
    :rtype: str
    """
    return ("+" if a > 0 else "") + money(a, language)
