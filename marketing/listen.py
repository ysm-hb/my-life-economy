"""음성 검수: 만든 목소리를 받아쓰기 AI로 다시 글로 옮겨 대본과 비교한다. 많이 다르면 멈춘다."""
import difflib
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent


NUMBERS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five"}


def plain(text):
    """띄어쓰기, 부호, 대소문자, 영어 숫자 표기 차이는 틀린 발음으로 보지 않는다"""
    if not re.search("[가-힣]", text):
        text = re.sub(r"\b[1-5]\b", lambda m: NUMBERS[m.group()], text)
    return re.sub(r"[^0-9A-Za-z가-힣]", "", text).lower()


def hear(model, wav, timing, lang="ko"):
    """완성된 소리에서 대사마다 들린 말을 받아 적는다"""
    with wave.open(str(wav)) as f:
        rate, sound = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, f.getnchannels()).mean(1) / 32768
    for t in timing:
        clip = sound[int(t["start"] * rate): int((t["start"] + max(t["dur"], t["lead"] + t["voice"] + .1)) * rate)]
        clip = np.interp(np.arange(0, len(clip) / rate, 1 / 16000), np.arange(len(clip)) / rate, clip).astype("float32")
        yield "".join(s.text for s in model.transcribe(clip, language=lang, beam_size=5)[0]).strip()


def main():
    from faster_whisper import WhisperModel
    episode = json.loads(Path(sys.argv[1]).read_text("utf-8"))
    out = ROOT / "out" / episode["id"]
    timing = json.loads((out / "timing.json").read_text("utf-8"))
    model, bad = WhisperModel("medium", compute_type="int8"), 0
    said_lines = [(line, t) for line, t in zip([*episode["lines"], episode["end"]], timing) if not line.get("silent")]  # 일부러 소리를 뺀 대사는 건너뛴다
    for (line, _), heard in zip(said_lines, hear(model, out / "sound.wav", [t for _, t in said_lines], episode.get("lang", "ko"))):
        score = max(difflib.SequenceMatcher(None, plain(said), plain(heard)).ratio() for said in (line["text"], line.get("say", line["text"])))
        bad += score < .6
        print(f"[발음] {score:.2f} 대본: {line['text']} / 들림: {heard}")
    if bad > 2:
        print(f"대본과 다르게 들리는 대사가 {bad}개입니다.")
        sys.exit(3)  # 3은 검사 결과가 나쁘다는 뜻. 도구를 못 받은 오류와 구분한다


if __name__ == "__main__":
    main()
