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


def music(length, dark):
    """마림바 느낌의 밝은 반복 음악. dark 구간(세금 블록 등장)에서는 단조로 바뀐다."""
    track, step, i, t = np.zeros(int(length * RATE) + RATE), 60 / 126 / 2, 0, 0.0
    bright = [(48, [72, 76, 79, 76]), (45, [69, 72, 76, 72]), (41, [69, 72, 77, 72]), (43, [71, 74, 79, 74])]
    gloomy = [(45, [57, 60, 64, 60]), (45, [57, 60, 64, 60]), (41, [57, 60, 65, 60]), (40, [56, 59, 64, 59])]
    rng = np.random.default_rng(7)
    while t < length:
        bass, tune = (gloomy if any(a <= t < b for a, b in dark) else bright)[i // 8 % 4]
        if i % 4 == 0:
            put(track, t, note(hz(bass), .5, "bass", .2))
        if i % 8 not in (3, 6):
            put(track, t, note(hz(tune[i % 4]), .35, volume=.09))
        if i % 2:
            put(track, t, rng.normal(0, .02, 2200) * np.exp(-np.arange(2200) / 350))
        i, t = i + 1, t + step
    return track


def effect(kind):
    t = np.arange(int(RATE * .5)) / RATE
    if kind == "drop":  # 쿵
        return .75 * np.sin(2 * np.pi * (45 * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 7)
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


def speak(lines, cast):
    from supertonic import TTS
    try:
        tts = TTS(auto_download=True)
    except Exception as error:  # 제작사가 모델을 보관용 주소로 옮겼다. 원래 주소가 닫히면 그쪽에서 받는다.
        print("보관용 주소에서 음성 모델을 받습니다:", str(error)[:200])
        from huggingface_hub import snapshot_download
        from supertonic.config import get_model_cache_dir
        snapshot_download("supertone-oss-archive/supertonic-3", local_dir=str(get_model_cache_dir("supertonic-3")))
        tts = TTS(auto_download=True)
    out = []
    for line in lines:
        role = cast[line["who"]]
        wav, _ = tts.synthesize(line["text"], voice_style=tts.get_voice_style(voice_name=role["voice"]),
                                total_steps=12, speed=role["speed"], lang="ko")
        out.append(trim(wav, tts.sample_rate))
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
        lead = .5 if line.get("act") == "drop" else .12
        length = len(voices[i]) / RATE if voices else len(line["text"]) * .115 + .3
        dur = round(max(1.4, lead + length + .22) + (1.8 if i == len(lines) - 1 else 0), 3)
        timing.append({"start": round(start, 3), "dur": dur, "lead": lead})
        start += dur
    dark = [(t["start"], t["start"] + t["dur"]) for t, l in zip(timing, lines) if "monster" in l.get("on", [])]

    talk, sfx, level = np.zeros(int(start * RATE) + RATE), np.zeros(int(start * RATE) + RATE), 1.0
    for i, (t, line) in enumerate(zip(timing, lines)):
        if voices:
            put(talk, t["start"] + t["lead"], voices[i])
        act = line.get("act")
        put(sfx, t["start"] + (.42 if act == "drop" else 0), effect(act if act in ("drop", "jump") else "cut"))
        if line.get("big"):
            put(sfx, t["start"] + .5, effect("big"))
    if voices:  # 말할 때는 음악을 줄인다
        window = RATE // 5
        busy = np.convolve(np.abs(talk) > .01, np.ones(window) / window, "same")
        level = 1 - .62 * np.clip(busy * 1.6, 0, 1)
    back = music(start, dark)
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
