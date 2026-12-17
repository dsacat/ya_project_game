"""Правила броска, награды и штрафы."""

import random


def death_chance(game) -> int:
    """Считает шанс первого death.

    :return: Число успешных значений из 10 000.
    :rtype: int
    """
    return 5 * game.level["death_coin"]


def roll_death(game) -> int:
    """Возвращает 1 при редком событии, иначе 0."""
    chance = death_chance(game)
    return int(bool(chance) and random.randrange(10000) < chance)


def apply_death_bonus(amount: int, count: int) -> int:
    """При death увеличивает выигрыш на 10% или уменьшает штраф на 1%."""
    if not count:
        return amount
    if amount >= 0:
        return (amount * 110 + 50) // 100
    return -((-amount * 99 + 50) // 100)


def heads_chance(game) -> int:
    """Считает шанс орла по купленным улучшениям.

    :return: Целое число процентов.
    :rtype: int
    """
    lv = game.level
    return 50 + 3 * lv["luck"] + 4 * lv["charm"]


def throw_duration(game, extra: int = 0) -> float:
    """Считает игровое время броска; настройка анимации не влияет.

    :param extra: Сколько условных уровней ускорения добавить к
        купленным.
    :type extra: int
    :return: Число секунд с округлением до сотых.
    :rtype: float
    """
    t = 5.00 * 0.85 ** (game.level["speed"] + extra)
    return round(t, 2)


def tails_penalty(game) -> int:
    """Считает потерю за проигрыш с учётом купленных защит.

    :return: Положительная сумма в сотых долях баланса.
    :rtype: int
    """
    lv = game.level
    return 99 - 12 * lv["shield"] - 10 * lv["silver"]


def heads_reward(game) -> int:
    """Считает выигрыш следующего броска в текущем состоянии.

    :return: Размер выигрыша в сотых долях баланса.
    :rtype: int
    """
    lv = game.level
    a = ((100 + 50 * lv["reward"]) * (4 + lv["boost"]) + 2) // 4
    return a + 20 * lv["combo"] * min(10, game.streak + 1)


def start_throw(game) -> bool:
    """Запускает таймер, если бросок ещё не идёт.

    :return: True, если таймер запущен; иначе False.
    :rtype: bool
    """
    if game.remaining:
        return False
    game.remaining = throw_duration(game)
    game.pending_death = roll_death(game)
    return True


def update_throw(game, dt: float) -> bool:
    """Уменьшает таймер. По его окончании считает один результат.

    :param dt: Время с прошлого обновления в секундах.
    :type dt: float
    :return: True, когда бросок завершён и изменены баланс и
        статистика.
    :rtype: bool
    """
    if not game.remaining:
        return False
    # Таймер идёт независимо от настройки анимации.
    game.remaining = max(0, game.remaining - dt)
    if game.remaining < 0.000000001:
        game.remaining = 0
    if game.remaining:
        return False
    if random.randint(1, 100) <= heads_chance(game):
        game.result = "Орёл"
        game.gain = heads_reward(game)
        game.heads += 1
        game.streak += 1
        game.best = max(game.best, game.streak)
    else:
        game.result = "Решка"
        game.gain = -tails_penalty(game)
        game.streak = 0
    game.tosses += 1
    game.death_count = game.pending_death
    game.pending_death = 0
    game.gain = apply_death_bonus(game.gain, game.death_count)
    game.balance += game.gain
    return True
