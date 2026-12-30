"""연기팀 입모양 담당: 대사의 모음과 실제 목소리의 크기를 맞춰 입모양을 만들고, 힘주어 말하는 순간을 찾는다.
0 다뭄(ㅁㅂㅍ, 쉼) 1 조금 벌림(ㅓㅡ) 2 크게(ㅏㅐ) 6 동그랗게(ㅗㅜ) 7 옆으로(ㅣㅔ)"""
import numpy as np

RATE, FPS = 44100, 24
VOWELS = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
SHAPE = dict(zip(VOWELS, "222217176226666666177"))
CLOSED = {6, 7, 17}  # 첫소리 ㅁ ㅂ ㅍ


def syllables(text):
    for ch in text:
        code = ord(ch) - 0xAC00
        if 0 <= code < 11172:
            first, vowel, last = code // 588, code % 588 // 28, code % 28
            yield first in CLOSED, SHAPE[VOWELS[vowel]], last in (16, 17, 18, 26)


def level(voice):
    size = RATE // FPS
    n = len(voice) // size + 1
    padded = np.pad(voice, (0, n * size - len(voice))).reshape(n, size)
    return np.sqrt((padded ** 2).mean(1))


def mouth(text, voice):
    """한 장(1/24초)마다의 입모양을 숫자 글자로 돌려준다"""
    loud = level(voice)
    if loud.max() < .01:
        return "0" * len(loud)
    sung = loud > max(.012, loud.max() * .1)
    parts, frames = list(syllables(text)) or [(False, "1", False)], np.flatnonzero(sung)
    out = ["0"] * len(loud)
    for k, f in enumerate(frames):  # 소리가 나는 장면만 세어 글자를 차례로 나눠 준다
        at = k * len(parts) / len(frames)
        shut_first, shape, shut_last = parts[min(len(parts) - 1, int(at))]
        inside = at % 1
        quiet = loud[f] < loud.max() * .3
        out[f] = "0" if (shut_first and inside < .28) or (shut_last and inside > .75) else "1" if quiet and shape == "2" else shape
    return "".join(out)


def beats(voice, gap=.38):
    """말에 힘이 들어가는 순간(초). 몸짓과 고갯짓이 여기에 맞는다."""
    loud = np.convolve(level(voice), [.25, .5, .25], "same")
    rise = np.diff(loud, prepend=0)
    found = []
    for f in np.argsort(-rise):
        if rise[f] < loud.max() * .12:
            break
        if all(abs(f / FPS - b) >= gap for b in found):
            found.append(f / FPS)
    return [round(float(b), 2) for b in sorted(found)]
