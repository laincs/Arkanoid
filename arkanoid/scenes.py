import pyxel

from .config import HEIGHT, PLAY_TOP, WIDTH
from .gameplay import GameSession
from .hud import draw_hud
from .levels import LEVELS
from .ui import (
    Starfield,
    draw_backdrop,
    draw_centered,
    draw_panel,
    draw_playfield,
)


class StartScene:
    def __init__(self, on_start, best_score=0):
        self.on_start = on_start
        self.best_score = best_score
        self.starfield = Starfield()

    def update(self):
        self.starfield.update()
        if (
            pyxel.btnp(pyxel.KEY_SPACE)
            or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.KEY_KP_ENTER)
        ):
            self.on_start()

    def draw(self):
        draw_backdrop(self.starfield)
        draw_panel(20, 30, 216, 173, 12)
        draw_centered("PELOTA LADRILLO", 42, 7)
        draw_centered("ROMPE", 54, 10)

        brick_colors = (8, 10, 11, 12, 14, 15)
        for index, color in enumerate(brick_colors):
            x = 43 + index * 28
            pyxel.rect(x, 71, 22, 8, color)
            pyxel.line(x, 71, x + 21, 71, 7)

        draw_centered(f"{len(LEVELS)} FASES - BONUS Y ENEMIGOS", 86, 7)
        draw_centered(f"RECORD: {self.best_score:06d}", 99, 10)
        draw_panel(58, 111, 140, 20, 10)
        draw_centered("ESPACIO - JUGAR", 118, 10)
        draw_centered("MOVER: FLECHAS / A-D", 141, 7)
        draw_centered("LANZAR: ESPACIO / W", 153, 7)
        draw_centered("ATRAPA BONUS PARA MEJORAS", 165, 12)
        draw_centered("PODER LASER: MANTEN X", 177, 10)
        draw_centered("P / ESC: PAUSA", 213, 5)


class GameScene:
    def __init__(self, on_finish):
        self.session = GameSession()
        self.on_finish = on_finish
        self.paused = False
        self.starfield = Starfield()

    def update(self):
        self.starfield.update()
        if pyxel.btnp(pyxel.KEY_P) or pyxel.btnp(pyxel.KEY_ESCAPE):
            self.paused = not self.paused
            return
        if self.paused:
            return

        self.session.update(
            left=pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.KEY_A),
            right=pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_D),
            launch=pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_W),
            fire=pyxel.btn(pyxel.KEY_X),
        )
        if self.session.status != "playing":
            self.on_finish(self.session.status, self.session.score)

    def draw(self):
        pyxel.cls(0)
        draw_playfield(self.starfield)
        self._draw_frame()
        draw_hud(
            self.session.lives,
            self.session.score,
            self.session.level_number,
            self.session.power_timers,
            self.session.shield_charges,
        )

        for block in self.session.blocks:
            block.draw()
        for obstacle in self.session.obstacles:
            obstacle.draw()
        for enemy in self.session.enemies:
            enemy.draw()
        for powerup in self.session.powerups:
            powerup.draw()

        self.session.player.draw(bool(self.session.power_timers["laser"]))
        for laser in self.session.lasers:
            laser.draw()
        for ball in self.session.balls:
            ball.draw()
        for particle in self.session.particles:
            particle.draw()
        for popup in self.session.score_popups:
            popup.draw()

        if self.session.shield_charges:
            pyxel.line(4, HEIGHT - 4, WIDTH - 4, HEIGHT - 4, 12)
        if self.paused:
            self._draw_pause_overlay()

    @staticmethod
    def _draw_frame():
        pyxel.line(0, PLAY_TOP - 3, WIDTH, PLAY_TOP - 3, 5)
        pyxel.line(0, PLAY_TOP - 1, WIDTH, PLAY_TOP - 1, 12)
        pyxel.line(2, PLAY_TOP - 1, 2, HEIGHT - 1, 5)
        pyxel.line(WIDTH - 3, PLAY_TOP - 1, WIDTH - 3, HEIGHT - 1, 5)
        pyxel.line(0, HEIGHT - 2, WIDTH, HEIGHT - 2, 5)

    @staticmethod
    def _draw_pause_overlay():
        draw_panel(40, 94, 176, 54, 10)
        draw_centered("PAUSA", 106, 10)
        draw_centered("P / ESC PARA SEGUIR", 121, 7)
        draw_centered("X DISPARA CON EL POWER-UP", 134, 5)


class EndScene:
    def __init__(self, result, score, best_score, new_record, on_restart, on_menu):
        self.result = result
        self.score = score
        self.best_score = best_score
        self.new_record = new_record
        self.on_restart = on_restart
        self.on_menu = on_menu
        self.starfield = Starfield()

    def update(self):
        self.starfield.update()
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.on_menu()
        elif (
            pyxel.btnp(pyxel.KEY_SPACE)
            or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.KEY_KP_ENTER)
        ):
            self.on_restart()

    def draw(self):
        draw_backdrop(self.starfield)
        accent = 10 if self.result == "victory" else 8
        draw_panel(30, 55, 196, 126, accent)
        title = "VICTORIA" if self.result == "victory" else "FIN DEL JUEGO"
        draw_centered(title, 68, accent)
        draw_centered("PUNTUACION FINAL", 90, 5)
        draw_centered(f"{self.score:06d}", 103, 7)
        record_label = "NUEVO RECORD" if self.new_record else f"RECORD: {self.best_score:06d}"
        draw_centered(record_label, 122, 10)
        draw_panel(50, 141, 156, 20, 12)
        draw_centered("ESPACIO - REINTENTAR", 148, 12)
        draw_centered("ESC - MENU PRINCIPAL", 191, 7)
