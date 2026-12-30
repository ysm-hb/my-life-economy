"""현장음팀: 낮의 새소리, 밤의 풀벌레, 빗소리, 방 안의 시계처럼 그 장소에 있다는 느낌을 만든다."""
import numpy as np

from .instruments import RATE, hit, put, seat
from .mixer import band, glide


def air(n, low, high, seed, sway=.35):
    """바람. 천천히 세졌다 약해진다. 왼쪽과 오른쪽이 따로 분다."""
    rng = np.random.default_rng(seed)
    noise = band(rng.normal(0, 1, (n, 2)), low, high)
    slow = np.stack([np.interp(np.arange(n), np.linspace(0, n, n // RATE + 4), rng.uniform(1 - sway * 2, 1, n // RATE + 4)) for _ in (0, 1)], 1)
    return noise * slow / max(1e-6, noise.std())


def birds(n, rng, every):
    track, t = np.zeros((n, 2)), rng.uniform(.3, 1.2)
    while t < n / RATE - 1:
        pan, base, loud = rng.uniform(-.9, .9), rng.uniform(2600, 4300), rng.uniform(.25, 1)
        for k in range(rng.integers(2, 6)):
            d = rng.uniform(.05, .12)
            x = np.arange(int(d * RATE)) / RATE
            bend = base * (1 + rng.uniform(-.12, .18) * x / d + .03 * np.sin(2 * np.pi * 32 * x))
            call = np.sin(2 * np.pi * np.cumsum(bend) / RATE) * np.sin(np.pi * x / d) ** 1.5
            put(track, t + k * rng.uniform(.1, .17), seat(np.repeat(call[:, None], 2, 1), pan) * loud)
        t += rng.exponential(every) + .7
    return track


def crickets(n, seed):
    t, track = np.arange(n) / RATE, np.zeros((n, 2))
    for k, (freq, rate, pan, loud) in enumerate(((4150, 1.7, -.7, 1), (4480, 1.3, .75, .8), (3900, 2.1, .2, .4))):
        chirp = np.clip(np.sin(2 * np.pi * rate * t + k), 0, 1) ** 1.5 * (.5 + .5 * np.sin(2 * np.pi * 42 * t))
        track += seat(np.repeat((np.sin(2 * np.pi * freq * t) * chirp)[:, None], 2, 1), pan) * loud
    return track


def rain(n):
    rng = np.random.default_rng(5)
    body = air(n, 500, 9000, 5, .12) * .55 + air(n, 120, 700, 6, .15) * .4
    drops = np.zeros((n, 2))
    for _ in range(int(n / RATE * 26)):
        d = int(rng.uniform(.004, .012) * RATE)
        x = np.arange(d) / RATE
        put(drops, rng.uniform(0, n / RATE), seat(np.repeat((np.sin(2 * np.pi * rng.uniform(900, 3200) * x) * np.exp(-x * 420))[:, None], 2, 1), rng.uniform(-1, 1)) * rng.uniform(1, 5))
    return body + drops * .8


def make(length, lines, timing):
    n = int(length * RATE) + RATE * 6
    total, rng = np.zeros((n, 2)), np.random.default_rng(11)

    def where(test, soft=.8):
        on = np.zeros(n)
        for t, line in zip(timing, lines):
            if test(line):
                on[int(t["start"] * RATE): int((t["start"] + t["dur"]) * RATE)] = 1
        return glide(on, soft)[:, None] if on.any() else None

    outside = lambda l: l.get("set") in ("town", "market") and not l.get("rain")
    layers = (
        (lambda l: outside(l) and l.get("mood") in (None, "day", "flashback"), lambda: air(n, 180, 1400, 1) * .0045 + birds(n, rng, 1.6) * .02),
        (lambda l: outside(l) and l.get("mood") == "sunset", lambda: air(n, 140, 900, 2) * .008 + birds(n, rng, 5) * .009),
        (lambda l: outside(l) and l.get("mood") == "night", lambda: air(n, 120, 700, 3) * .006 + crickets(n, 3) * .0065),
        (lambda l: l.get("mood") == "evil", lambda: air(n, 60, 320, 4, .5) * .016),
        (lambda l: l.get("set") == "villa", lambda: air(n, 110, 620, 13, .5) * .013 + air(n, 500, 1100, 14, .48) * .003 + crickets(n, 5) * .003),
        (lambda l: l.get("set") == "hall", lambda: air(n, 60, 300, 15, .3) * .008),
        (lambda l: l.get("set") == "cellar", lambda: air(n, 40, 210, 16, .4) * .016),
        (lambda l: l.get("rain"), lambda: rain(n) * .016),
        (lambda l: l.get("set") == "home" and not l.get("rain"), lambda: air(n, 90, 400, 8, .1) * .003),
    )
    for test, sound in layers:
        on = where(test)
        if on is not None:
            total += sound() * on
    for t, line in zip(timing, lines):  # 집 안의 시계. 아무도 말하지 않을 때 들린다
        if line.get("set") in ("home", "hall") and line.get("mood") != "chase":
            at = np.ceil(t["start"])
            while at < t["start"] + t["dur"]:
                put(total, at, hit("fx/tick_001.ogg" if at % 2 else "fx/tick_002.ogg", loud=.05, pan=.6, speed=.7))
                at += 1
    return total * 2.2
