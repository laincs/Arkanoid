import unittest
from unittest.mock import patch

from arkanoid import audio


class AudioTests(unittest.TestCase):
    def test_contact_melody_is_four_random_notes_from_the_pentatonic_scale(self):
        chosen_notes = ("c3", "e3", "g4", "a4")
        with patch("arkanoid.audio.random.choice", side_effect=chosen_notes) as choice:
            notes = audio._random_contact_notes()

        self.assertEqual(notes, "c3e3g4a4")
        self.assertEqual(choice.call_count, 4)
        self.assertTrue(all(note in audio.CONTACT_SCALE for note in chosen_notes))

    def test_brick_contact_programs_and_plays_a_fresh_pyxel_pattern(self):
        sound_id = audio._SOUND_IDS["brick"]
        with (
            patch.object(audio, "_audio_ready", True),
            patch("arkanoid.audio.random.choice", return_value="e3"),
            patch("arkanoid.audio.pyxel.play") as play,
        ):
            audio.play_sound("brick")

        play.assert_called_once_with(0, sound_id)

    def test_sound_patterns_are_accepted_by_pyxel(self):
        with patch.object(audio, "_audio_ready", False):
            audio.initialize_sounds()
            self.assertTrue(audio._audio_ready)

    def test_play_sound_maps_names_to_pyxel_sound_ids(self):
        with (
            patch.object(audio, "_audio_ready", True),
            patch("arkanoid.audio.pyxel.play") as play,
        ):
            audio.play_sound("powerup")

        play.assert_called_once_with(0, audio._SOUND_IDS["powerup"])


if __name__ == "__main__":
    unittest.main()
