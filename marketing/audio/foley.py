"""효과음팀: 발소리, 동전, 상자, 비처럼 화면에서 일어나는 일의 소리를 맞춘다. 녹음된 소리를 겹쳐 쓴다."""
import numpy as np

from . import scary
from .instruments import RATE, hit, play, put


def kit(name, n):
    return f"fx/{name}_{n % 5:03d}.ogg"


def sweep(seconds, low, high, loud, rise=True):
    """바람을 가르는 소리. 잡음의 색을 움직여 만든다."""
    from .mixer import band
    n = int(seconds * RATE)
    noise = np.random.default_rng(n).normal(0, 1, (n, 2))
    x = np.linspace(0, 1, n)[:, None]
    dark, bright = band(noise, low, low * 3), band(noise, high / 3, high)
    mix = dark * (1 - x) + bright * x if rise else bright * (1 - x) + dark * x
    shape = (x ** 2.2 * np.clip((1 - x) / .06, 0, 1)) if rise else np.clip(x / .05, 0, 1) * (1 - x) ** 2
    return mix * shape * loud / max(1e-6, np.abs(mix).max())


def sub(seconds, start, end, loud):
    """몸으로 느끼는 낮은 울림. 작은 휴대폰에서도 들리도록 배음을 섞는다."""
    t = np.arange(int(seconds * RATE)) / RATE
    phase = 2 * np.pi * np.cumsum(end + (start - end) * np.exp(-t * 9)) / RATE
    wave = np.tanh(1.8 * np.sin(phase)) * np.exp(-t * 3 / seconds) * np.clip(t / .004, 0, 1)
    return np.repeat(wave[:, None], 2, 1) * loud


def steps(track, start, end, floor, gap, loud, pan=(0, 0)):
    n, t = 0, start
    while t < end:
        put(track, t, hit(kit("footstep_" + floor, n * 3 + 1), loud=loud * (1 if n % 2 else .85), pan=pan[0] + (pan[1] - pan[0]) * (t - start) / max(.1, end - start), speed=.94 + .04 * (n % 3)))
        n, t = n + 1, t + gap


def impact(track, at, loud=1.0):
    """정체가 드러나거나 악역이 나타나는 순간: 숨을 들이쉬듯 밀려오다가 쿵"""
    swell = hit("cymbal_swell", 0, .35 * loud)
    peak = int(np.abs(swell).max(1).argmax())
    put(track, at - peak / RATE, swell[: peak + RATE // 2] * np.concatenate([np.ones(peak), np.linspace(1, 0, RATE // 2)])[: peak + RATE // 2, None])
    put(track, at, hit("drum", 1, .8 * loud))
    put(track, at, sub(1.6, 78, 41, .5 * loud))
    put(track, at, play("cellos_trem", 40, 1.6, .45 * loud))


def coin(track, at, up=True):
    """머리 위 숫자가 바뀔 때마다 나는 이 채널의 소리"""
    put(track, at, hit(kit("impactMetal_light", 1), loud=.35, speed=1.5))
    for k, key in enumerate((91, 96, 103) if up else (96, 91, 84)):
        put(track, at + k * .085, play("glock", key, .8, .75))


def whoosh(track, at, loud=.12):
    put(track, at - .22, sweep(.3, 300, 5000, loud))


def make(length, lines, timing, scenes):
    track = np.zeros((int(length * RATE) + RATE * 6, 2))
    for t, line in zip(timing, lines):  # 클리셰 극장: 대본에 적은 소리를 적힌 때에 낸다
        for name, at in line.get("cue", []):
            scary.CUES[name](track, t["start"] + at * t["dur"], t["start"] + t["dur"])
    cuts = {round(s, 3) for s, _, _ in scenes[1:]}
    place = None
    for i, (t, line) in enumerate(zip(timing, lines)):
        start, end, act, said = t["start"], t["start"] + t["dur"], line.get("act"), t["start"] + t["lead"] + t["voice"]
        turn = start + t["dur"] * .45  # stage.js의 CHANGE와 같은 때
        monster = "monster" in line.get("on", [])
        floor = {"home": "wood", "bank": "concrete", "market": "concrete"}.get(line.get("set"), "concrete")
        if i and line.get("set") != place and not line.get("quiet") and not line.get("lens"):  # 장소가 바뀔 때만 바람 소리로 넘어간다
            whoosh(track, start, .16)
        elif round(start, 3) in cuts and not line.get("quiet") and not line.get("lens"):
            whoosh(track, start, .09)
        place = line.get("set")
        if line.get("shot") == "giant":
            impact(track, start + .05)
        if act == "drop":
            put(track, start + .42, hit("drum", 1, .9)), put(track, start + .42, hit(kit("impactMining", 1), loud=.6, speed=.6)), put(track, start + .42, sub(1.2, 90, 40, .55))
        if act == "loom" and monster and line.get("shot") != "giant":
            put(track, start, sub(1.4, 52, 46, .22)), put(track, start + .1, hit(kit("impactSoft_heavy", 2), loud=.35, speed=.55))
        if act == "jump":
            put(track, start + .12, sweep(.16, 400, 3000, .07)), put(track, start + .62, hit(kit("footstep_" + floor, 2), loud=.5, speed=.85))
        if act in ("shock", "stun") and not line.get("quiet"):
            put(track, start + .1, play("violins_pizz", 74, .4, .55)), put(track, start + .1, play("violins_pizz", 75, .4, .5))
        if act == "run":
            steps(track, start, end, floor, .19, .42, (-.5, .5))
        elif line.get("away"):
            steps(track, start + .2, end, floor, .46, .26, (0, .7))
        elif monster and line.get("shot") == "monster" and act == "idle":
            for k in range(2):
                put(track, start + .15 + k * .55, hit(kit("impactPunch_heavy", k), loud=.4, speed=.5)), put(track, start + .15 + k * .55, sub(.5, 70, 44, .25))
        if line.get("card") or line.get("steps"):  # 신문 쪽지: 종이 소리와 줄마다 작은 음. 때는 cards.js의 FIRST, GAP과 같다
            before = lines[i - 1] if i else {}
            old, new = before.get("card") or {}, line.get("card") or {}
            kept = bool(old) and old.get("kind") == new.get("kind") and old.get("word", old.get("head")) == new.get("word", new.get("head"))
            count = lambda c: c.get("n", len(c.get("rows", [1])))
            first, last = (before.get("steps", 0), line["steps"]) if line.get("steps") else (count(old) if kept else 0, count(new))
            if new and not kept:
                whoosh(track, start + .02, .1)
            for k in range(first, last):
                at = start + (.25 + (k - first) * .75 + .3 if line.get("steps") else .2 + (k - first) * .45)
                put(track, at, play("harp", [72, 76, 79, 84][min(k, 3)], 1, .4))
                if line.get("steps"):
                    put(track, at, hit(kit("impactWood_medium", 1), loud=.3, speed=.8))
            if new.get("stamp"):
                put(track, start + .2 + (last - first) * .45 + .46, hit(kit("impactPunch_heavy", 1), loud=.45, speed=.8))
        if line.get("sheet"):  # 한 장 표: 값이 채워질 때마다 딱. 때는 sheet.js의 START, gapOf와 같다
            n = line["sheet"]
            for k in range(n):
                if k == line.get("guess"):  # 숨긴 줄은 답하는 순간에 울린다
                    put(track, end + .1, play("harp", 84, 1.2, .55)), put(track, end + .1, hit("belltree", 1, .2))
                    continue
                put(track, .9 + k * min(.42, 3.4 / n), hit(kit("impactWood_medium", k), loud=.3, speed=1.25)), put(track, .9 + k * min(.42, 3.4 / n), play("harp", 67 + [0, 2, 4, 7, 9, 12, 14, 16, 19, 21][min(k, 9)], .8, .38))
            put(track, .9 + n * min(.42, 3.4 / n) + .1, hit("belltree", 1, .2))
        if line.get("open"):  # 상자: 걸쇠, 나무 뚜껑, 쏟아지는 빛
            put(track, start + .16, hit(kit("impactMetal_medium", 2), loud=.3)), put(track, start + .3, hit(kit("impactWood_medium", 1), loud=.55, speed=.7))
            put(track, start + .34, hit("belltree", 1, .28)), put(track, start + .42, play("harp", 77, 1.5, .5)), put(track, start + .5, play("harp", 81, 1.5, .5)), put(track, start + .58, play("harp", 84, 1.5, .5))
            for k in range(7):
                put(track, start + .7 + k * .07, hit(kit("impactMetal_light", k), loud=.13, pan=(-1) ** k * .4, speed=1.4 + k * .07))
        if line.get("spoons"):
            for k in range(5):
                put(track, start + .5 + k * .22, hit(kit("impactPlate_light", k), loud=.4, pan=-.4 + k * .2, speed=1.25))
        if line.get("bowls") and line.get("shot") == "table":
            put(track, start + .1, hit(kit("impactPlate_light", 1), loud=.3, pan=-.2)), put(track, start + .7, hit(kit("impactPlate_light", 3), loud=.2, pan=.3, speed=1.15))
        if line.get("floatspoon"):
            put(track, turn, hit(kit("impactPlate_light", 0), loud=.35, speed=1.35)), put(track, turn, play("wineglass", 81, 2, .7))
        for value in line.get("heads", {}).values():
            if isinstance(value, list):
                digits = [int("".join(c for c in str(v) if c.isdigit()) or 0) for v in value]
                coin(track, turn, digits[1] >= digits[0])
        for value in line.get("size", {}).values():
            if isinstance(value, list):
                put(track, turn - .1, sweep(.6, 120, 1500, .2, value[1] > value[0])), put(track, turn + .45, hit(kit("impactSoft_heavy", 1), loud=.4, speed=.7 if value[1] > value[0] else 1.4))
        if line.get("petact") == "pop":
            for k in range(min(5, line["pets"] // 2)):
                put(track, start + .3 + k * .16, hit(kit("impactGeneric_light", k), loud=.4, speed=1.5 + k * .12, pan=-.4 + k * .2))
        if line.get("mute"):  # 떨어진 글자가 바닥에 닿는 소리
            fall = (start + .9 if line["who"] == "narrator" else said + .12) + 1.3
            for k in range(min(6, len(line["mute"]["text"]))):
                put(track, fall + k * .09, hit(kit("impactWood_light", k), loud=.5, speed=.8 + k * .05, pan=-.3 + k * .12))
        if line.get("reveal"):
            if line.get("view"):  # 안 보이던 사람이 돌아온다
                put(track, turn, hit("belltree", 3, .3)), put(track, turn, play("violins", 77, 2, .5)), put(track, turn, play("cellos", 50, 2, .5))
            elif line.get("quiet"):  # 조용히 드러나는 진실: 크게 치지 않고 한 음만
                put(track, said + .2, sub(1.8, 60, 38, .4)), put(track, said + .2, play("piano_full", 38, 3, .8)), put(track, said + .2, play("piano_full", 50, 3, .5)), put(track, said + .2, play("wineglass", 82, 2.5, .5))
            else:
                impact(track, said + .2)
        if (line.get("umbrella") or {}).get("gone"):
            put(track, turn, sweep(.35, 200, 6000, .16)), put(track, turn + .3, hit("finger_cymbal", 0, .22))
        elif (line.get("umbrella") or {}).get("open"):
            put(track, start + .08, hit(kit("impactSoft_medium", 1), loud=.3, speed=1.2))
        if line.get("shot") in ("letter", "board"):
            put(track, start + .1, hit("fx/scratch_001.ogg", loud=.2, speed=.8))
        if line.get("board"):
            put(track, start + .35, hit(kit("impactPlank_medium", 1), loud=.5, speed=.8))
        if line.get("tear"):
            put(track, said if said < end - .3 else start + t["dur"] * .7, play("glock", 98, 1, .3))
        if line.get("big"):
            put(track, start + .5, hit("drum", 3, .45))
    return track
