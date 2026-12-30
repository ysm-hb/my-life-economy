"""음성부: 대사를 읽어 out/<id>/timing.json과 sound.wav를 만든다. 음악과 효과음은 여기서 직접 합성해 저작권 문제가 없다.
python sound.py episodes/001-lunch-tax.json [--silent]   --silent는 목소리 없이 음악만 만든다."""
import json
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 44100
ROOT = Path(__file__).parent


def note(freq, seconds, kind="pluck", volume=0.2):
    t = np.arange(int(RATE * seconds)) / RATE
    if kind == "bass":
        return volume * (np.sin(2 * np.pi * freq * t) + .3 * np.sin(4 * np.pi * freq * t)) * np.exp(-t * 5)
    return volume * (np.sin(2 * np.pi * freq * t) + .35 * np.sin(6 * np.pi * freq * t) * np.exp(-t * 14)) * np.exp(-t * 8)


def put(track, start, sound):
    i = int(start * RATE)
    sound = sound[: max(0, len(track) - i)]
    track[i:i + len(sound)] += sound


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


# 음악감독: 장면의 분위기마다 (빠르기, [(낮은음, 가락)...], 악기 느낌)
MOODS = {
    "day": (126, [(48, [72, 76, 79, 76]), (45, [69, 72, 76, 72]), (41, [69, 72, 77, 72]), (43, [71, 74, 79, 74])], "bounce"),
    "evil": (126, [(45, [57, 60, 64, 60]), (45, [57, 60, 64, 60]), (41, [57, 60, 65, 60]), (40, [56, 59, 64, 59])], "bounce"),
    "night": (100, [(38, [62, 65, 69, 68]), (38, [62, 65, 69, 68]), (34, [62, 65, 70, 65]), (33, [61, 64, 69, 64])], "sneak"),
    "flashback": (84, [(41, [72, 76, 81, 76]), (40, [71, 76, 79, 76]), (38, [69, 74, 77, 74]), (43, [71, 74, 77, 74])], "piano"),
    "sunset": (80, [(41, [69, 72, 76, 72]), (43, [71, 74, 79, 74]), (40, [67, 71, 76, 71]), (45, [69, 72, 76, 72])], "piano"),
}


def mood_of(line):
    if line.get("shot") == "search":
        return "night"
    return line.get("mood") or ("evil" if "monster" in line.get("on", []) else "day")


def pad(freqs, seconds, volume):
    t = np.arange(int(RATE * seconds)) / RATE
    swell = np.minimum(1, t / .7) * np.minimum(1, (seconds - t) / .7)
    return volume * swell * sum(np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.004 * t) for f in freqs)


def music(length, scenes):
    """scenes: [(시작, 끝, 분위기)]. 같은 분위기가 이어지면 음악도 끊지 않는다."""
    track, rng = np.zeros(int(length * RATE) + RATE * 3), np.random.default_rng(7)
    for start, end, mood in scenes:
        bpm, chords, style = MOODS[mood]
        part, step, t, i = np.zeros(int((end - start) * RATE) + RATE), 60 / bpm / 2, 0.0, 0
        while t < end - start:
            bass, tune = chords[i // 8 % 4]
            if style == "bounce":
                if i % 4 == 0:
                    put(part, t, note(hz(bass), .5, "bass", .2))
                if i % 8 not in (3, 6):
                    put(part, t, note(hz(tune[i % 4]), .35, volume=.09))
                if i % 2:
                    put(part, t, rng.normal(0, .02, 2200) * np.exp(-np.arange(2200) / 350))
            elif style == "sneak":  # 살금살금
                if i % 4 in (0, 3):
                    put(part, t, note(hz(bass), .4, "bass", .26))
                if i % 8 in (2, 4, 5):
                    put(part, t, note(hz(tune[i % 4]), .3, volume=.075))
                if i % 4 == 2:
                    put(part, t, rng.normal(0, .03, 1500) * np.exp(-np.arange(1500) / 200))
            else:  # 피아노와 현
                x = np.arange(int(RATE * 1.8)) / RATE
                f = hz(tune[i % 4])
                put(part, t, .085 * np.exp(-x * 2.4) * (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) * np.exp(-x * 3) + .15 * np.sin(6 * np.pi * f * x) * np.exp(-x * 6)))
                if i % 8 == 0:
                    put(part, t, pad([hz(bass + 12), hz(tune[0] - 12), hz(tune[1] - 12)], step * 8 + .5, .026))
                    put(part, t, note(hz(bass), 1.4, "bass", .1))
            i, t = i + 1, t + step
        size, edge = int((end - start) * RATE), int(.18 * RATE)
        part = part[: size + edge]
        part[-2 * edge:] *= np.linspace(1, 0, 2 * edge)
        put(track, start, part)
    return track


def effect(kind):
    t = np.arange(int(RATE * .5)) / RATE
    if kind == "drop":  # 쿵
        return .75 * np.sin(2 * np.pi * (45 * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 7)
    if kind == "boom":  # 정체가 드러날 때 낮게 울리는 소리
        t = np.arange(int(RATE * 2.2)) / RATE
        return .6 * np.sin(2 * np.pi * (38 * t + 5 * (1 - np.exp(-t * 6)))) * np.exp(-t * 1.6)
    if kind == "chest":  # 반짝이며 열리는 소리
        return sum(np.concatenate([np.zeros(int(RATE * .07 * k)), .07 * np.sin(2 * np.pi * f * t) * np.exp(-t * 8), np.zeros(int(RATE * .07 * (4 - k)))]) for k, f in enumerate((1046, 1318, 1568, 2093, 2637)))
    if kind == "spoon":  # 숟가락 다섯 개
        return sum(np.concatenate([np.zeros(int(RATE * .22 * k)), .09 * (np.sin(2 * np.pi * 2900 * t) + .6 * np.sin(2 * np.pi * 4370 * t)) * np.exp(-t * 24), np.zeros(int(RATE * .22 * (4 - k)))]) for k in range(5))
    if kind == "squeak":  # 새끼가 튀어나오는 소리
        t = np.arange(int(RATE * .14)) / RATE
        return .13 * np.sin(2 * np.pi * (900 * t + 3800 * t * t)) * np.sin(np.pi * t / .14)
    if kind in ("grow", "shrink"):  # 몸이 커지고 작아지는 소리
        slide = 620 * t if kind == "grow" else -420 * t
        return .17 * np.sin(2 * np.pi * ((300 if kind == "grow" else 620) + slide / 2) * t) * np.sin(np.pi * np.minimum(1, t / .5)) ** .5
    if kind == "tick":  # 글자가 바닥에 떨어지는 소리
        return .2 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 45)
    if kind == "jump":  # 뿅
        return .16 * np.sin(2 * np.pi * (380 * t + 700 * t * t)) * np.exp(-t * 7)
    if kind == "big":  # 딩
        return .13 * (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1975 * t)) * np.exp(-t * 9)
    return .1 * np.sin(2 * np.pi * (520 * t - 180 * t * t)) * np.exp(-t * 16)


def trim(voice, rate):
    voice = np.asarray(voice, dtype=float).reshape(-1)
    loud = np.flatnonzero(np.abs(voice) > .012 * max(1e-6, np.abs(voice).max()) + .003)
    if len(loud):
        voice = voice[max(0, loud[0] - rate // 40): loud[-1] + rate // 12]
    voice = np.interp(np.arange(int(len(voice) * RATE / rate)) / RATE, np.arange(len(voice)) / rate, voice)
    rms = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2)) if (np.abs(voice) > .01).any() else 1
    return voice * .15 / rms


def act_out(voice, role):
    """배역의 나이에 맞게 다듬는다. tremor는 어르신의 떨림, growl은 괴물의 거친 울림."""
    t = np.arange(len(voice)) / RATE
    if role.get("tremor"):
        depth = role["tremor"]
        wobble = np.arange(len(voice)) + depth * RATE * .0022 * np.sin(2 * np.pi * 5.2 * t)
        voice = np.interp(wobble, np.arange(len(voice)), voice) * (1 - .16 * depth * (.5 + .5 * np.sin(2 * np.pi * 4.7 * t + 1)))
    if role.get("growl"):
        low = np.interp(np.arange(len(voice)) * .994, np.arange(len(voice)), voice)
        voice = np.tanh((voice + .55 * low) * (1 + role["growl"] * np.sin(2 * np.pi * 47 * t)) * 3.2) / 4.2
    return voice


def smooth(values, window):
    """앞뒤 window만큼의 평균. 누적합으로 구해 긴 소리도 바로 끝난다."""
    pad_left = window // 2
    total = np.cumsum(np.concatenate([[0.0], np.pad(np.asarray(values, dtype=float), (pad_left, window - pad_left), "edge")]))
    return ((total[window:] - total[:-window]) / window)[: len(values)]


def echo(voice):
    """회상과 편지 목소리에 넣는 은은한 울림"""
    tail = int(RATE * .9)
    room = np.random.default_rng(3).normal(0, 1, tail) * np.exp(-np.arange(tail) / RATE * 6)
    room = np.convolve(room, np.ones(9) / 9, "same")
    size = len(voice) + tail
    wet = np.fft.irfft(np.fft.rfft(voice, size) * np.fft.rfft(room, size), size)
    wet *= .28 * np.abs(voice).max() / max(1e-6, np.abs(wet).max())
    wet[: len(voice)] += voice
    return wet


def load_tts():
    from supertonic import TTS
    try:
        tts = TTS(auto_download=True)
    except Exception as error:  # 제작사가 모델을 보관용 주소로 옮겼다. 원래 주소가 닫히면 그쪽에서 받는다.
        print("보관용 주소에서 음성 모델을 받습니다:", str(error)[:200])
        from huggingface_hub import snapshot_download
        from supertonic.config import get_model_cache_dir
        snapshot_download("supertone-oss-archive/supertonic-3", local_dir=str(get_model_cache_dir("supertonic-3")))
        tts = TTS(auto_download=True)
    return tts


def say(tts, text, role, speed=1):
    """pitch로 목소리 높이를 바꾸고, 그만큼 말 빠르기를 되돌려 원래 빠르기를 지킨다."""
    own, pitch = ROOT / "voices" / f"{role['voice']}.json", role.get("pitch", 1)
    style = tts.get_voice_style_from_path(str(own)) if own.exists() else tts.get_voice_style(voice_name=role["voice"])
    wav, _ = tts.synthesize(text, voice_style=style, total_steps=12, speed=role["speed"] * speed / pitch, lang="ko")
    return act_out(trim(wav, round(tts.sample_rate * pitch)), role)


def speak(lines, cast):
    tts, out = load_tts(), []
    for line in lines:
        voice = None if line.get("silent") else say(tts, line.get("say", line["text"]),  # say: 자막과 다르게 읽을 말 (0원 → 빵 원)
                    cast[line.get("voice_as", line["who"])], line.get("speed", 1))
        if line.get("silent"):
            voice = np.zeros(int(RATE * .05))
        out.append(echo(voice) if line.get("echo") else voice)
    return out


def main():
    episode = json.loads(Path(sys.argv[1]).read_text("utf-8"))
    cast = json.loads((ROOT / "cast.json").read_text("utf-8"))
    out = ROOT / "out" / episode["id"]
    out.mkdir(parents=True, exist_ok=True)
    lines = [*episode["lines"], episode["end"]]
    voices = None if "--silent" in sys.argv else speak(lines, cast)

    timing, start = [], 0.0
    for i, line in enumerate(lines):
        lead = .5 if line.get("act") == "drop" else .35 if line.get("fade") else .12
        length = len(voices[i]) / RATE if voices else len(line["text"]) * .115 + .3
        if line.get("silent"):
            length = .05
        gap = 1.9 if line.get("mute") and line["who"] != "narrator" else 0  # 소리 없는 말이 떨어질 틈
        dur = round(max(1.4, lead + length + .22 + gap + line.get("hold", 0)) + (1.8 if i == len(lines) - 1 else 0), 3)
        timing.append({"start": round(start, 3), "dur": dur, "lead": lead, "voice": round(length, 3)})
        start += dur
    scenes = []
    for t, line in zip(timing, lines):
        mood, end = mood_of(line), t["start"] + t["dur"]
        if scenes and scenes[-1][2] == mood:
            scenes[-1] = (scenes[-1][0], end, mood)
        else:
            scenes.append((t["start"], end, mood))

    talk, sfx, level = np.zeros(int(start * RATE) + RATE), np.zeros(int(start * RATE) + RATE), 1.0
    for i, (t, line) in enumerate(zip(timing, lines)):
        if voices:
            put(talk, t["start"] + t["lead"], voices[i])
        act = line.get("act")
        if line.get("shot") == "giant":
            put(sfx, t["start"], effect("boom"))
        if line.get("petact") == "pop":
            for k in range(min(5, line["pets"] // 2)):
                put(sfx, t["start"] + .3 + k * .16, effect("squeak"))
        if line.get("open"):
            put(sfx, t["start"] + .3, effect("chest"))
        if line.get("spoons"):
            put(sfx, t["start"] + .5, effect("spoon"))
        turn = t["start"] + t["dur"] * .45  # stage.js의 CHANGE와 같은 때
        if any(isinstance(v, list) for v in line.get("heads", {}).values()):  # 마을의 규칙이 움직이면 늘 같은 소리가 난다
            put(sfx, turn, effect("big"))
        if sizes := [v for v in line.get("size", {}).values() if isinstance(v, list)]:
            put(sfx, turn, effect("grow" if sizes[0][1] > sizes[0][0] else "shrink"))
        if line.get("mute"):  # 떨어진 글자가 바닥에 닿는 소리
            fall = (.9 if line["who"] == "narrator" else t["lead"] + t["voice"] + .12) + 1.3
            for k in range(min(4, len(line["mute"]["text"]))):
                put(sfx, t["start"] + fall + k * .09, effect("tick"))
        if line.get("reveal"):
            put(sfx, turn if line.get("view") else t["start"] + t["lead"] + t["voice"] + .2, effect("chest" if line.get("view") else "boom"))
        if (line.get("umbrella") or {}).get("gone"):
            put(sfx, turn, effect("jump"))
        if line.get("quiet"):  # 조용한 장면에는 장면 전환 소리를 넣지 않는다
            continue
        put(sfx, t["start"] + (.42 if act == "drop" else 0), effect(act if act in ("drop", "jump") else "cut"))
        if line.get("big"):
            put(sfx, t["start"] + .5, effect("big"))
    if voices:  # 말할 때는 음악을 줄인다
        window = RATE // 5
        busy = smooth(np.abs(talk) > .01, window)
        level = 1 - .62 * np.clip(busy * 1.6, 0, 1)
    back = music(start, scenes)
    soft = np.ones(len(back))
    for t, line in zip(timing, lines):
        if line.get("quiet"):
            soft[int(t["start"] * RATE): int((t["start"] + t["dur"]) * RATE)] = .45
    for t, line in zip(timing, lines):  # 거짓말이 나오는 동안은 음악까지 끊긴다
        if line.get("mute") and line["who"] != "narrator":
            soft[int((t["start"] + t["lead"] + t["voice"]) * RATE): int((t["start"] + t["dur"]) * RATE)] = 0
    back *= smooth(soft, RATE // (8 if any(l.get("mute") for l in lines) else 2))
    rain = np.zeros(len(back))
    for t, line in zip(timing, lines):
        if line.get("rain"):
            rain[int(t["start"] * RATE): int((t["start"] + t["dur"]) * RATE)] = 1
    if rain.any():
        back += smooth(np.random.default_rng(5).normal(0, .06, len(back)), 5) * smooth(rain, RATE // 3)
    mix = (talk + sfx * .8 + back[: len(talk)] * level)[: int(start * RATE)]
    fade = np.ones(len(mix))
    fade[-RATE:] = np.linspace(1, 0, RATE)
    mix = np.tanh(mix * 1.25) * fade
    mix *= .89 / np.abs(mix).max()
    with wave.open(str(out / "sound.wav"), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes((mix * 32767).astype("<i2").tobytes())
    (out / "timing.json").write_text(json.dumps(timing), "utf-8")
    print(f"{episode['id']} {start:.1f}초")


if __name__ == "__main__":
    main()
