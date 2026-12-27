import pyxel

from .audio import initialize_sounds, play_sound
from .config import FPS, HEIGHT, WIDTH
from .records import load_best_score, save_best_score
from .scenes import EndScene, GameScene, StartScene


class App:
    def __init__(self):
        self.best_score = load_best_score()
        pyxel.init(WIDTH, HEIGHT, fps=FPS)
        initialize_sounds()
        self.scene = StartScene(self.start_game, self.best_score)
        pyxel.run(self.update, self.draw)

    def start_game(self):
        self.scene = GameScene(self.finish_game)

    def finish_game(self, result, score):
        new_record = score > self.best_score
        if new_record:
            save_best_score(score)
            self.best_score = score
        play_sound("victory" if result == "victory" else "game_over")
        self.scene = EndScene(
            result,
            score,
            self.best_score,
            new_record,
            self.start_game,
            self.show_menu,
        )

    def show_menu(self):
        self.scene = StartScene(self.start_game, self.best_score)

    def update(self):
        self.scene.update()

    def draw(self):
        pyxel.cls(0)
        self.scene.draw()


def main():
    App()
