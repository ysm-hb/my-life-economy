"""작곡팀: 장면의 감정에 맞춰 곡을 쓰고 실제 악기로 연주한다. 가락은 모두 이 채널을 위해 새로 지은 것이다.
한 편은 하나의 주제 가락으로 이어진다. 밝을 때는 토막만 살짝, 마음이 움직일 때 비로소 끝까지 들린다."""
import numpy as np

from .instruments import RATE, hit, play, put

# 화음: (낮은음, 가운데 화음)
F, C, DM, BB, AM, GM, A7 = (41, [57, 60, 65]), (36, [55, 60, 64]), (38, [57, 62, 65]), (34, [58, 62, 65]), (33, [57, 60, 64]), (43, [55, 58, 62]), (33, [57, 61, 64])
# 주제 가락: 두 마디씩 네 번. (음, 박자)
THEME = [
    [(74, 1.5), (72, .5), (74, 1), (77, 1)], [(76, 1.5), (74, .5), (72, 2)], [(72, 1.5), (69, .5), (72, 1), (76, 1)], [(74, 3), (69, 1)],
    [(77, 1.5), (76, .5), (74, 1), (77, 1)], [(79, 2), (76, 2)], [(81, 1.5), (79, .5), (76, 2)], [(74, 4)],
]
MOODS = {  # 빠르기, 화음, 편성
    "day": (92, [DM, BB, F, C], "light"),
    "evil": (84, [DM, DM, BB, A7], "threat"),
    "night": (66, [DM, BB, GM, A7], "still"),
    "sunset": (76, [BB, C, AM, DM], "heart"),
    "flashback": (72, [BB, C, AM, DM], "memory"),
}


# 클리셰 극장: 공포 영화와 그 뒤집힌 웃음. 가락과 화음은 새로 지었다
SCARE = {"dread": 58, "tension": 66, "panic": 152, "sneak": 104, "elegy": 63}
LULLABY = [[(86, 1), (81, .5), (82, .5)], [(81, 1.5), (77, .5)], [(79, 1), (74, .5), (76, .5)], [(74, 2)]]


def scare(length, mood, rng):
    half = 120 / SCARE[mood]
    halves = max(1, round(length / half))
    beat = length / halves / 2
    track = np.zeros((int((length + 6) * RATE), 2))

    def note(name, key, at, beats, loud):
        if at * beat < length - .05:
            put(track, max(0, at * beat + rng.normal(0, .005)), play(name, key, beats * beat, loud * rng.uniform(.93, 1.05)))

    for h in range(halves):
        at, bar = h * 2, h % 4
        if mood == "dread":
            note("bass", 38, at, 2.4, .7), note("cellos_trem", 50 + (bar == 3), at, 2.2, .34)
            if h % 2 == 0:
                note("piano_soft", (81, 80)[h // 2 % 2], at + .5, 2.5, .75), note("piano_soft", 69, at + 1.25, 2, .4), note("wineglass", 82, at, 4, .32)
            else:
                note("violins_trem", 80 + bar // 2, at, 2, .15)
        elif mood == "tension":  # 심장처럼 두 번씩 뛰고, 떨리는 음이 반음씩 기어오른다
            for k, loud in ((0, .8), (.4, .5), (1, .8), (1.4, .5)):
                note("bass_pizz", 33, at + k, .4, loud)
            note("violins_trem", 74 + min(9, h), at, 2.1, .2 + .035 * min(8, h)), note("violins_trem", 75 + min(9, h), at, 2.1, .16 + .03 * min(8, h)), note("cellos", 38, at, 2.1, .4)
        elif mood == "panic":
            root = (38, 38, 41, 37)[bar]
            for i in range(4):
                note("cellos_spic", root + (12, 24, 15, 18)[i], at + i * .5, .45, (.95, .6, .75, .6)[i]), note("violins_pizz", root + (36, 39, 42, 44)[i], at + i * .5 + .25, .3, .42)
            note("bass_pizz", root, at, .8, .9), put(track, at * beat, hit("timpani", bar, .55 if h % 2 == 0 else .3, .2))
            if bar == 3:
                note("violins_trem", 86, at, 2, .3)
        elif mood == "sneak":  # 발끝으로 걷는 우스운 곡
            line = [(50, 57), (53, 60), (49, 58), (57, 52)][bar]
            for i in range(4):
                note("cellos_pizz" if i % 2 == 0 else "violins_pizz", line[i // 2] + (0 if i % 2 == 0 else 24), at + i * .5, .4, .7 if i % 2 == 0 else .42)
            note("bass_pizz", line[0] - 12, at, .8, .7)
            if bar == 3:
                note("flute", 77, at + 1, .4, .3), note("flute", 76, at + 1.5, .5, .3)
        else:  # 오르골 자장가
            when = at
            for key, d in LULLABY[bar]:
                note("glock", key, when, d + .6, .72), note("harp", key - 12, when, d + .5, .45)
                when += d
            note("violas", (50, 53, 55, 50)[bar], at, 2.2, .3), note("cellos", (38, 41, 43, 38)[bar], at, 2.2, .34)
    return track


def cue(length, mood, first, power, quiet, rng):
    """한 장면의 곡. 마디가 장면의 끝에 딱 떨어지도록 빠르기를 조금 맞춘다. quiet(초)는 그 순간이 조용해야 하는지 알려 준다."""
    bpm, chords, style = MOODS[mood]
    half = 120 / bpm
    halves = max(1, round(length / half))
    beat = length / halves / 2
    track = np.zeros((int((length + 6) * RATE), 2))

    def note(name, key, at, beats, loud):
        if at * beat < length - .05:
            put(track, max(0, at * beat + rng.normal(0, .006)), play(name, key, beats * beat, loud * rng.uniform(.93, 1.05)))

    for h in range(halves):
        bar, at, left = first + h // 2, h * 2, min(4, (halves - h) * 2)
        root, triad = chords[bar % 4]
        hush = quiet(at * beat)
        full = .55 + .45 * power
        strong = h % 2 == 0
        if style == "light":
            for i in range(4):
                key = triad[(0, 2, 1, 2)[i]]
                note("violins_pizz", key + 12, at + i * .5, .5, (.42 if i else .55) * (.55 if hush else 1))
            note("bass_pizz", root, at, 1, .6)
            if not hush:
                note("cellos_pizz", triad[0] - 5 if strong else triad[1] - 12, at + 1, 1, .5)
                if bar % 4 == 3 and strong:  # 주제 가락의 토막
                    for k, (key, d) in enumerate(((86, .5), (84, .5), (86, .5), (89, 1))):
                        note("glock", key, at + k * .5, d, .5)
            if strong:
                note("violas", triad[1], at, left, .3)
        elif style == "threat":
            if strong:
                note("cellos_trem", root + 12 if root < 40 else root, at, left, .75 * full)
                note("bass", root, at, left, .8 * full)
                note("violins_trem", triad[2] + 12, at, left, .3 * full)
                put(track, at * beat, hit("timpani", bar % 5, .5 * full, .2))
            if not hush:
                for i in range(4):
                    note("cellos_spic", root + (12, 12, 13 if bar % 4 == 3 else 15, 12)[i], at + i * .5, .5, (.75, .4, .55, .4)[i] * full)
        elif style == "still":
            if strong:
                note("bass", root, at, left, .45)
                note("violins", triad[2] + 12, at, left, .26)
                note("violas", triad[0], at, left, .26)
                note("piano_soft", triad[2] + 12, at + .5, 3, .55)
                note("piano_soft", triad[1] + 12, at + 2, 2, .42)
            elif bar % 2 and not hush:
                note("harp", triad[1] + 24, at + 1, 2, .3)
        else:
            heart = style == "heart"
            wave = [root + 12, triad[0], triad[1], triad[2]]
            for i in range(4):
                note("piano_soft", wave[i] if strong else wave[3 - i] if i else triad[0], at + i * .5, 1.5, (.5 if i else .66) * (.8 if hush else 1))
            if strong:
                note("piano_soft", root, at, left, .6)
                note("cellos", root + 12, at, left, (.3 if hush else .55) * full)
                note("violas", triad[1], at, left, (.25 if hush else .45) * full)
                if heart and not hush:
                    note("bass", root, at, left, .5 * full)
                    note("violins", triad[2] + 12, at, left, .5 * full)
                when = at
                for key, d in THEME[bar % 8]:
                    if when - at < left:
                        note("piano_full" if heart and not hush else "piano_soft", key, when, d, .62)
                        if heart and power > .55:
                            note("violin_solo", key, when, d, (.3 if hush else .55) * full)
                        elif not heart:
                            note("flute", key, when, d, .22)
                    when += d
                if heart and power > .8 and not hush:
                    note("horn", root + 12, at, left, .35)
    return track, first + (halves + 1) // 2


def compose(length, scenes, quiet, stops, seed=7):
    """scenes: [(시작, 끝, 분위기)], quiet: 조용한 구간, stops: 음악이 아예 멎는 구간 [(시작, 끝)]"""
    rng, track, place = np.random.default_rng(seed), np.zeros((int(length * RATE) + RATE * 6, 2)), {}
    for start, end, mood in scenes:
        if mood == "none":
            continue
        part, place[mood] = (scare(end - start, mood, rng), 0) if mood in SCARE else cue(end - start, mood, place.get(mood, 0), min(1, (start + end) / 2 / length * 1.15),
                                lambda t, s=start: any(a <= s + t + .05 < b for a, b in quiet), rng)
        size = int((end - start) * RATE)
        out = int((1.4 if mood in ("sunset", "flashback", "night") else .9) * RATE)  # 다음 장면으로 여운을 남긴다
        part = part[: size + out]
        part[-out:] *= np.linspace(1, 0, out)[:, None] ** 2
        put(track, start, part)
    gate = np.ones(len(track))
    for a, b in stops:
        gate[int(a * RATE): int(b * RATE)] = 0
    from .mixer import glide
    return track * glide(gate, .05)[:, None]
