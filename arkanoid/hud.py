import pyxel

from .config import FPS, WIDTH
from .levels import LEVELS
from .ui import draw_panel


def _draw_life(x, y, active):
    color = 8 if active else 5
    pyxel.rect(x + 1, y, 2, 2, color)
    pyxel.rect(x + 4, y, 2, 2, color)
    pyxel.rect(x, y + 1, 7, 2, color)
    pyxel.rect(x + 1, y + 3, 5, 1, color)
    pyxel.rect(x + 2, y + 4, 3, 1, color)


def _draw_badge(x, text, color):
    width = len(text) * 4 + 6
    draw_panel(x, 22, width, 9, color)
    pyxel.text(x + 3, 24, text, color)
    return width


def draw_hud(lives, score, level_number, power_timers, shield_charges):
    pyxel.rect(0, 0, WIDTH, 20, 0)
    draw_panel(4, 2, 70, 16, 8)
    draw_panel(78, 2, 100, 16, 12)
    draw_panel(182, 2, 70, 16, 10)

    pyxel.text(8, 7, "VIDAS", 7)
    for index in range(5):
        _draw_life(32 + index * 8, 7, index < lives)

    level_text = f"FASE {level_number:02d}/{len(LEVELS)}"
    pyxel.text((WIDTH - len(level_text) * 4) // 2, 7, level_text, 12)

    pyxel.text(187, 4, "PUNTOS", 5)
    score_text = str(score)
    pyxel.text(247 - len(score_text) * 4, 11, score_text, 10)

    badges = []
    for name, label, color in (
        ("wide", "PAL+", 11),
        ("slow", "LENTO", 14),
        ("laser", "LASER", 10),
    ):
        remaining = power_timers.get(name, 0)
        if remaining:
            seconds = (remaining + FPS - 1) // FPS
            badges.append((f"{label}{seconds}", color))
    if shield_charges:
        badges.append((f"ESCUDO{shield_charges}", 12))

    if not badges:
        text = "ROMPE LADRILLOS - ATRAPA LOS BONUS"
        pyxel.text((WIDTH - len(text) * 4) // 2, 24, text, 5)
        return

    x = 5
    for text, color in badges:
        x += _draw_badge(x, text, color) + 4
