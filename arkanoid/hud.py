import pyxel

from .config import WIDTH


def draw_hud(lives, score, level_number):
    pyxel.text(16, 2, f"Vidas: {lives}", 7)
    level_text = f"Nivel: {level_number}"
    pyxel.text((WIDTH - len(level_text) * 4) // 2, 2, level_text, 10)
    score_text = f"Puntos: {score}"
    pyxel.text(WIDTH - 8 - len(score_text) * 4, 2, score_text, 7)
