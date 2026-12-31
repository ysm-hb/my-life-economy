"""성우팀 재녹음 담당: 받아쓰기 AI가 잘 못 알아들은 대사만 여러 번 다시 읽히고, 가장 또렷한 것을 고른다.
python retake.py episodes/012-blind2.json [--fit]
--fit은 이미 그린 영상의 시간표에 들어가는 녹음만 고른다. 소리도 다시 섞어 둔다."""
import difflib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from listen import hear, plain
from sound import RATE, ROOT, cast_of, load_tts, role_of, say

POOR, GOOD = .75, .88
TRIES = ((.92, 0), (.86, 1), (.8, 0), (1, 2), (.92, 2), (.86, 0))  # (빠르기, 읽는 법)


def readings(text):
    """같은 말을 조금씩 다르게 끊어 읽힌다"""
    return [text, text.replace(",", ""), text.replace(",", ".").replace("!", ".")]


def score(line, heard):
    return max(difflib.SequenceMatcher(None, plain(said), plain(heard)).ratio() for said in (line["text"], line.get("say", line["text"])))


def rooms(timing):
    """그림이 이미 있을 때 대사마다 쓸 수 있는 길이. 다음 사람이 말을 꺼내기 전까지다."""
    return [t["dur"] - t["lead"] + (timing[i + 1]["lead"] - .08 if i + 1 < len(timing) else -.3) for i, t in enumerate(timing)]


def improve(lines, voices, listen, read, room=None):
    """음악과 효과음까지 섞은 소리에서 안 들리는 대사를 찾아 다시 읽히고, 가장 잘 들린 녹음을 남긴다.
    listen(voices, 줄 번호들) → {번호: 들린 말}, read(번호, 글, 빠르기) → 목소리"""
    heard = listen(voices, [i for i, line in enumerate(lines) if not line.get("silent")])
    first = {i: score(lines[i], words) for i, words in heard.items()}
    best = {i: (points, voices[i], heard[i]) for i, points in first.items() if points < POOR}
    for speed, how in TRIES:
        now = list(voices)
        for i in [i for i, (points, *_) in best.items() if points < GOOD]:
            line = lines[i]
            new = read(i, readings(line.get("say", line["text"]))[how], line.get("speed", 1) * speed)
            if room is None or len(new) / RATE <= room[i]:
                now[i] = new
        tried = [i for i in best if now[i] is not voices[i]]
        if not tried:
            continue
        for i, words in listen(now, tried).items():
            if score(lines[i], words) > best[i][0]:
                best[i] = (score(lines[i], words), now[i], words)
    for i, (points, voice, words) in best.items():
        voices[i] = voice
        print(f"[재녹음] {first[i]:.2f} → {points:.2f} {lines[i]['text']} / 들림: {words}")
    return voices


def main():
    from faster_whisper import WhisperModel
    script, fit = Path(sys.argv[1]), "--fit" in sys.argv
    episode, cast = json.loads(script.read_text("utf-8")), None
    cast = cast_of(episode)
    out, lines, made = ROOT / "out" / episode["id"], [*episode["lines"], episode["end"]], []
    with np.load(out / "voices.npz") as saved:
        voices = [saved[f"v{i}"] / 32767 for i in range(len(lines))]
    room = rooms(json.loads((out / "timing.json").read_text("utf-8"))) if fit else None
    model = WhisperModel("medium", compute_type="int8")

    def mix(takes):
        np.savez_compressed(out / "voices.npz", **{f"v{i}": (np.clip(v, -1, 1) * 32767).astype("<i2") for i, v in enumerate(takes)})
        if not fit:  # 아직 그림이 없으면 시간표도 새로 짠다
            (out / "timing.json").unlink(missing_ok=True)
        subprocess.run([sys.executable, str(ROOT / "sound.py"), str(script), "--remix"], check=True, stdout=subprocess.DEVNULL)

    def listen(takes, which):
        mix(takes)
        timing = json.loads((out / "timing.json").read_text("utf-8"))
        return dict(zip(which, hear(model, out / "sound.wav", [timing[i] for i in which], episode.get("lang", "ko"))))

    def read(i, text, speed):
        if not made:
            made.append(load_tts())
        return say(made[0], text, role_of(lines[i], cast), speed)

    mix(improve(lines, voices, listen, read, room))


if __name__ == "__main__":
    main()
