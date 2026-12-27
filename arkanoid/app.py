import pyxel

from .config import FPS, HEIGHT, WIDTH
from .scenes import EndScene, GameScene, StartScene


class App:
    def __init__(self):
        pyxel.init(WIDTH, HEIGHT, fps=FPS)
        self.scene = StartScene(self.start_game)
        pyxel.run(self.update, self.draw)

    def start_game(self):
        self.scene = GameScene(self.finish_game)

    def finish_game(self, result, score):
        self.scene = EndScene(
            result,
            score,
            self.start_game,
            self.show_menu,
        )

    def show_menu(self):
        self.scene = StartScene(self.start_game)

    def update(self):
        self.scene.update()

    def draw(self):
        pyxel.cls(0)
        self.scene.draw()


def main():
    App()
