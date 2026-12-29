"""4부서 - 준법감시부: 승인한 출처만 쓰게 하고, 기관의 저작권 정책이 바뀌면 그 출처를 멈춘다."""
import html
import re
from datetime import date

from .checks import BANNED
from .common import STATE, read_json, today, write_json

LICENSE = "공공누리 제1유형"
# 사람이 저작권 정책을 읽고 승인한 출처. 여기에 없으면 수집도 발행도 하지 않는다.
APPROVED = {
    "재정경제부": {
        "site": "https://www.mofe.go.kr",
        "policy": "https://www.mofe.go.kr/mn/siteguide/drmp.do?menuNo=2030000",
        "must_say": ["제24조의2", "자유이용", "제1유형", "출처"],
        "reviewed": "2026-12-29",
    },
}
GRACE_DAYS = 30
COPY_LIMIT = 40
PERSONAL = [r"\d{2,3}-\d{3,4}-\d{4}", r"[\w.+-]+@[\w-]+\.[\w.]+", r"\d{6}-[1-4]\d{6}"]


def allowed_sources(fetch):
    """정책 페이지를 열어 핵심 문구가 그대로인지 본다. 접속이 안 되면 마지막 확인 후 30일까지만 허용한다."""
    seen = read_json(STATE / "policy.json", {})
    allowed = []
    for org, rule in APPROVED.items():
        try:
            page = fetch(rule["policy"]).decode("utf-8", "replace")
            page = re.sub(r"(?s)<(script|style).*?</\1>", "", page)
            page = html.unescape(re.sub(r"<[^>]+>", " ", page))
            missing = [word for word in rule["must_say"] if word not in page]
            if missing:
                print(f"[준법감시부] {org} 중지: 저작권 정책에서 {', '.join(missing)} 문구가 사라졌습니다. 사람이 확인해야 합니다.")
                continue
            seen[org] = today()
            allowed.append(org)
        except OSError:
            last = seen.get(org, rule["reviewed"])
            days = (date.fromisoformat(today()) - date.fromisoformat(last)).days
            if days <= GRACE_DAYS:
                print(f"[준법감시부] {org}: 정책 페이지에 접속하지 못해 {last} 확인 결과를 씁니다.")
                allowed.append(org)
            else:
                print(f"[준법감시부] {org} 중지: {days}일 동안 정책을 확인하지 못했습니다.")
    write_json(STATE / "policy.json", seen)
    return allowed


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def audit(story, source):
    problems = []
    rule = APPROVED.get(source.get("org"))
    if not rule or not str(source.get("url", "")).startswith(rule["site"] + "/"):
        problems.append("승인하지 않은 출처입니다")
    if source.get("license") != LICENSE:
        problems.append("이용허락이 확인되지 않은 자료입니다")
    if not source.get("title") or not source.get("date"):
        problems.append("출처 표시에 필요한 제목이나 날짜가 없습니다")
    original = re.sub(r"\s", "", source.get("text", ""))
    for text in _strings(story):
        for pattern in PERSONAL:
            if re.search(pattern, text):
                problems.append("연락처나 개인정보가 들어 있습니다")
        flat = re.sub(r"\s", "", text)
        for i in range(len(flat) - COPY_LIMIT + 1):
            if flat[i:i + COPY_LIMIT] in original:
                problems.append(f"원문을 그대로 옮겼습니다: {flat[i:i + 25]}")
                break
    for quiz in story.get("quizzes", []):
        for pattern in BANNED:
            if re.search(pattern, quiz["question"]):
                problems.append("퀴즈 질문에 쓸 수 없는 표현이 있습니다")
    return list(dict.fromkeys(problems))
