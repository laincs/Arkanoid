import unittest

from arkanoid.config import HEIGHT
from arkanoid.ui import Starfield


class StarfieldTests(unittest.TestCase):
    def test_stars_scroll_at_different_speeds(self):
        starfield = Starfield()
        original_positions = [star[1] for star in starfield.stars]

        starfield.update()

        self.assertTrue(
            any(star[1] != old_y for star, old_y in zip(starfield.stars, original_positions))
        )
        self.assertEqual(len({star[2] for star in starfield.stars}), 3)

    def test_stars_wrap_to_the_top_after_leaving_the_screen(self):
        starfield = Starfield()
        star = starfield.stars[0]
        star[1] = HEIGHT - 0.01
        old_x = star[0]

        starfield.update()

        self.assertEqual(star[1], -1)
        self.assertNotEqual(star[0], old_x)


if __name__ == "__main__":
    unittest.main()
