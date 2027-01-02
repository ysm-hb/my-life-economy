"""음향팀: 대사를 읽고, 곡을 쓰고, 효과음과 현장음을 맞춰 out/<id>/timing.json과 sound.wav를 만든다.
성우부는 이 파일, 작곡팀은 audio/score.py, 효과음팀은 audio/foley.py, 현장음팀은 audio/ambience.py, 믹싱팀은 audio/mixer.py
python sound.py episodes/001-lunch-tax.json [--silent | --remix]
--silent는 목소리 없이, --remix는 만들어 둔 목소리(voices.npz)로 소리만 다시 섞는다."""
import json
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from audio import ambience, foley, lips, mixer, score  # noqa: E402

RATE = 44100
MUSIC, SFX = .5, 1.0  # 목소리를 1로 볼 때 음악과 효과음의 크기
ROOT = Path(__file__).parent


def cast_of(episode):
    """채널마다 배우가 다르다"""
    cast = json.loads((ROOT / ("cast-cinema.json" if episode.get("channel") == "cinema" else "cast.json")).read_text("utf-8"))
    return {k: {**v, "lang": episode.get("lang", "ko")} if isinstance(v, dict) else v for k, v in cast.items()}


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
    wav, _ = tts.synthesize(text, voice_style=style, total_steps=12, speed=role["speed"] * speed / pitch, lang=role.get("lang", "ko"))
    return act_out(trim(wav, round(tts.sample_rate * pitch)), role)


def role_of(line, cast):
    """말하는 배우. pitch를 적은 줄은 나이에 맞춰 목소리 높이를 바꾼다"""
    role = cast[line.get("voice_as", line["who"])]
    return {**role, "pitch": role.get("pitch", 1) * line.get("pitch", 1)}


def speak(lines, cast):
    tts, out = load_tts(), []
    for line in lines:  # say: 자막과 다르게 읽을 말 (0원 → 빵 원)
        out.append(np.zeros(int(RATE * .05)) if line.get("silent") else
                   say(tts, line.get("say", line["text"]), role_of(line, cast), line.get("speed", 1)))
    return out


def mood_of(line):
    if line.get("bed"):
        return line["bed"]
    if line.get("shot") == "search":
        return "night"
    return line.get("mood") or ("evil" if "monster" in line.get("on", []) else "day")


def plan(lines, voices):
    """대사마다 시작과 길이를 정한다. 영상도 이 시간표를 따른다."""
    timing, start = [], 0.0
    for i, line in enumerate(lines):
        lead = .5 if line.get("act") == "drop" or line.get("shot") == "giant" or line.get("after") else .35 if line.get("fade") else .12
        length = .05 if line.get("silent") else len(voices[i]) / RATE if voices else len(line["text"]) * .115 + .3
        gap = 1.9 if line.get("mute") and line["who"] != "narrator" else 0  # 소리 없는 말이 떨어질 틈
        dur = round(max(1.4, line.get("until", 0), lead + length + .22 + gap + line.get("hold", 0)) + (line.get("tail", 1.8) if i == len(lines) - 1 else 0), 3)
        timing.append({"start": round(start, 3), "dur": dur, "lead": lead, "voice": round(length, 3)})
        start += dur
    return timing, start


def scenes_of(lines, timing):
    scenes = []
    for t, line in zip(timing, lines):
        mood, end = mood_of(line), t["start"] + t["dur"]
        if scenes and scenes[-1][2] == mood:
            scenes[-1] = (scenes[-1][0], end, mood)
        else:
            scenes.append((t["start"], end, mood))
    return scenes


def rests(lines, timing):
    """음악이 멎는 곳. 큰일이 드러나기 바로 앞의 고요가 그 순간을 키운다."""
    out = []
    for t, line in zip(timing, lines):
        said, end = t["start"] + t["lead"] + t["voice"], t["start"] + t["dur"]
        if line.get("mute") and line["who"] != "narrator":  # 거짓말이 나오는 동안은 음악까지 끊긴다
            out.append((said, end))
        elif line.get("reveal") and not line.get("view"):
            out.append((said - .3, end if line.get("quiet") else said + .2))
        if line.get("shot") == "giant":
            out.append((t["start"] - .45, t["start"] + .05))
    return out


def in_room(sfx, lines, timing):
    """효과음에도 그 장소의 울림을 입힌다. 마른 소리는 그림과 따로 논다."""
    out = sfx.copy()
    for t, line in zip(timing, lines):
        a, b = int(t["start"] * RATE), int((t["start"] + t["dur"]) * RATE)
        tail = mixer.wet(sfx[a:b], "hallway" if line.get("set") == "hall" else line.get("set") or "home") * {"home": .4, "bank": .3, "cellar": .4, "hall": .25}.get(line.get("set"), .22)
        end = min(len(out), a + len(tail))
        out[a:end] += tail[: end - a]
    return out


def stage_voice(voices, lines, timing, length):
    """대사를 시간표에 놓고, 그 장소의 울림을 입힌다"""
    size = int(length * RATE) + RATE * 6
    dry, wet = np.zeros((size, 2)), np.zeros((size, 2))
    for voice, line, t in zip(voices, lines, timing):
        if line.get("silent"):
            continue
        monster = line["who"] == "monster"
        voice = mixer.polish(voice, monster) * mixer.db({"shock": 2.5, "run": 1, "jump": 1, "stun": -1}.get(line.get("act"), 0) - (3 if line.get("quiet") else 0) + (2 if line.get("loud") else 0))
        on, who = line.get("on", []), line["who"]
        pan = 0 if who == "narrator" or len(on) < 2 or who not in on else -.12 if on.index(who) == 0 else .12
        both = np.stack([voice * (1 - max(0, pan)), voice * (1 + min(0, pan))], 1)
        name, much = ("memory", .5) if line.get("echo") else ("hall", .17) if monster else ("home", .1) if who == "narrator" else ("hallway" if line.get("set") == "hall" else line.get("set") or "home", .3 if line.get("set") == "cellar" else .16)
        at = int((t["start"] + t["lead"]) * RATE)
        dry[at:at + len(both)] += both
        tail = mixer.wet(both, name) * much
        wet[at:at + len(tail)] += tail[: max(0, size - at)]
    return dry, wet


def main():
    episode = json.loads(Path(sys.argv[1]).read_text("utf-8"))
    cast = cast_of(episode)
    out = ROOT / "out" / episode["id"]
    out.mkdir(parents=True, exist_ok=True)
    lines = [*episode["lines"], {**episode["end"], "after": episode.get("look") == "film"}]
    if episode.get("format") == "sheet":  # 한 장 표: 줄이 다 채워진 뒤에 답을 말하고, 여운 없이 처음으로 돌아간다
        n = len(episode["sheet"]["rows"])
        guess = episode["sheet"]["hot"] if episode["sheet"].get("guess") else None  # 맞혀 보는 표: 답하기 전에 생각할 틈을 둔다
        lines[0] = {**lines[0], "sheet": n, "guess": guess, "until": .9 + n * min(.42, 3.4 / n) + (.5 if guess is None else 1.3)}
        lines[1] = {**lines[1], "after": False, "tail": 1.6}
    elif episode.get("next"):  # 이어지는 이야기는 "2편에서 계속"이 뜰 틈을 둔다
        lines[-2] = {**lines[-2], "hold": lines[-2].get("hold", 0) + 1.8}  # 말이 끝난 뒤에 어두워지게 (stage.js의 1.3 + .5)
    if "--remix" in sys.argv:
        with np.load(out / "voices.npz") as saved:
            voices = [saved[f"v{i}"] / 32767 for i in range(len(lines))]
    else:
        voices = None if "--silent" in sys.argv else speak(lines, cast)
        if voices:
            np.savez_compressed(out / "voices.npz", **{f"v{i}": (np.clip(v, -1, 1) * 32767).astype("<i2") for i, v in enumerate(voices)})
    timing, length = plan(lines, voices)
    if "--remix" in sys.argv and (out / "timing.json").exists():  # 이미 그린 영상과 어긋나지 않게
        timing = json.loads((out / "timing.json").read_text("utf-8"))
        length = timing[-1]["start"] + timing[-1]["dur"]
        for t, line, voice in zip(timing, lines, voices):  # 다시 녹음한 대사는 길이가 조금 다르다
            t["voice"] = t["voice"] if line.get("silent") else round(len(voice) / RATE, 3)
    scenes = scenes_of(lines, timing)
    quiet = [(t["start"], t["start"] + t["dur"]) for t, line in zip(timing, lines) if line.get("quiet")]

    music = score.compose(length, scenes, quiet, rests(lines, timing))
    music = music + mixer.wet(music, "hall")[: len(music)] * .42
    sfx = foley.make(length, lines, timing, scenes)
    air = ambience.make(length, lines, timing)
    dry, wet = stage_voice(voices, lines, timing, length) if voices else (np.zeros_like(music), np.zeros_like(music))
    spans = [(t["start"] + t["lead"], t["start"] + t["lead"] + t["voice"]) for t, line in zip(timing, lines) if voices and not line.get("silent")]
    parts = {"목소리": dry * 1.15, "음악": music * MUSIC, "효과음": in_room(sfx, lines, timing) * SFX, "현장음": air}
    mix = mixer.blend(parts["목소리"], wet, parts["효과음"], parts["음악"], parts["현장음"], spans)
    mix = mix[: int(length * RATE)]
    fade = np.ones(len(mix))
    out_len = RATE // 4 if episode.get("format") == "sheet" else RATE
    fade[-out_len:] = np.linspace(1, 0, out_len) ** 1.5
    mix = mixer.master(mix * fade[:, None])
    with wave.open(str(out / "sound.wav"), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes((mix * 32767).astype("<i2").tobytes())
    for t, line, voice in zip(timing, lines, voices or []):  # 입모양과 몸짓이 목소리를 따른다
        t.update(mouth=lips.mouth(line.get("say", line["text"]), voice), beats=lips.beats(voice))
    (out / "timing.json").write_text(json.dumps(timing), "utf-8")
    print(f"{episode['id']} {length:.1f}초, 크기 {mixer.loudness(mix):.1f} LUFS, 가장 큰 순간 {mixer.true_peak(mix):.1f} dBTP")
    if "--stems" in sys.argv:
        import soundfile
        for name, part in parts.items():
            soundfile.write(str(out / f"{name}.wav"), part[: int(length * RATE)], RATE)
            print(name, round(mixer.loudness(part + 1e-9), 1))


if __name__ == "__main__":
    main()
