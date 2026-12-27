import math
import unittest
from unittest.mock import patch

from arkanoid.config import (
    BALL_SPEED,
    BALL_TRAIL_LENGTH,
    COLOR_CODES,
    HEIGHT,
    POWERUP_DURATION,
    WIDTH,
)
from arkanoid.gameplay import (
    Ball,
    Block,
    Enemy,
    GameSession,
    Obstacle,
    PowerUp,
)
from arkanoid.levels import LEVELS


class GameSessionTests(unittest.TestCase):
    def test_sixteen_varied_levels_include_special_bricks_before_the_final_phase(self):
        self.assertEqual(len(LEVELS), 16)
        self.assertTrue(any(
            any(code in row for row in level for code in "qtu")
            for level in LEVELS[5:-1]
        ))

    def test_every_level_uses_supported_colors_and_fits_the_playfield(self):
        used_codes = {
            code
            for level in LEVELS
            for row in level
            for code in row
            if code != " "
        }
        self.assertLessEqual(used_codes, COLOR_CODES.keys())
        self.assertTrue(all(0 <= color <= 15 for color in COLOR_CODES.values()))

        for layout in LEVELS:
            session = GameSession()
            session.level_index = LEVELS.index(layout)
            session._load_level()
            self.assertTrue(all(block.x >= 3 for block in session.blocks))
            self.assertTrue(all(block.x + block.width <= WIDTH - 3 for block in session.blocks))

    def test_paddle_stays_within_the_playfield(self):
        session = GameSession()
        session.player.move(-1000)
        self.assertEqual(session.player.x, 3)
        session.player.move(1000)
        self.assertEqual(session.player.x + session.player.width, WIDTH - 3)

    def test_ball_bounces_off_paddle(self):
        session = GameSession()
        ball = Ball(session.player)
        ball.attached = False
        ball.x = session.player.x + session.player.width / 2
        ball.y = session.player.y - ball.radius - 1
        ball.velocity_x = 0
        ball.velocity_y = 2
        session.balls = [ball]

        session.update()

        self.assertLess(ball.velocity_y, 0)
        self.assertEqual(ball.y, session.player.y - ball.radius)
        self.assertAlmostEqual(
            math.hypot(ball.velocity_x, ball.velocity_y),
            BALL_SPEED,
        )

    def test_ball_is_faster_and_keeps_a_bounded_trail(self):
        session = GameSession()
        ball = session.balls[0]
        self.assertGreater(BALL_SPEED, 2)
        self.assertAlmostEqual(
            math.hypot(ball.velocity_x, ball.velocity_y),
            BALL_SPEED,
        )

        ball.launch()
        for _ in range(BALL_TRAIL_LENGTH + 3):
            session.update()

        self.assertEqual(len(ball.trail), BALL_TRAIL_LENGTH)


    def test_regular_and_durable_blocks_take_the_expected_hits(self):
        durable = Block(10, 10, "n")
        for _ in range(4):
            self.assertFalse(durable.hit())
        self.assertTrue(durable.hit())

        indestructible = Block(10, 10, "j")
        self.assertFalse(indestructible.hit())
        self.assertTrue(indestructible.indestructible)
        self.assertEqual(indestructible.hits_remaining, 1)

    def test_explosive_brick_damages_nearby_bricks_but_not_indestructible_ones(self):
        session = GameSession()
        explosive = Block(100, 100, "q")
        nearby = Block(118, 100, "b")
        durable = Block(100, 112, "n")
        indestructible = Block(145, 100, "j")
        session.blocks = [explosive, nearby, durable, indestructible]

        session._destroy_block(explosive)

        self.assertNotIn(explosive, session.blocks)
        self.assertNotIn(nearby, session.blocks)
        self.assertEqual(durable.hits_remaining, 4)
        self.assertIn(indestructible, session.blocks)
        self.assertEqual(session.score, 200)

    def test_bonus_and_powerup_bricks_award_their_special_rewards(self):
        session = GameSession()
        bonus = Block(40, 40, "t")
        powerup_brick = Block(80, 40, "u")
        session.blocks = [bonus, powerup_brick]
        self.assertFalse(powerup_brick.hit())
        self.assertFalse(powerup_brick.hit())
        self.assertTrue(powerup_brick.hit())

        with patch("arkanoid.gameplay.random.random", return_value=1):
            session._destroy_block(bonus)
            session._destroy_block(powerup_brick)

        self.assertEqual(session.score, 350)
        self.assertEqual(len(session.powerups), 1)

    def test_wide_paddle_powerup_expires(self):
        session = GameSession()
        powerup = PowerUp("wide", session.player.x, session.player.y - 9)
        session.powerups = [powerup]

        session._update_powerups()

        self.assertEqual(session.player.width, 44)
        self.assertEqual(session.power_timers["wide"], POWERUP_DURATION)

        session.power_timers["wide"] = 1
        session._update_effect_timers()
        self.assertEqual(session.player.width, 30)

    def test_multiball_powerup_splits_the_attached_ball(self):
        session = GameSession()

        session._collect_powerup(PowerUp("multi", 0, 0))

        self.assertEqual(len(session.balls), 3)
        self.assertTrue(all(ball.attached for ball in session.balls))
        session.update(launch=True)
        self.assertTrue(all(not ball.attached for ball in session.balls))

    def test_slow_powerup_scales_and_restores_ball_speed(self):
        session = GameSession()
        ball = session.balls[0]
        original_speed = math.hypot(ball.velocity_x, ball.velocity_y)

        session._collect_powerup(PowerUp("slow", 0, 0))
        slowed_speed = math.hypot(ball.velocity_x, ball.velocity_y)
        session.power_timers["slow"] = 1
        session._update_effect_timers()

        self.assertAlmostEqual(slowed_speed, original_speed * 0.7)
        self.assertAlmostEqual(math.hypot(ball.velocity_x, ball.velocity_y), original_speed)
        self.assertEqual(session.speed_multiplier, 1)

    def test_extra_life_powerup_increases_lives_without_exceeding_limit(self):
        session = GameSession()

        session._collect_powerup(PowerUp("life", 0, 0))
        self.assertEqual(session.lives, 4)

        session.lives = 5
        session._collect_powerup(PowerUp("life", 0, 0))
        self.assertEqual(session.lives, 5)
        self.assertEqual(session.score, 100)

    def test_laser_powerup_fires_and_breaks_a_brick(self):
        session = GameSession()
        session.blocks = [Block(116, 100, "b")]
        session._collect_powerup(PowerUp("laser", 0, 0))

        session.update(fire=True)
        for _ in range(25):
            session.update()

        self.assertEqual(session.score, 100)
        self.assertEqual(session.level_index, 1)
        self.assertEqual(session.power_timers["laser"], POWERUP_DURATION - 26)

    def test_shield_catches_a_falling_ball_once(self):
        session = GameSession()
        session.shield_charges = 1
        ball = Ball(session.player)
        ball.attached = False
        ball.x = 120
        ball.y = HEIGHT + 1
        ball.velocity_y = 2
        session.balls = [ball]

        session.update()

        self.assertEqual(session.lives, 3)
        self.assertEqual(session.shield_charges, 0)
        self.assertEqual(len(session.balls), 1)
        self.assertLess(ball.velocity_y, 0)

    def test_shield_powerup_stacks_up_to_two_charges(self):
        session = GameSession()

        session._collect_powerup(PowerUp("shield", 0, 0))
        session._collect_powerup(PowerUp("shield", 0, 0))
        session._collect_powerup(PowerUp("shield", 0, 0))

        self.assertEqual(session.shield_charges, 2)

    def test_obstacles_and_enemies_are_introduced_in_later_levels(self):
        session = GameSession()
        session.level_index = 2
        session._load_level()
        self.assertTrue(session.obstacles)
        self.assertFalse(session.enemies)

        session.level_index = 4
        session._load_level()
        self.assertTrue(session.enemies)

    def test_moving_obstacle_bounces_the_ball(self):
        session = GameSession()
        session.blocks = []
        obstacle = Obstacle(100, 100)
        session.obstacles = [obstacle]
        ball = Ball(session.player)
        ball.attached = False
        ball.x = 108
        ball.y = 97
        ball.velocity_x = 0
        ball.velocity_y = 2

        session._move_ball(ball)

        self.assertLess(ball.velocity_y, 0)
        self.assertEqual(ball.y, 97)

    def test_enemy_deflects_the_ball_and_awards_points_when_defeated(self):
        session = GameSession()
        enemy = Enemy()
        session.enemies = [enemy]
        ball = Ball(session.player)
        ball.attached = False
        ball.x = enemy.x + enemy.width / 2
        ball.y = enemy.y + enemy.height / 2

        session._hit_enemies(ball, "y", ball.y)
        session._hit_enemies(ball, "y", ball.y)

        self.assertFalse(enemy.active)
        self.assertEqual(session.score, 250)

    def test_breaking_last_destructible_block_advances_level_and_scores(self):
        session = GameSession()
        session.blocks = [Block(100, 100, "b")]
        ball = Ball(session.player)
        ball.attached = False
        ball.x = 108
        ball.y = 97
        ball.velocity_x = 0
        ball.velocity_y = 1
        session.balls = [ball]

        session.update()
        session.update()

        self.assertEqual(session.score, 100)
        self.assertEqual(session.level_index, 1)
        self.assertEqual(session.level_number, 2)
        self.assertEqual(session.status, "playing")
        self.assertGreaterEqual(len(session.particles), 8)
        self.assertTrue(session.score_popups)

    def test_indestructible_blocks_do_not_prevent_level_completion(self):
        session = GameSession()
        session.blocks = [Block(100, 100, "j")]

        session.update()

        self.assertEqual(session.level_index, 1)
        self.assertEqual(session.score, 0)

    def test_last_level_ends_in_victory_without_loading_a_missing_level(self):
        session = GameSession()
        session.level_index = len(LEVELS) - 1
        session.blocks = [Block(100, 100, "b")]
        ball = Ball(session.player)
        ball.attached = False
        ball.x = 108
        ball.y = 97
        ball.velocity_x = 0
        ball.velocity_y = 1
        session.balls = [ball]

        session.update()
        session.update()

        self.assertEqual(session.status, "victory")
        self.assertEqual(session.level_number, len(LEVELS))
        self.assertEqual(session.blocks, [])

    def test_losing_last_life_ends_the_game(self):
        session = GameSession()
        session.lives = 1
        ball = Ball(session.player)
        ball.attached = False
        ball.x = 120
        ball.y = HEIGHT + 1
        ball.velocity_y = 2
        session.balls = [ball]

        session.update()

        self.assertEqual(session.lives, 0)
        self.assertEqual(session.status, "game_over")


if __name__ == "__main__":
    unittest.main()
