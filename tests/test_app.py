import unittest
from unittest.mock import patch

from arkanoid.app import App


class AppTests(unittest.TestCase):
    def test_startup_initializes_audio_and_starts_the_event_loop(self):
        with (
            patch("arkanoid.app.pyxel.init") as init,
            patch("arkanoid.app.pyxel.run") as run,
            patch("arkanoid.app.initialize_sounds") as initialize_sounds,
            patch("arkanoid.app.load_best_score", return_value=40),
        ):
            app = App()

        init.assert_called_once()
        initialize_sounds.assert_called_once()
        run.assert_called_once()
        self.assertEqual(app.best_score, 40)

    def test_new_record_is_saved_and_returned_to_the_menu(self):
        with (
            patch("arkanoid.app.pyxel.init"),
            patch("arkanoid.app.pyxel.run"),
            patch("arkanoid.app.initialize_sounds"),
            patch("arkanoid.app.load_best_score", return_value=40),
            patch("arkanoid.app.save_best_score") as save_best_score,
            patch("arkanoid.app.play_sound") as play_sound,
        ):
            app = App()
            app.finish_game("victory", 55)
            end_scene = app.scene
            app.show_menu()

        save_best_score.assert_called_once_with(55)
        play_sound.assert_called_once_with("victory")
        self.assertTrue(end_scene.new_record)
        self.assertEqual(end_scene.best_score, 55)
        self.assertEqual(app.scene.best_score, 55)


if __name__ == "__main__":
    unittest.main()
