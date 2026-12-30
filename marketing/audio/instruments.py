"""악기실: 실제로 녹음한 오케스트라 음원(samples/)을 원하는 높이와 길이로 연주한다. 음원의 출처와 이용 조건은 samples/LICENSES.md"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

RATE = 44100
SAMPLES = Path(__file__).parent / "samples"
INDEX = json.loads((SAMPLES / "index.json").read_text("utf-8"))
# 악기마다 (자리 -1 왼쪽 ~ 1 오른쪽, 시작이 부드러워지는 초, 끝이 사라지는 초, 크기)
SEATS = {
    "piano_soft": (-.1, 0, .5, .95), "piano_full": (-.1, 0, .5, .9), "harp": (.45, 0, .8, .6), "glock": (.35, 0, 1, .3),
    "violins": (-.4, .22, .7, .5), "violas": (.2, .25, .7, .5), "cellos": (.35, .2, .7, .6), "bass": (.1, .15, .6, .6),
    "violins_pizz": (-.4, 0, .3, .55), "cellos_pizz": (.35, 0, .4, .6), "bass_pizz": (.1, 0, .5, .75),
    "violins_trem": (-.4, .5, .6, .4), "cellos_trem": (.35, .4, .6, .55), "cellos_spic": (.35, 0, .25, .6),
    "violin_solo": (-.15, .06, .4, .5), "flute": (.15, .05, .35, .45), "horn": (-.25, .15, .6, .45), "wineglass": (0, .6, 1.2, .3),
}


@lru_cache(maxsize=400)
def load(name):
    import soundfile
    sound, rate = soundfile.read(str(SAMPLES / name), always_2d=True)
    if rate != RATE:  # 효과음 가운데 다른 빠르기로 녹음한 것이 있다
        at = np.arange(int(len(sound) * RATE / rate)) * rate / RATE
        sound = np.stack([np.interp(at, np.arange(len(sound)), sound[:, c]) for c in range(sound.shape[1])], 1)
    return sound if sound.shape[1] == 2 else np.repeat(sound, 2, 1)


def seat(sound, pan):
    """왼쪽 오른쪽 자리에 앉힌다. pan은 -1에서 1"""
    angle = (pan + 1) * np.pi / 4
    return sound * np.array([np.cos(angle), np.sin(angle)]) * 1.25


def play(name, key, seconds, loud=.7):
    pan, soft, tail, gain = SEATS[name]
    root, file, cents = min(INDEX[name], key=lambda e: abs(e[0] - key))
    source, step = load(file), 2 ** ((key - root + cents / 100) / 12)
    size = min(int((seconds + tail) * RATE), int((len(source) - 2) / step))
    at = np.arange(size) * step
    low = at.astype(int)
    part = (at - low)[:, None]
    sound = source[low] * (1 - part) + source[low + 1] * part
    shape = np.ones(size)
    if soft:
        n = min(size, int(soft * RATE))
        shape[:n] = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    n = min(size, int(tail * RATE))
    shape[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return seat(sound * shape[:, None], pan) * gain * loud


def hit(name, number=0, loud=1.0, pan=0.0, speed=1.0, seconds=None):
    """음높이가 없는 악기나 효과음 하나. speed로 무게를 바꾼다(느리면 크고 무겁다)."""
    file = name if name.endswith(".ogg") else INDEX[name][number % len(INDEX[name])][1]
    source = load(file)
    if speed != 1:
        at = np.arange(int((len(source) - 1) / speed)) * speed
        source = np.stack([np.interp(at, np.arange(len(source)), source[:, c]) for c in (0, 1)], 1)
    if seconds and len(source) > seconds * RATE:
        source = source[: int(seconds * RATE)] * np.linspace(1, 0, int(seconds * RATE))[:, None] ** .5
    return seat(source, pan) * loud / 1.25 * 1.1


def put(track, start, sound):
    """start초 자리에 소리를 얹는다. 앞이 잘리는 소리는 뒤쪽만 남긴다."""
    i = int(start * RATE)
    if i < 0:
        sound, i = sound[-i:], 0
    sound = sound[: max(0, len(track) - i)]
    track[i:i + len(sound)] += sound
