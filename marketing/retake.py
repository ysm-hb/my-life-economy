"""성우팀 재녹음 담당: 받아쓰기 AI가 잘 못 알아들은 대사만 여러 번 다시 읽히고, 가장 또렷한 것을 고른다.
python retake.py episodes/012-blind2.json [--fit]
--fit은 이미 그린 영상의 시간표를 넘지 않는 녹음만 고른다. 끝나면 sound.py --remix로 다시 섞는다."""
import difflib
import json
import sys
from pathlib import Path

import numpy as np

from listen import plain
from sound import RATE, ROOT, load_tts, say

GOOD = .85
TRIES = ((.92, 0), (.92, 1), (.84, 0), (.84, 1), (1, 1), (1, 2), (.92, 2), (.78, 0))  # (빠르기, 읽는 법)


def readings(text):
    """같은 말을 조금씩 다르게 끊어 읽힌다"""
    return [text, text.replace(",", ""), text.replace(",", ".").replace("!", ".")]


def clear(model, voice, line):
    clip = np.pad(np.interp(np.arange(0, len(voice) / RATE, 1 / 16000), np.arange(len(voice)) / RATE, voice), 4800).astype("float32")
    heard = "".join(s.text for s in model.transcribe(clip, language="ko", beam_size=5)[0]).strip()
    return max(difflib.SequenceMatcher(None, plain(said), plain(heard)).ratio() for said in (line["text"], line.get("say", line["text"]))), heard


def pick(model, tts, line, role, voice, room):
    """지금 녹음과 다시 읽은 것 가운데 가장 또렷한 것. room은 넘으면 안 되는 길이(초)."""
    best, heard = clear(model, voice, line)
    first = best
    for speed, how in TRIES if best < GOOD - .1 else ():
        new = say(tts(), readings(line.get("say", line["text"]))[how], role, line.get("speed", 1) * speed)
        if len(new) / RATE > room:
            continue
        score, words = clear(model, new, line)
        if score > best:
            best, heard, voice = score, words, new
        if best >= GOOD:
            break
    return voice, first, best, heard


def main():
    from faster_whisper import WhisperModel
    episode, cast = json.loads(Path(sys.argv[1]).read_text("utf-8")), json.loads((ROOT / "cast.json").read_text("utf-8"))
    out, lines, made = ROOT / "out" / episode["id"], [*episode["lines"], episode["end"]], []
    timing = json.loads((out / "timing.json").read_text("utf-8")) if "--fit" in sys.argv else None
    with np.load(out / "voices.npz") as saved:
        voices = [saved[f"v{i}"] / 32767 for i in range(len(lines))]
    model = WhisperModel("medium", compute_type="int8")

    def tts():
        if not made:
            made.append(load_tts())
        return made[0]

    for i, line in enumerate(lines):
        if line.get("silent"):
            continue
        room = timing[i]["dur"] - timing[i]["lead"] - .08 if timing else 99
        voices[i], first, best, heard = pick(model, tts, line, cast[line.get("voice_as", line["who"])], voices[i], room)
        if best > first:
            print(f"[재녹음] {first:.2f} → {best:.2f} {line['text']} / 들림: {heard}")
        elif best < GOOD - .1:
            print(f"[재녹음] {best:.2f} 더 나은 녹음이 없음: {line['text']} / 들림: {heard}")
    np.savez_compressed(out / "voices.npz", **{f"v{i}": (np.clip(v, -1, 1) * 32767).astype("<i2") for i, v in enumerate(voices)})


if __name__ == "__main__":
    main()
