"""영상관람부: Gemini의 공식 기능으로 공개 유튜브 영상을 주소만 주고 끝까지 보고 듣게 한다(무료 한도 안). 영상은 내려받지 않는다.
python -m marketing.company.watch_desk 결과.json 영상주소ID... [우리영상.mp4]"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
MODELS = ["gemini-flash-latest", "gemini-3.5-flash", "gemini-flash-lite-latest", "gemini-3.1-flash-lite"]
ASK = """당신은 냉정한 숏폼 연출 분석가입니다. 이 영상을 처음부터 끝까지 화면과 소리로 보고 한국어로 분석하세요. 보거나 듣지 못한 것은 지어내지 말고 '확인 못 함'이라고 쓰세요. 대사는 그대로 옮기지 말고 내용만 요약하세요.
JSON으로만 답하세요: {"hook":"첫 3초의 화면과 소리, 궁금증","beats":[{"at":"0:00","what":"화면, 사건, 감정"}],"rule":"세계의 규칙과 그 규칙이 쓰이는 방식","cause":"사건들이 원인과 결과로 이어지는 방식, 억지스러운 곳","twist":"반전과 앞에 깔아 둔 단서","ending":"마지막 그림과 감정","look":"캐릭터 생김새와 비율, 재질과 질감, 조명 색과 방향, 배경 물건의 밀도, 피사계 심도, 어떤 방식(3D 렌더, 게임 엔진, AI 생성 영상, 실사 등)으로 만든 것으로 보이는지와 그 근거","camera":"장면 전환 횟수(대략), 구도, 움직임","acting":"표정과 몸짓, 물건 쓰임","voices":"등장인물마다 목소리의 나이, 높이, 말투, 감정과 그림에 어울리는지","sound":"음악과 효과음","strong":["보게 만드는 점"],"weak":["지루하거나 납득이 안 되는 점"],"scores":{"hook":1-10,"story":1-10,"emotion":1-10,"voice":1-10,"visual":1-10},"fix":["가장 효과가 클 수정 세 가지"]}"""


def ask(parts, temperature=.3):
    body = json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"}}).encode()
    problems = []
    for wait in (25, 65, 0):
        for model in MODELS:
            request = urllib.request.Request(API.format(model), data=body, headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"].strip()})
            try:
                with urllib.request.urlopen(request, timeout=150) as response:
                    result = json.load(response)
                text = "".join(p.get("text", "") for p in result["candidates"][0]["content"]["parts"] if not p.get("thought"))
                return {"model": model, "tokens": result.get("usageMetadata", {}).get("promptTokenCount"), "answer": json.loads(text)}
            except urllib.error.HTTPError as error:
                problems.append(f"{model} {error.code}")
            except (KeyError, IndexError, ValueError, OSError) as error:
                problems.append(f"{model} {type(error).__name__}")
        time.sleep(wait)
    return {"error": problems}


def watch(target):
    if target.endswith(".mp4"):
        part = {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(Path(target).read_bytes()).decode()}}
    else:
        part = {"fileData": {"fileUri": f"https://www.youtube.com/watch?v={target}"}}
    found = {"target": target, **ask([part, {"text": ASK}])}
    print("[영상관람부]", target, found.get("model") or found["error"], found.get("tokens"), flush=True)
    return found


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        Path(sys.argv[1]).write_text(json.dumps(list(pool.map(watch, sys.argv[2:])), ensure_ascii=False), "utf-8")
