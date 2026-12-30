"""관객팀과 평론팀, 자막 번역: 서로 다른 눈으로 완성본을 보게 한다. 실제 사람이 아니라 AI가 상상한 관객이므로 참고만 한다."""
import base64
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from company.watch_desk import ask

VIEWERS = {"첫 관객": "출근길 지하철에서 엄지로 넘기는 20대. 3초 안에 궁금하지 않으면 넘긴다. 경제에는 관심이 없다.",
           "부모 관객": "아이를 재우고 누워서 보는 40대. 가족 이야기에 약하지만 억지 눈물은 싫어한다.",
           "까다로운 관객": "숏폼 드라마를 하루 50편 보는 10대. 뻔한 반전과 설명하는 대사를 바로 알아챈다."}
CRITICS = {"화면 평론가": "촬영, 조명, 구도, 얼굴이 잘 보이는지, 글자가 겹치거나 잘리는지만 본다.",
           "연기 평론가": "입모양, 표정, 몸짓, 시선이 대사와 맞는지, 굳어 있는 인물이 있는지만 본다.",
           "편집 평론가": "첫 3초, 컷의 박자, 늘어지는 곳, 감정이 터질 때 머무는지, 소리와 그림이 맞는지만 본다."}
FORM = """영상을 끝까지 보고 듣고 답하세요. 보지 못한 것은 지어내지 말고, 점수를 후하게 주지 마세요. JSON으로만 답하세요:
{"score":1-10,"leave_at":"넘기고 싶어진 초, 없으면 null","best":"가장 좋았던 순간(초)","problems":[{"at":"초","what":"무엇이 왜","fix":"어떻게 고칠지"}]}. problems는 중요한 순서로 네 개까지."""


def screen(video):
    small = Path(video).with_suffix(".small.mp4")  # 한 번에 보낼 수 있는 크기(20MB) 안으로 줄인다
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", "scale=540:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "29", "-c:a", "aac", "-b:a", "96k", str(small)], check=True)
    clip = {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(small.read_bytes()).decode()}}
    small.unlink()
    seats = [(n, "당신은 이런 시청자입니다: " + d) for n, d in VIEWERS.items()] + [(n, "당신은 숏폼 심사위원입니다. " + d) for n, d in CRITICS.items()]
    with ThreadPoolExecutor(3) as pool:
        waiting = {pool.submit(ask, [clip, {"text": d + "\n" + FORM}], .4): n for n, d in seats}
        for done in as_completed(waiting):  # 한 명이 볼 때마다 넘겨 중간에 끊겨도 의견이 남게 한다
            yield waiting[done], done.result()


def translate(lines, language):
    """자막 번역. 줄 수나 숫자가 달라지면 쓰지 않는다."""
    texts = [l["text"] for l in lines]
    found = ask([{"text": f"다음은 한국어 짧은 이야기의 자막입니다. {language}로 자연스럽고 짧게 옮기세요. 사람 이름은 소리대로, 숫자는 아라비아 숫자로 쓰세요. 같은 개수의 문자열 배열 JSON으로만 답하세요.\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(texts))}], .2).get("answer")
    if not isinstance(found, list) or len(found) != len(texts) or not all(isinstance(t, str) and t.strip() for t in found):
        return None
    if any(re.findall(r"\d+", a) != re.findall(r"\d+", b) for a, b in zip(texts, found) if re.search(r"\d", a)):
        return None
    return found
