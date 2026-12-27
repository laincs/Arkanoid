import math
import random

import pyxel

from .config import (
    BALL_RADIUS,
    BALL_SPEED,
    BALL_TRAIL_LENGTH,
    BRICK_GAP,
    BRICK_HEIGHT,
    BRICK_TOP,
    BRICK_WIDTH,
    COLOR_CODES,
    FPS,
    HEIGHT,
    PADDLE_BOTTOM_GAP,
    PADDLE_HEIGHT,
    PADDLE_SPEED,
    PADDLE_WIDTH,
    POWERUP_DROP_CHANCE,
    POWERUP_DURATION,
    SLOW_SPEED_FACTOR,
    WIDTH,
    WIDE_PADDLE_WIDTH,
)
from .levels import LEVELS


class Player:
    def __init__(self):
        self.x = (WIDTH - PADDLE_WIDTH) / 2
        self.y = HEIGHT - PADDLE_BOTTOM_GAP - PADDLE_HEIGHT
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT

    def move(self, direction):
        self.x += direction * PADDLE_SPEED
        self.x = max(3, min(self.x, WIDTH - 3 - self.width))

    def draw(self):
        pyxel.rect(
            round(self.x + 2),
            round(self.y + 2),
            self.width,
            self.height,
            0,
        )
        pyxel.rect(
            round(self.x),
            round(self.y),
            self.width,
            self.height,
            7,
        )


class Block:
    def __init__(self, x, y, code, width=BRICK_WIDTH):
        self.x = x
        self.y = y
        self.width = width
        self.height = BRICK_HEIGHT
        self.code = code
        self.color = COLOR_CODES[code]
        self.hits_remaining = 5 if code == "n" else 3 if code == "u" else 1

    @property
    def indestructible(self):
        return self.code == "j"

    def hit(self):
        if self.indestructible:
            return False
        self.hits_remaining -= 1
        return self.hits_remaining <= 0

    def draw(self):
        pyxel.rect(self.x + 2, self.y + 2, self.width, self.height, 0)
        pyxel.rect(self.x, self.y, self.width, self.height, self.color)
        if self.code in ("q", "t", "u"):
            marker = {"q": "!", "t": "$", "u": "?"}[self.code]
            pyxel.text(self.x + 5, self.y + 1, marker, 7)


class Ball:
    def __init__(self, player, speed_multiplier=1):
        self.radius = BALL_RADIUS
        self.attached = True
        self.x = player.x + player.width / 2
        self.y = player.y - self.radius
        self.velocity_x = random.choice((-0.9, 0.9))
        speed = BALL_SPEED * speed_multiplier
        self.velocity_y = -math.sqrt(speed**2 - self.velocity_x**2)
        self.trail = []

    def launch(self):
        self.attached = False

    def remember_position(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > BALL_TRAIL_LENGTH:
            self.trail.pop(0)

    def draw(self):
        trail_colors = (1, 5, 9, 10, 7)
        for index, (x, y) in enumerate(self.trail):
            pyxel.circ(round(x), round(y), 1, trail_colors[index])
        pyxel.circ(round(self.x + 2), round(self.y + 2), self.radius, 0)
        pyxel.circ(round(self.x), round(self.y), self.radius, 7)


class Particle:
    def __init__(self, x, y, color):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(0.5, 1.8)
        self.x = x
        self.y = y
        self.velocity_x = math.cos(angle) * speed
        self.velocity_y = math.sin(angle) * speed - 0.6
        self.color = color
        self.life = random.randint(10, 18)

    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_y += 0.08
        self.life -= 1
        return self.life > 0

    def draw(self):
        color = self.color if self.life > 5 else 5
        pyxel.rect(round(self.x), round(self.y), 1, 1, color)


class PowerUp:
    KINDS = ("wide", "multi", "slow")
    COLORS = {"wide": 11, "multi": 12, "slow": 14}
    MARKERS = {"wide": "+", "multi": "x", "slow": "-"}

    def __init__(self, kind, x, y):
        self.kind = kind
        self.x = x
        self.y = y
        self.size = 8
        self.speed = 1.2

    def update(self):
        self.y += self.speed

    def draw(self):
        pyxel.rect(round(self.x), round(self.y), self.size, self.size, self.COLORS[self.kind])
        pyxel.text(round(self.x + 2), round(self.y + 1), self.MARKERS[self.kind], 0)


class Obstacle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 48
        self.height = 4
        self.speed = 1.1
        self.direction = 1

    def update(self):
        self.x += self.speed * self.direction
        if self.x <= 5 or self.x + self.width >= WIDTH - 5:
            self.direction *= -1
            self.x = max(5, min(self.x, WIDTH - 5 - self.width))

    def draw(self):
        pyxel.rect(round(self.x), round(self.y), self.width, self.height, 5)
        pyxel.rect(round(self.x + 2), round(self.y), self.width - 4, 1, 13)


class Enemy:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = 166
        self.width = 14
        self.height = 8
        self.speed = 1.25
        self.direction = 1
        self.hits_remaining = 2
        self.respawns = 1
        self.cooldown = 0
        self.active = True

    def update(self):
        if not self.active:
            if self.cooldown > 0:
                self.cooldown -= 1
            elif self.respawns > 0:
                self.respawns -= 1
                self.hits_remaining = 2
                self.active = True
            return

        self.x += self.speed * self.direction
        if self.x <= 5 or self.x + self.width >= WIDTH - 5:
            self.direction *= -1
            self.x = max(5, min(self.x, WIDTH - 5 - self.width))

    def hit(self):
        self.hits_remaining -= 1
        if self.hits_remaining > 0:
            return False
        self.active = False
        self.cooldown = FPS * 3
        return True

    def draw(self):
        if not self.active:
            return
        x = round(self.x)
        y = round(self.y)
        pyxel.rect(x + 2, y + 2, self.width - 4, self.height - 2, 8)
        pyxel.rect(x, y + 3, 3, 3, 10)
        pyxel.rect(x + self.width - 3, y + 3, 3, 3, 10)
        pyxel.pset(x + 5, y + 4, 7)
        pyxel.pset(x + 9, y + 4, 7)


class ScorePopup:
    def __init__(self, x, y, text, color=7):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 36

    def update(self):
        self.y -= 0.35
        self.life -= 1
        return self.life > 0

    def draw(self):
        pyxel.text(round(self.x), round(self.y), self.text, self.color)


class GameSession:
    def __init__(self):
        self.score = 0
        self.lives = 3
        self.level_index = 0
        self.status = "playing"
        self.background_offset = 0
        self.particles = []
        self.score_popups = []
        self.powerups = []
        self.power_timers = {"wide": 0, "slow": 0}
        self.speed_multiplier = 1
        self.player = Player()
        self.blocks = []
        self.balls = []
        self.obstacles = []
        self.enemies = []
        self._load_level()

    @property
    def level_number(self):
        return self.level_index + 1

    def _load_level(self):
        layout = LEVELS[self.level_index]
        columns = max(len(row) for row in layout)
        step = min(BRICK_WIDTH + BRICK_GAP, (WIDTH - 8) // columns)
        block_width = min(BRICK_WIDTH, step - BRICK_GAP)
        left = (WIDTH - columns * step + BRICK_GAP) // 2
        self.blocks = [
            Block(
                left + column * step,
                BRICK_TOP + row_index * (BRICK_HEIGHT + 2),
                code,
                block_width,
            )
            for row_index, row in enumerate(layout)
            for column, code in enumerate(row)
            if code != " "
        ]
        self.balls = [Ball(self.player, self.speed_multiplier)]
        self.obstacles = (
            [Obstacle(WIDTH / 2 - 24, 126 + (self.level_index % 3) * 5)]
            if self.level_index >= 2
            else []
        )
        self.enemies = [Enemy()] if self.level_index >= 4 else []

    @staticmethod
    def _overlaps(ball, block):
        return (
            ball.x + ball.radius > block.x
            and ball.x - ball.radius < block.x + block.width
            and ball.y + ball.radius > block.y
            and ball.y - ball.radius < block.y + block.height
        )

    def _hit_block(self, ball, axis, previous_position):
        for block in self.blocks:
            if not self._overlaps(ball, block):
                continue

            if axis == "x":
                ball.velocity_x = -ball.velocity_x
                ball.x = previous_position
            else:
                ball.velocity_y = -ball.velocity_y
                ball.y = previous_position

            destroyed = block.hit()
            self._spawn_particles(
                ball.x,
                ball.y,
                block.color,
                8 if destroyed else 3,
            )
            if destroyed:
                self._destroy_block(block)
            return True
        return False

    def _destroy_block(self, block, *, explode=True):
        if block not in self.blocks:
            return
        self.blocks.remove(block)
        points = 250 if block.code == "t" else 100
        self._award_points(block.x + block.width // 2, block.y, points)

        if block.code == "u":
            self._spawn_powerup(block.x, block.y)
        elif random.random() < POWERUP_DROP_CHANCE:
            self._spawn_powerup(block.x, block.y)

        if block.code == "q" and explode:
            center_x = block.x + block.width / 2
            center_y = block.y + block.height / 2
            for neighbor in self.blocks[:]:
                if neighbor.indestructible:
                    continue
                neighbor_x = neighbor.x + neighbor.width / 2
                neighbor_y = neighbor.y + neighbor.height / 2
                if math.hypot(neighbor_x - center_x, neighbor_y - center_y) > 27:
                    continue
                if neighbor.hit():
                    self._destroy_block(neighbor, explode=False)
                self._spawn_particles(
                    neighbor_x,
                    neighbor_y,
                    neighbor.color,
                    4,
                )

    def _award_points(self, x, y, points):
        self.score += points
        self.score_popups.append(ScorePopup(x, y, f"+{points}", 10))

    def _spawn_particles(self, x, y, color, count):
        self.particles.extend(Particle(x, y, color) for _ in range(count))

    def _spawn_powerup(self, x, y):
        kind = random.choice(PowerUp.KINDS)
        self.powerups.append(PowerUp(kind, x, y))

    def _collect_powerup(self, powerup):
        if powerup.kind == "wide":
            self.player.width = WIDE_PADDLE_WIDTH
            self.power_timers["wide"] = POWERUP_DURATION
            self.player.x = min(self.player.x, WIDTH - 3 - self.player.width)
            label = "PAL +"
        elif powerup.kind == "multi":
            source_balls = self.balls[:]
            for source in source_balls:
                if len(self.balls) >= 5:
                    break
                for angle_offset in (-0.55, 0.55):
                    if len(self.balls) >= 5:
                        break
                    ball = Ball(self.player, self.speed_multiplier)
                    ball.attached = source.attached
                    ball.x = source.x
                    ball.y = source.y
                    speed = math.hypot(source.velocity_x, source.velocity_y)
                    angle = math.atan2(source.velocity_y, source.velocity_x) + angle_offset
                    ball.velocity_x = math.cos(angle) * speed
                    ball.velocity_y = math.sin(angle) * speed
                    self.balls.append(ball)
            label = "MULTIBOLA"
        else:
            if not self.power_timers["slow"]:
                self.speed_multiplier = SLOW_SPEED_FACTOR
                for ball in self.balls:
                    ball.velocity_x *= SLOW_SPEED_FACTOR
                    ball.velocity_y *= SLOW_SPEED_FACTOR
            self.power_timers["slow"] = POWERUP_DURATION
            label = "LENTO"

        self._spawn_particles(powerup.x, powerup.y, PowerUp.COLORS[powerup.kind], 10)
        self.score_popups.append(ScorePopup(powerup.x, powerup.y, label, PowerUp.COLORS[powerup.kind]))

    def _update_powerups(self):
        for powerup in self.powerups[:]:
            powerup.update()
            caught = (
                powerup.x + powerup.size >= self.player.x
                and powerup.x <= self.player.x + self.player.width
                and powerup.y + powerup.size >= self.player.y
                and powerup.y <= self.player.y + self.player.height
            )
            if caught:
                self.powerups.remove(powerup)
                self._collect_powerup(powerup)
            elif powerup.y > HEIGHT:
                self.powerups.remove(powerup)

    def _update_effect_timers(self):
        for name in self.power_timers:
            if not self.power_timers[name]:
                continue
            self.power_timers[name] -= 1
            if self.power_timers[name] == 0 and name == "wide":
                self.player.width = PADDLE_WIDTH
            elif self.power_timers[name] == 0 and name == "slow":
                self.speed_multiplier = 1
                for ball in self.balls:
                    ball.velocity_x /= SLOW_SPEED_FACTOR
                    ball.velocity_y /= SLOW_SPEED_FACTOR

    @staticmethod
    def _overlaps_rect(ball, x, y, width, height):
        return (
            ball.x + ball.radius > x
            and ball.x - ball.radius < x + width
            and ball.y + ball.radius > y
            and ball.y - ball.radius < y + height
        )

    def _hit_obstacles(self, ball, axis, previous_position):
        for obstacle in self.obstacles:
            if not self._overlaps_rect(
                ball,
                obstacle.x,
                obstacle.y,
                obstacle.width,
                obstacle.height,
            ):
                continue
            if axis == "x":
                ball.velocity_x = -ball.velocity_x
                ball.x = previous_position
            else:
                ball.velocity_y = -ball.velocity_y
                ball.y = previous_position
            self._spawn_particles(ball.x, ball.y, 13, 4)
            return True
        return False

    def _hit_enemies(self, ball, axis, previous_position):
        for enemy in self.enemies:
            if not enemy.active or not self._overlaps_rect(
                ball,
                enemy.x,
                enemy.y,
                enemy.width,
                enemy.height,
            ):
                continue
            if axis == "x":
                ball.velocity_x = -ball.velocity_x
                ball.x = previous_position
            else:
                ball.velocity_y = -ball.velocity_y
                ball.y = previous_position
            destroyed = enemy.hit()
            self._spawn_particles(ball.x, ball.y, 8, 6)
            if destroyed:
                self._award_points(enemy.x, enemy.y, 250)
            return True
        return False

    def _move_ball(self, ball):
        if ball.attached:
            ball.x = self.player.x + self.player.width / 2
            ball.y = self.player.y - ball.radius
            return False

        previous_x = ball.x
        ball.x += ball.velocity_x
        if ball.x - ball.radius <= 3:
            ball.x = 3 + ball.radius
            ball.velocity_x = abs(ball.velocity_x)
        elif ball.x + ball.radius >= WIDTH - 3:
            ball.x = WIDTH - 3 - ball.radius
            ball.velocity_x = -abs(ball.velocity_x)
        else:
            horizontal_collision = self._hit_obstacles(ball, "x", previous_x)
            if not horizontal_collision:
                horizontal_collision = self._hit_enemies(
                    ball,
                    "x",
                    previous_x,
                )
            if not horizontal_collision:
                horizontal_collision = self._hit_block(ball, "x", previous_x)
        if ball.x - ball.radius <= 3 or ball.x + ball.radius >= WIDTH - 3:
            horizontal_collision = False

        previous_y = ball.y
        ball.y += ball.velocity_y
        if ball.y - ball.radius <= 12:
            ball.y = 12 + ball.radius
            ball.velocity_y = abs(ball.velocity_y)
        elif (
            ball.velocity_y > 0
            and ball.y + ball.radius >= self.player.y
            and previous_y + ball.radius <= self.player.y
            and self.player.x <= ball.x <= self.player.x + self.player.width
        ):
            offset = (
                (ball.x - (self.player.x + self.player.width / 2))
                / (self.player.width / 2)
            )
            speed = BALL_SPEED * self.speed_multiplier
            max_horizontal_speed = speed * 0.85
            ball.velocity_x = max(
                -max_horizontal_speed,
                min(max_horizontal_speed, offset * max_horizontal_speed),
            )
            ball.velocity_y = -math.sqrt(
                speed**2 - ball.velocity_x**2
            )
            ball.y = self.player.y - ball.radius
            self._spawn_particles(ball.x, ball.y, 10, 5)
        elif not horizontal_collision:
            if not self._hit_obstacles(ball, "y", previous_y):
                if not self._hit_enemies(ball, "y", previous_y):
                    self._hit_block(ball, "y", previous_y)

        ball.remember_position()
        return ball.y - ball.radius > HEIGHT

    def _advance_level(self):
        if self.level_index + 1 >= len(LEVELS):
            self.status = "victory"
            self.balls.clear()
            return

        self.level_index += 1
        self._load_level()

    def update(self, *, left=False, right=False, launch=False):
        if self.status != "playing":
            return

        self._update_effect_timers()
        self.particles = [particle for particle in self.particles if particle.update()]
        self.score_popups = [
            popup for popup in self.score_popups if popup.update()
        ]
        self.background_offset = (self.background_offset + 0.5) % 20
        self.player.move(int(right) - int(left))
        self._update_powerups()
        for obstacle in self.obstacles:
            obstacle.update()
        for enemy in self.enemies:
            enemy.update()

        if launch:
            for ball in self.balls:
                ball.launch()

        for ball in self.balls[:]:
            if self._move_ball(ball):
                self.balls.remove(ball)

        if not self.balls:
            self.lives -= 1
            if self.lives <= 0:
                self.lives = 0
                self.status = "game_over"
            else:
                self.balls.append(Ball(self.player, self.speed_multiplier))
            return

        if not any(not block.indestructible for block in self.blocks):
            self._advance_level()
