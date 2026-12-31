"""효과음팀 공포 담당: 문이 삐걱대고, 두꺼비집이 올라가고, 고양이가 우는 소리. 대본의 cue에 적은 이름으로 부른다."""
import numpy as np

from .instruments import RATE, hit, play, put, seat


def both(x, loud, pan=0):
    return seat(np.repeat((x / max(1e-6, np.abs(x).max()))[:, None], 2, 1), pan) * loud


def tones(x, bands):
    from .mixer import band
    two = np.repeat(x[:, None], 2, 1)
    return sum(band(two, a, b) * k for a, b, k in bands)[:, 0]


def kit(name, n):
    return f"fx/{name}_{n % 5:03d}.ogg"


def creak(track, at, end, seconds=1.5):
    """마른 나무가 걸렸다 풀렸다 하며 내는 소리. 걸리는 간격이 점점 바뀐다."""
    rng, n = np.random.default_rng(3), int(seconds * RATE)
    x, t = np.zeros(n), 0.0
    while t < seconds:
        k = t / seconds
        gap = 1 / (38 + 95 * np.sin(np.pi * k) ** 1.4) * rng.uniform(.85, 1.2)
        i = int(t * RATE)
        m = min(n - i, 700)
        x[i:i + m] += rng.normal(0, 1, m) * np.exp(-np.arange(m) / 90) * rng.uniform(.5, 1)
        t += gap
    x = tones(x, ((480, 700, 1.4), (1050, 1500, 1.2), (2300, 3100, .7), (150, 320, .5))) * np.sin(np.pi * np.linspace(0, 1, n)) ** .5
    put(track, at, both(x, .42, .3))


def meow(track, at, end):
    d = .62
    t = np.arange(int(d * RATE)) / RATE
    f = np.interp(t, [0, .14, .4, d], [560, 860, 760, 470]) * (1 + .012 * np.sin(2 * np.pi * 26 * t))
    phase = 2 * np.pi * np.cumsum(f) / RATE
    raw = sum(np.sin(k * phase) / k ** .8 for k in range(1, 12))
    open_ = np.interp(t, [0, .2, .42, d], [0, 1, .8, 0])
    x = (tones(raw, ((500, 1100, 1),)) + tones(raw, ((1400, 2600, 1.1),)) * open_ + tones(raw, ((3000, 4600, .5),)) * open_ ** 2) * np.interp(t, [0, .05, .35, d], [0, 1, .85, 0])
    put(track, at, both(x, .34, -.3))


def stinger(track, at, end, loud=1.0):
    """활로 긁듯 부딪히는 반음들과 큰북"""
    for k, key in enumerate((86, 87, 80, 81)):
        put(track, at + .006 * k, play("violins_trem", key, .9, .95 * loud)), put(track, at, play("violins", key - 1, .35, .6 * loud))
    put(track, at, play("cellos_trem", 41, 1.1, .8 * loud)), put(track, at, hit("drum", 1, .9 * loud)), boom(track, at, end, .5 * loud)


def boom(track, at, end, loud=.55):
    from .foley import sub
    put(track, at, sub(1.8, 74, 36, loud)), put(track, at, hit(kit("impactSoft_heavy", 1), loud=loud * .8, speed=.5))


def scream(track, at, end):
    """비명에 얹는 바이올린의 미끄러짐"""
    t = np.arange(int(1.1 * RATE)) / RATE
    f = np.interp(t, [0, .12, .8, 1.1], [900, 1750, 1500, 1100]) * (1 + .02 * np.sin(2 * np.pi * 9 * t))
    x = sum(np.sin(k * 2 * np.pi * np.cumsum(f) / RATE) / k for k in range(1, 6)) * np.interp(t, [0, .03, .5, 1.1], [0, 1, .6, 0])
    put(track, at, both(x, .1, -.2)), put(track, at, hit("cymbal_swell", 1, .25))


def thunder(track, at, end):
    rng, n = np.random.default_rng(9), int(2.6 * RATE)
    t = np.arange(n) / RATE
    x = tones(rng.normal(0, 1, n), ((35, 160, 1.6), (160, 700, .7), (700, 3500, .3))) * (np.exp(-t * 1.7) + .5 * np.exp(-(t - .7) ** 2 * 14)) * np.clip(t / .01, 0, 1)
    put(track, at, both(x, .5))


def heart(track, at, end):
    from .foley import sub
    while at < end - .2:
        put(track, at, sub(.3, 72, 48, .42)), put(track, at + .19, sub(.26, 62, 44, .28))
        at += .78


def breath(track, at, end):
    n = int(.8 * RATE)
    x = tones(np.random.default_rng(4).normal(0, 1, n), ((700, 1700, 1), (2400, 4200, .5))) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * (1 + .4 * np.sin(np.arange(n) / RATE * 2 * np.pi * 11))
    put(track, at, both(x, .09, -.1))


def walk(name, gap, loud, count=None, slow=1.0, pan=(0, 0)):
    def make(track, at, end):
        n, first = 0, at
        while at < end - .05 and (count is None or n < count):
            put(track, at, hit(kit("footstep_" + name, n * 3 + 1), loud=loud * (1 if n % 2 else .85), pan=pan[0] + (pan[1] - pan[0]) * (at - first) / max(.1, end - first), speed=slow * (.95 + .04 * (n % 3))))
            n, at = n + 1, at + gap
    return make


def scatter(track, at, end):
    """넷이 사방으로 뛰어간다"""
    for k, pan in enumerate(((0, -1), (0, 1), (-.2, -.6))):
        walk("wood", .13 + k * .012, .5, pan=pan)(track, at + k * .05, end)


def buzz(track, at, end):
    rng = np.random.default_rng(6)
    for _ in range(7):
        n = int(rng.uniform(.03, .1) * RATE)
        t = np.arange(n) / RATE
        put(track, at + rng.uniform(0, .7), both(np.tanh(4 * np.sin(2 * np.pi * 120 * t)) + .5 * rng.normal(0, 1, n), .09))


def click(track, at, end, loud=.6):
    put(track, at, hit(kit("impactMetal_medium", 1), loud=loud, speed=.8)), put(track, at + .02, hit(kit("impactPlank_medium", 2), loud=loud * .7, speed=1.3))


def hum(up):
    def make(track, at, end):
        t = np.arange(int(1.1 * RATE)) / RATE
        f = np.interp(t, [0, 1.1], [50, 118] if up else [118, 34])
        x = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / RATE)) * (np.interp(t, [0, .2, .6, 1.1], [0, 1, .7, 0]) if up else np.interp(t, [0, .02, 1.1], [0, 1, 0]))
        put(track, at, both(x, .2)), click(track, at, end, .35)
    return make


def crash(track, at, end):
    for k in range(5):
        put(track, at + k * .07, hit(kit("impactPlate_light", k), loud=.55, pan=-.5 + k * .08, speed=.8 + k * .07))
    put(track, at, hit(kit("impactWood_medium", 1), loud=.8, pan=-.4, speed=.7))


def rattle(track, at, end):
    k = 0
    while at < end - .25:
        put(track, at, hit(kit("impactWood_medium", k), loud=.42, speed=.85, pan=-.2)), put(track, at + .03, hit(kit("impactMetal_light", k), loud=.32, speed=.9, pan=-.1))
        k, at = k + 1, at + (.11 if k % 4 else .24)


def through(track, at, end):
    """벽을 스르르 지나간다"""
    from .foley import sweep
    put(track, at, sweep(.9, 300, 5200, .14)), put(track, at + .15, hit("belltree", 2, .22)), put(track, at + .1, play("wineglass", 78, 1.6, .7)), put(track, at + .1, play("wineglass", 82, 1.6, .5))


def bell(track, at, end):
    put(track, at, play("piano_full", 34, 3, .9)), put(track, at, play("piano_full", 40, 3, .5)), put(track, at + .01, play("glock", 79, 2.5, .5))


def tag(track, at, end):
    """클리셰 이름표가 찍히는 소리. 이 채널의 도장이다"""
    put(track, at, hit(kit("impactPlank_medium", 0), loud=.38, speed=1.35)), put(track, at + .07, hit("finger_cymbal", 0, .14))


def fleeing(track, at, end):
    from .foley import sweep
    while at < end - .3:
        put(track, at, sweep(.34, 350, 3800, .1)), put(track, at + .1, play("violins_pizz", 86, .2, .35))
        at += .4


def musicbox(track, at, end):
    for k, key in enumerate((86, 81, 82, 81)):
        put(track, at + k * .26, play("glock", key, 1.4, .8))


def swell(track, at, end):
    sound = hit("cymbal_swell", 0, .4)
    peak = int(np.abs(sound).max(1).argmax())
    put(track, end - peak / RATE, sound[:peak] * np.clip(np.linspace(40, 0, peak), 0, 1)[:, None])


def zip_(track, at, end):
    from .foley import sweep
    put(track, at, sweep(.4, 300, 6000, .22, False))


def drip(track, at, end):
    t = np.arange(int(.12 * RATE)) / RATE
    for k in (0, .8):
        put(track, at + k, both(np.sin(2 * np.pi * (1300 + 5200 * t) * t) * np.exp(-t * 45), .16, .5))


def squeak(loud=.3, long=1.0):
    """삑삑이 신발. 눌릴 때 올라가고 놓을 때 내려온다"""
    def make(track, at, end):
        d = .2 * long
        t = np.arange(int(d * RATE)) / RATE
        f = np.interp(t, [0, d * .35, d], [1500, 2350, 1750])
        x = (np.sin(2 * np.pi * np.cumsum(f) / RATE) + .35 * np.sin(4 * np.pi * np.cumsum(f) / RATE)) * np.interp(t, [0, .015, d * .6, d], [0, 1, .7, 0])
        put(track, at, both(x, loud, .1))
    return make


def puff(track, at, end):
    """막힌 신발에서 바람만 새는 소리"""
    n = int(.22 * RATE)
    put(track, at, both(tones(np.random.default_rng(8).normal(0, 1, n), ((250, 900, 1),)) * np.sin(np.pi * np.linspace(0, 1, n)), .16, .1))


def shutter(track, at, end):
    """무거운 철문이 내려온다"""
    for k in range(9):
        put(track, at + k * .055, hit(kit("impactMetal_light", k), loud=.22, speed=.7 - k * .02))
    put(track, at + .52, hit(kit("impactMetal_medium", 3), loud=.8, speed=.6)), boom(track, at + .52, end, .4)


def beat(track, at, end):
    """번호 하나마다 떨어지는 낮은 한 방"""
    from .foley import sub
    put(track, at, sub(.5, 60, 40, .5)), put(track, at, hit("fx/tick_001.ogg", loud=.2, speed=.6))


def bones(track, at, end):
    """마디가 하나씩 꺾이는 소리"""
    rng = np.random.default_rng(int(at * 100))
    for _ in range(9):
        n = int(rng.uniform(.012, .03) * RATE)
        put(track, at + rng.uniform(0, .75), both(tones(rng.normal(0, 1, n + 400), ((900, 3800, 1), (200, 500, .8))) * np.exp(-np.arange(n + 400) / 160), rng.uniform(.15, .4), rng.uniform(-.3, .3)))
    put(track, at, play("cellos_trem", 37, 1.2, .5))


def slaps(track, at, end):
    """손바닥으로 유리를 두드린다"""
    k = 0
    while at < end - .15:
        put(track, at, hit(kit("impactPlate_light", k), loud=.3, speed=.55, pan=.35)), put(track, at, hit(kit("impactSoft_heavy", k), loud=.4, speed=.9, pan=.35))
        k, at = k + 1, at + (.16 if k % 3 else .34)


def shut(track, at, end):
    put(track, at, hit(kit("impactWood_medium", 2), loud=1, speed=.55)), boom(track, at, end, .5)


CUES = {
    "beat": beat, "bones": bones, "slaps": slaps, "shut": shut, "paper": lambda t, a, e: put(t, a, both(tones(np.random.default_rng(2).normal(0, 1, int(.25 * RATE)), ((1800, 7000, 1),)) * np.sin(np.pi * np.linspace(0, 1, int(.25 * RATE))) ** 2, .14)),
    "squeak": squeak(), "squeak_far": squeak(.09), "puff": puff, "shutter": shutter,
    "creak": creak, "meow": meow, "stinger": stinger, "stinger_soft": lambda t, a, e: stinger(t, a, e, .5), "boom": boom, "scream": scream, "thunder": thunder, "heart": heart, "breath": breath,
    "run": scatter, "zip": zip_, "steps_stone": walk("concrete", .42, .5), "steps_slow": walk("concrete", .72, .75, None, .8, (-.7, -.2)), "steps_stop": walk("concrete", .62, .95, 3, .75, (-.2, .3)),
    "buzz": buzz, "poweroff": hum(False), "poweron": hum(True), "switch": click, "crash": crash, "rattle": rattle, "pass": through, "bell": bell, "tag": tag, "fleeing": fleeing, "musicbox": musicbox,
    "swell": swell, "drip": drip, "scratch": lambda t, a, e: put(t, a, hit("fx/scratch_001.ogg", loud=.35, speed=.7)), "wind": lambda t, a, e: None,
}
