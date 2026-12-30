"""성우오디션부: 배역마다 후보 목소리로 같은 대사를 읽고, 누구인지 숨긴 채 AI에게 들려 나이와 성격을 맞혀 보게 한다.
python marketing/audition.py 결과폴더 (저장소 맨 위에서 실행)"""
import base64
import json
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import sound
from marketing.company.watch_desk import ask

LINES = {
    "narrator": "이 마을에서는, 거짓말을 하면 동전이 떨어진다. 그런데 할머니 발밑에만, 동전이 하나도 없었다.",
    "student": "할머니! 저 진짜 배 안 고파요. 이거 할머니 드세요!",
    "starter": "네? 이번 달 월급이 벌써 다 없어졌다고요? 말도 안 돼.",
    "family": "괜찮아, 아빠는 먹고 왔어. 우리 아기 많이 먹어.",
    "midlife": "내가 그 나이 땐 말이야, 돈보다 무서운 게 약속이었어.",
    "senior": "아이고, 우리 강아지 왔어? 할머니는 하나도 안 아파.",
    "monster": "돈 급하지? 내가 빌려줄게. 대신, 아주 비싸게.",
}
TRY = {
    "narrator": [("M3", 1), ("F3", 1), ("M5", 1), ("P03", 1)],
    "student": [("M2", 1), ("M4", 1), ("M4", 1.12), ("P19", 1.1), ("P25", 1.1), ("F4", 1.06), ("F2", 1.1)],
    "starter": [("F1", 1), ("F2", 1), ("F4", 1), ("P24", 1), ("P13", 1)],
    "family": [("M1", 1), ("M5", 1), ("P35", 1), ("P26", 1), ("P23", .97)],
    "midlife": [("M4", 1), ("M2", 1), ("M2", .92), ("P08", .94), ("P36", .95), ("P16", .95)],
    "senior": [("F5", 1), ("F5", .92, .8), ("P09", .95, .8), ("P20", .95, .8), ("F3", .9, .8), ("P09", 1.05, 1)],
    "monster": [("M5", 1), ("M2", .8, 0, .35), ("M3", .76, 0, .45), ("P16", .8, 0, .35)],
}


def pitch_of(voice):
    """말소리의 높이(Hz) 중앙값"""
    found, size = [], 2048
    for i in range(0, len(voice) - size, 1024):
        x = voice[i:i + size]
        if np.sqrt(np.mean(x * x)) < .05:
            continue
        x = x - x.mean()
        c = np.correlate(x, x, "full")[size - 1:]
        lo, hi = sound.RATE // 420, sound.RATE // 65
        k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > .45 * c[0]:
            found.append(sound.RATE / k)
    return round(float(np.median(found))) if found else 0


def main():
    out, cast, tts, clips = Path(sys.argv[1]), json.loads((sound.ROOT / "cast.json").read_text("utf-8")), sound.load_tts(), []
    out.mkdir(parents=True, exist_ok=True)
    for role, tries in TRY.items():
        for i, (voice, pitch, *rest) in enumerate(tries):
            tremor, growl = (rest + [0, 0])[:2]
            made = sound.say(tts, LINES[role], {**cast[role], "voice": voice, "pitch": pitch, "tremor": tremor, "growl": growl})
            name = f"{role}-{i}-{voice}-{pitch}"
            with wave.open(str(out / f"{name}.wav"), "wb") as f:
                f.setparams((1, 2, sound.RATE, 0, "NONE", ""))
                f.writeframes((np.clip(made * 1.6, -1, 1) * 32767).astype("<i2").tobytes())
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / f"{name}.wav"), "-b:a", "64k", str(out / f"{name}.mp3")], check=True)
            clips.append({"name": name, "hz": pitch_of(made), "seconds": round(len(made) / sound.RATE, 1), "heard": []})
    for turn in range(2):
        order = random.Random(turn).sample(clips, len(clips))
        for start in range(0, len(order), 13):
            part, parts = order[start:start + 13], []
            for n, clip in enumerate(part):
                parts += [{"text": f"소리 {n}"}, {"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode((out / f"{clip['name']}.mp3").read_bytes()).decode()}}]
            parts.append({"text": '각 소리를 대사 내용이 아니라 목소리만 듣고 판단하세요. 모두 다른 배우입니다. 소리마다 하나씩 JSON 배열로만 답하세요: [{"n":0,"gender":"남|여|괴물","age":나이 숫자,"feel":"성격과 느낌 짧게","natural":1-10,"clear":1-10,"emotion":1-10}]'})
            answer = ask(parts, .1)
            for row in answer.get("answer", []):
                if isinstance(row, dict) and 0 <= row.get("n", -1) < len(part):
                    part[row["n"]]["heard"].append(row)
            print("[오디션]", turn, start, answer.get("model") or answer["error"], flush=True)
    (out / "audition.json").write_text(json.dumps(clips, ensure_ascii=False, indent=1), "utf-8")
    for c in clips:
        print(c["name"], c["hz"], "Hz", [(h.get("gender"), h.get("age"), h.get("natural"), h.get("emotion"), h.get("feel")) for h in c["heard"]])


if __name__ == "__main__":
    main()
