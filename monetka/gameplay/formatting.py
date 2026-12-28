"""Формат чисел на игровых экранах."""

from .game import money


def seconds(t: float) -> str:
    """Форматирует время для русской подписи в интерфейсе.

    :param t: Длительность в секундах.
    :type t: float
    :return: Длительность с двумя знаками после запятой и суффиксом «с».
    :rtype: str
    """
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
        s = money(a) if coins else f"{a:,}".replace(",", " ")
        if language == "en":
            return s.replace(",", ".").replace(" ", ",")
        return s
    base, power = f"{abs(a):.5e}".split("e")
    base = base.rstrip("0").rstrip(".").replace(".", ",")
    sign = "−" if a < 0 else ""
    return f"≈{sign}{base} × 10^{int(power) - 2 * coins}"


def signed(a: int) -> str:
    """Добавляет знак плюса к положительному изменению баланса.

    :param a: Сумма в сотых долях, может быть отрицательной.
    :type a: int
    :return: Сумма с плюсом, минусом или без знака для нуля.
    :rtype: str
    """
    return ("+" if a > 0 else "") + money(a)


def percent(value: float, language: str) -> str:
    """Показывает дробный шанс без лишних нулей."""
    label = f"{value:.2f}".rstrip("0").rstrip(".") + "%"
    return label.replace(".", ",") if language == "ru" else label
