import unittest
from unittest.mock import patch

from arkanoid.app import App


class AppTests(unittest.TestCase):
    @patch("arkanoid.app.pyxel.run")
    @patch("arkanoid.app.pyxel.init")
    def test_startup_initializes_pyxel_and_starts_the_event_loop(self, init, run):
        App()

        init.assert_called_once()
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
