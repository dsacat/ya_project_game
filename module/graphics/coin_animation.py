"""Кадры и посадка монетки."""

from module.config import coin_air_time, coin_landing_time
from module.gameplay.coin import throw_duration
from module.graphics.canvas import draw_box, draw_image


def coin_frame(window) -> tuple[str, int, int]:
    """Выбирает PNG, высоту предмета и ширину тени.

    :return: Путь кадра внутри textures без расширения, смещение
        предмета вверх и прибавка к ширине тени на холсте.
    :rtype: tuple[str, int, int]
    """
    g = window.game
    k = "silver" if g.level["silver"] else "gold"
    v = 2 if g.tosses and not g.streak else 1
    frame = "end_02_tails" if v == 2 else "end_01_heads"
    y = 0
    shadow = 0
    if g.animation and window.landing > 0:
        t = 1 - window.landing / coin_landing_time
        i = round(9 * (1 - t))
        if i == 9:
            frame = "frame_000"
        elif i:
            frame = f"link_{v:02d}_{i:03d}"
        shadow = max(0, 10 - round(80 * t))
    elif g.animation and g.remaining:
        duration = throw_duration(g)
        travel = min(coin_air_time, duration - window.launch_delay)
        dt = max(0.0, travel - g.remaining)
        lift = min(0.075, travel * 0.16)
        t = min(1.0, dt / travel)
        y = round(4 * (12 + 25 * travel / coin_air_time) * t * (1 - t))
        shadow = -y // 2
        if dt < lift:
            i = round(9 * dt / lift)
            if i == 9:
                frame = "frame_000"
            elif i:
                frame = f"link_{v:02d}_{i:03d}"
        else:
            # На быстром броске оставляем время заметить death.
            spin = travel - lift
            laps = max(1, g.pending_death)
            phase = (dt - lift) / spin * laps
            lap = min(laps - 1, int(phase))
            u = phase - lap
            i = min(23, int(u * 24))
            if lap < g.pending_death:
                hold = min(0.50, max(0.125, 0.055 * laps / spin))
                a = 5 * (1 - hold) / 21
                b = a + hold
                if a <= u < b:
                    i = 5 + min(2, int(3 * (u - a) / hold))
                    frame = f"easter_{i:03d}"
                elif u < a:
                    frame = f"frame_{min(4, int(5 * u / a)):03d}"
                else:
                    i = 8 + min(15, int(16 * (u - b) / (1 - b)))
                    frame = f"frame_{i:03d}"
            else:
                frame = f"frame_{i:03d}"
    return f"animation/{k}/{frame}", y, shadow


def draw_coin(window) -> None:
    """Рисует текущий кадр предмета и его тень.

    :return: None; рисует предмет и принимает клик по нему.
    :rtype: None
    """
    frame, y, shadow = coin_frame(window)
    draw_box(window, 550, 236, 114 + shadow, 7, window.line)
    draw_box(window, 550, 236, 148 + shadow, 3, window.line)
    draw_image(window, frame, 550, 349 + y, 192, 192)
    if not window.game.remaining:
        window.buttons.append(("roll", 550, 349, 192, 192))
