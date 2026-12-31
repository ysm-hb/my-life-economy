"""믹싱팀: 목소리를 또렷하게 다듬고, 음악과 효과음을 제자리에 앉힌 뒤, 유튜브와 인스타그램에 맞는 크기로 마무리한다."""
import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import butter, oaconvolve, resample_poly, sosfilt, sosfiltfilt

RATE = 44100
TARGET, CEILING = -14.0, -1.0  # 전체 크기(LUFS)와 가장 큰 순간(dBTP)


def db(x):
    return 10 ** (x / 20)


def glide(values, seconds):
    """갑자기 바뀌는 값을 부드럽게 잇는다"""
    return uniform_filter1d(np.asarray(values, dtype=float), max(1, int(seconds * RATE)), mode="nearest")


def band(x, low, high):
    return sosfilt(butter(2, [low, min(high, RATE * .49)], "bandpass", fs=RATE, output="sos"), x, axis=0)


def bell(x, freq, gain, q=1.0):
    """freq 언저리를 gain dB만큼 올리거나 내린다"""
    a, w = db(gain / 2), 2 * np.pi * freq / RATE
    s, c = np.sin(w) / 2 / q, np.cos(w)
    top, bottom = np.array([1 + s * a, -2 * c, 1 - s * a]), np.array([1 + s / a, -2 * c, 1 - s / a])
    return sosfilt(np.concatenate([top, bottom])[None] / bottom[0], x, axis=0)


def low_cut(x, freq, order=2):
    return sosfilt(butter(order, freq, "highpass", fs=RATE, output="sos"), x, axis=0)


def high_cut(x, freq, order=1):
    return sosfilt(butter(order, freq, "lowpass", fs=RATE, output="sos"), x, axis=0)


def squeeze(x, threshold, ratio, fast=.006, slow=.12):
    """큰 소리를 살짝 눌러 작은 말까지 고르게 들리게 한다"""
    level = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    level = np.sqrt(uniform_filter1d(level ** 2, int(.02 * RATE)).clip(0))
    over = np.maximum(0, 20 * np.log10(level + 1e-6) - threshold) * (1 - 1 / ratio)
    over = uniform_filter1d(maximum_filter1d(over, int(slow * RATE)), int((fast + slow) * RATE / 2))
    gain = db(-over)
    return x * (gain if x.ndim == 1 else gain[:, None])


def polish(voice, monster=False):
    """대사 한 줄: 웅웅거림을 덜고, 발음이 들리는 높이를 살리고, 치찰음을 누른다"""
    voice = low_cut(voice, 55 if monster else 105)
    voice = bell(bell(bell(voice, 280, -3.5, .9), 3100, 2.8, .8), 10500, 2.5, .7)
    if monster:  # 악역의 낮은 울림은 남기되, 자음이 묻히지 않게 말소리 높이를 앞으로 꺼낸다
        voice = bell(bell(voice, 190, -4, .8), 2100, 4, .7)
    hiss = band(voice, 5500, 11000)
    heavy = np.sqrt(uniform_filter1d(hiss ** 2, int(.012 * RATE)).clip(0))
    voice = voice - hiss * np.clip(1 - .035 / (heavy + 1e-6), 0, .6)
    return squeeze(voice, -22, 2.6)


def room(seconds, dark, seed, early=6):
    """공간의 울림. 왼쪽과 오른쪽이 달라 넓게 들린다."""
    rng, n = np.random.default_rng(seed), int(seconds * RATE)
    t = np.arange(n) / RATE
    tail = high_cut(rng.normal(0, 1, (n, 2)), dark, 2) * np.exp(-t * 6.9 / seconds)[:, None] * np.clip(t / .025, 0, 1)[:, None]
    for _ in range(early):
        tail[int(rng.uniform(.006, .05) * RATE), rng.integers(0, 2)] += rng.uniform(2, 5)
    return low_cut(tail / np.sqrt((tail ** 2).sum(0)), 180)


ROOMS = {"home": (.35, 5200, 1), "town": (.55, 4200, 2), "market": (.6, 4600, 3), "bank": (1.7, 3800, 4), "hallway": (.8, 4400, 9), "office": (.5, 5200, 11), "villa": (.7, 3600, 7), "cellar": (2.3, 3000, 8), "hall": (2.6, 5200, 5), "memory": (2.2, 3600, 6)}


def wet(x, name):
    x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1)
    return np.stack([oaconvolve(x[:, c], IR(name)[:, c]) for c in (0, 1)], 1)


def IR(name, _made={}):
    if name not in _made:
        _made[name] = room(*ROOMS[name])
    return _made[name]


def loudness(x):
    """방송 표준(ITU-R BS.1770)으로 잰 크기"""
    from pyloudnorm import Meter
    return Meter(RATE).integrated_loudness(x)


def true_peak(x):
    return 20 * np.log10(max(1e-6, np.abs(resample_poly(x, 4, 1, axis=0)).max()))


def limit(x, ceiling):
    peak = np.abs(x).max(1)
    need = np.minimum(1, db(ceiling) / (peak + 1e-9))
    look = int(.005 * RATE)
    gain = uniform_filter1d(minimum_filter1d(need, look * 2 + 1), look)
    return x * gain[:, None]


def master(x):
    x = low_cut(x, 28)
    x = squeeze(x, -12, 1.25, .02, .2)
    for _ in range(3):  # 크기를 맞추고 넘치는 순간만 누르기를 되풀이한다
        x = limit(x * db(TARGET - loudness(x)), CEILING - .4)
    return x * min(1, db(CEILING - true_peak(x)))


def clear(talk, rest, spans, want=16.0):
    """대사 한 줄마다, 말이 들리는 높이에서 목소리가 나머지 소리보다 want dB 이상 크도록 나머지를 더 줄인다"""
    ears = butter(2, [300, 4000], "bandpass", fs=RATE, output="sos")
    voice, others = (sosfiltfilt(ears, x.mean(1)) for x in (talk, rest))
    gain, margins = np.zeros(len(talk)), []
    for start, end in spans:
        a, b = int(start * RATE), int(end * RATE)
        loud = voice[a:b][np.abs(voice[a:b]) > .01]
        if len(loud) < 100:
            continue
        margin = 10 * np.log10((loud ** 2).mean() / (np.mean(others[a:b] ** 2) + 1e-10))
        margins.append(margin)
        gain[max(0, a - int(.12 * RATE)): b + int(.1 * RATE)] = -np.clip(want - margin, 0, 16)
    return db(glide(gain, .18))[:, None], margins


def blend(talk, talk_wet, sfx, back, air, spans):
    """말할 때 음악이 비켜선다. 전체를 줄이면서 목소리가 있는 높이만 한 번 더 비운다."""
    n = len(talk)
    busy = np.zeros(n)
    for start, end in spans:
        busy[max(0, int((start - .15) * RATE)): int((end + .15) * RATE)] = 1
    busy = glide(busy, .25)[:, None]
    back, sfx, air = back[:n], sfx[:n], air[:n]
    middle = sosfiltfilt(butter(1, [900, 4200], "bandpass", fs=RATE, output="sos"), back, axis=0)
    rest = (back - middle * .5 * busy) * (1 - .45 * busy) + sfx * (1 - .15 * busy) + air * (1 - .25 * busy)
    if not spans:
        return rest
    gain, margins = clear(talk, rest, spans)
    print("[믹싱팀] 줄마다 목소리가 앞선 정도(dB), 고치기 전:", " ".join(f"{m:.0f}" for m in margins), "/ 고친 뒤:", " ".join(f"{m:.0f}" for m in clear(talk, rest * gain, spans)[1]))
    return talk + talk_wet[:n] + rest * gain
