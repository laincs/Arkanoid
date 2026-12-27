import pyxel

from .config import HEIGHT, WIDTH
from .gameplay import GameSession
from .hud import draw_hud


def _centered_text(text, y, color=7):
    pyxel.text((WIDTH - len(text) * 4) // 2, y, text, color)


class StartScene:
    def __init__(self, on_start):
        self.on_start = on_start

    def update(self):
        if (
            pyxel.btnp(pyxel.KEY_SPACE)
            or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.KEY_KP_ENTER)
        ):
            self.on_start()

    def draw(self):
        _centered_text("PELOTA LADRILLO ROMPE", HEIGHT // 2 - 30, 7)
        _centered_text("Rompe todos los ladrillos", HEIGHT // 2 - 16, 9)
        _centered_text("ESPACIO para empezar", HEIGHT // 2 + 28, 10)
        _centered_text("Flechas o A/D para mover", HEIGHT // 2 + 42, 7)
        _centered_text("P o ESC para pausar", HEIGHT // 2 + 56, 7)


class GameScene:
    def __init__(self, on_finish):
        self.session = GameSession()
        self.on_finish = on_finish
        self.paused = False

    def update(self):
        if pyxel.btnp(pyxel.KEY_P) or pyxel.btnp(pyxel.KEY_ESCAPE):
            self.paused = not self.paused
            return
        if self.paused:
            return

        self.session.update(
            left=pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.KEY_A),
            right=pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_D),
            launch=pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_W),
        )
        if self.session.status != "playing":
            self.on_finish(self.session.status, self.session.score)

    def draw(self):
        pyxel.cls(0)
        offset = self.session.background_offset
        for x in range(-1, WIDTH // 20 + 1):
            for y in range(-1, HEIGHT // 20 + 1):
                pyxel.circ(
                    round(x * 20 + offset),
                    round(y * 20 + offset),
                    10,
                    1,
                )

        pyxel.rect(0, 0, WIDTH, 11, 0)
        pyxel.rect(0, 0, 3, HEIGHT, 0)
        pyxel.rect(WIDTH - 3, 0, 3, HEIGHT, 0)
        draw_hud(self.session.lives, self.session.score, self.session.level_number)

        for block in self.session.blocks:
            block.draw()
        for obstacle in self.session.obstacles:
            obstacle.draw()
        for enemy in self.session.enemies:
            enemy.draw()
        for powerup in self.session.powerups:
            powerup.draw()
        self.session.player.draw()
        for ball in self.session.balls:
            ball.draw()
        for particle in self.session.particles:
            particle.draw()
        for popup in self.session.score_popups:
            popup.draw()

        if self.session.power_timers["wide"]:
            pyxel.text(8, 13, "PAL +", 11)
        if self.session.power_timers["slow"]:
            pyxel.text(32, 13, "LENTO", 14)

        self._draw_frame()
        if self.paused:
            pyxel.rect(52, 104, 152, 32, 0)
            _centered_text("PAUSA", 110, 10)
            _centered_text("P o ESC para continuar", 122, 7)

    @staticmethod
    def _draw_frame():
        pyxel.line(0, 8, WIDTH, 8, 7)
        pyxel.line(0, 10, WIDTH, 10, 7)
        pyxel.line(0, 8, 0, HEIGHT, 7)
        pyxel.line(2, 8, 2, HEIGHT, 7)
        pyxel.line(WIDTH - 1, 8, WIDTH - 1, HEIGHT, 7)
        pyxel.line(WIDTH - 3, 8, WIDTH - 3, HEIGHT, 7)


class EndScene:
    def __init__(self, result, score, on_restart, on_menu):
        self.result = result
        self.score = score
        self.on_restart = on_restart
        self.on_menu = on_menu

    def update(self):
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.on_menu()
        elif (
            pyxel.btnp(pyxel.KEY_SPACE)
            or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.KEY_KP_ENTER)
        ):
            self.on_restart()

    def draw(self):
        title = "GANASTE" if self.result == "victory" else "FIN DEL JUEGO"
        _centered_text(title, HEIGHT // 2 - 24, 10 if self.result == "victory" else 8)
        _centered_text(f"Puntuacion: {self.score}", HEIGHT // 2, 7)
        _centered_text("ESPACIO para volver a jugar", HEIGHT // 2 + 24, 9)
        _centered_text("ESC para volver al menu", HEIGHT // 2 + 38, 7)
