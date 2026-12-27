import random

import pyxel


CONTACT_SCALE = ("c3", "d3", "e3", "g3", "a3", "c4", "d4", "e4", "g4", "a4")
CONTACT_SOUND_SETTINGS = {
    "brick": ("p", "5", "f", 4),
    "paddle": ("t", "5", "f", 4),
}

SOUNDS = {
    "launch": ("c3g3", "p", "5", "f", 8),
    "paddle": ("c3e3g3c4", "t", "5", "f", 4),
    "brick": ("c3e3g3c4", "p", "5", "f", 4),
    "break": ("c4g4c4", "p", "6", "f", 8),
    "powerup": ("c3e3g3c4", "p", "7", "s", 9),
    "laser": ("c4c3", "n", "5", "f", 6),
    "enemy": ("g3e3", "n", "6", "s", 7),
    "life_lost": ("c4g3c3", "t", "6", "f", 8),
    "level": ("c3e3g3c4", "p", "7", "s", 10),
    "victory": ("c3e3g3c4g4", "p", "7", "s", 8),
    "game_over": ("g3e3c3", "t", "6", "f", 10),
}

_SOUND_IDS = {name: index for index, name in enumerate(SOUNDS)}
_audio_ready = False


def _random_contact_notes():
    return "".join(random.choice(CONTACT_SCALE) for _ in range(4))


def initialize_sounds():
    global _audio_ready
    for sound_id, pattern in enumerate(SOUNDS.values()):
        pyxel.sounds[sound_id].set(*pattern)
    _audio_ready = True


def play_sound(name):
    if not _audio_ready:
        return
    sound_id = _SOUND_IDS[name]
    if name in CONTACT_SOUND_SETTINGS:
        tone, volume, effect, speed = CONTACT_SOUND_SETTINGS[name]
        pyxel.sounds[sound_id].set(
            _random_contact_notes(),
            tone,
            volume,
            effect,
            speed,
        )
    pyxel.play(0, sound_id)
