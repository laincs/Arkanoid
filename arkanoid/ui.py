import pyxel

from .config import HEIGHT, PLAY_TOP, WIDTH


class Starfield:
    def __init__(self):
        speeds = (0.12, 0.25, 0.45)
        colors = (1, 5, 6)
        self.frame = 0
        self.stars = [
            [
                (index * 67 + 31) % WIDTH,
                (index * 43 + 17) % HEIGHT,
                speeds[index % len(speeds)],
                colors[index % len(colors)],
                2 if index % 9 == 0 else 1,
                index,
            ]
            for index in range(48)
        ]

    def update(self):
        self.frame += 1
        for star in self.stars:
            star[1] += star[2]
            if star[1] >= HEIGHT:
                star[1] = -1
                star[0] = (star[5] * 47 + self.frame * 13) % WIDTH

    def draw(self, top=0, bottom=HEIGHT):
        for x, y, _speed, color, size, _index in self.stars:
            if top <= y < bottom:
                pyxel.pset(round(x), round(y), color)
                if size > 1 and y + 1 < bottom:
                    pyxel.pset(round(x), round(y + 1), color)


def draw_backdrop(starfield):
    pyxel.cls(0)
    starfield.draw()


def draw_playfield(starfield):
    pyxel.rect(3, PLAY_TOP, WIDTH - 6, HEIGHT - PLAY_TOP, 1)
    starfield.draw(PLAY_TOP, HEIGHT)


def draw_panel(x, y, width, height, accent=10):
    pyxel.rect(x, y, width, height, 1)
    pyxel.line(x, y, x + width - 1, y, accent)
    pyxel.line(x, y + height - 1, x + width - 1, y + height - 1, 5)
    pyxel.line(x, y, x, y + height - 1, 5)
    pyxel.line(x + width - 1, y, x + width - 1, y + height - 1, 5)


def draw_centered(text, y, color=7):
    pyxel.text((WIDTH - len(text) * 4) // 2, y, text, color)
