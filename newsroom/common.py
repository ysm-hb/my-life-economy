"""두 부서가 함께 쓰는 도구: 설정, 파일, Gemini 호출."""
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DATA = ROOT / "site" / "data"
BRIEFS = ROOT / "briefs"
STATE = ROOT / "state"
PROMPTS = Path(__file__).resolve().parent / "prompts"
KST = timezone(timedelta(hours=9))
API = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"

# latest 별칭은 모델 세대가 바뀌어도 고칠 필요가 없다. 붐비면 다음 모델로 넘어가고, 한도가 큰 lite를 끝에 둔다.
MODELS = [m.strip() for m in os.environ.get(
    "GEMINI_MODELS", "gemini-flash-latest,gemini-3.5-flash,gemini-flash-lite-latest,gemini-3.1-flash-lite,gemini-2.5-flash").split(",") if m.strip()]


def today():
    return datetime.now(KST).strftime("%Y-%m-%d")


def read_json(path, default=None):
    path = Path(path)
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", "utf-8")


def prompt(name, **values):
    text = (PROMPTS / f"{name}.md").read_text("utf-8")
    for key, value in values.items():
        if not isinstance(value, str):
            value = json.dumps(value, ensure_ascii=False, indent=2)
        text = text.replace(f"<<{key}>>", value)
    return text


def parse_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    return json.loads(text)


def ask_gemini(text):
    """무료 한도 안에서만 쓴다. 붐비거나 한도를 넘은 모델은 뒤로 미루고, 모두 막히면 멈춘다."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY가 없습니다. README의 '처음 한 번만' 항목을 보세요.")
    problems = []
    for wait in (30, 90, 0):  # 붐비는 시간은 잠깐일 때가 많아 간격을 늘려 다시 묻는다.
        for model in list(MODELS):
            body = json.dumps({
                "model": model, "temperature": 0.4, "reasoning_effort": "low",
                "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": text}],
            }).encode()
            request = urllib.request.Request(
                API, data=body, method="POST",
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    result = json.load(response)
                return parse_json(result["choices"][0]["message"]["content"])
            except urllib.error.HTTPError as error:
                problems.append(f"{model}: HTTP {error.code}")
            except (KeyError, IndexError, TypeError, AttributeError, ValueError, OSError) as error:
                problems.append(f"{model}: {type(error).__name__}")
            print(f"[AI] {problems[-1]}, 다음 모델로 넘어갑니다.")
            MODELS.remove(model)
            MODELS.append(model)
        time.sleep(wait)
    raise RuntimeError("Gemini 호출 실패 - " + ", ".join(problems))
