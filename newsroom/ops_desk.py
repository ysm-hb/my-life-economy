"""5부서 - 운영관리부: 자료 창고를 관리하고, 접속이 끊겨도 모은 만큼 이어 가며, 매 실행을 기록한다."""
from datetime import datetime, timedelta

from . import legal_desk, sources
from .common import KST, SITE_DATA, STATE, read_json, write_json, today

INBOX = "inbox.json"


def already_done():
    index = read_json(SITE_DATA / "index.json", {"editions": []})
    return any(e["date"] == today() for e in index["editions"])


def gather(used):
    """이번에 받은 자료를 창고에 더한 뒤, 아직 쓰지 않은 자료를 새것부터 돌려준다."""
    box = read_json(STATE / INBOX, {"items": [], "rejected": {}})
    limit = (datetime.now(KST) - timedelta(days=sources.DAYS)).strftime("%Y-%m-%d")
    box["items"] = [i for i in box["items"] if i["date"] >= limit]
    box["rejected"] = {u: d for u, d in box["rejected"].items() if d >= limit}
    allowed = legal_desk.allowed_sources(sources.fetch)
    if not allowed:
        raise RuntimeError("준법감시부가 허용한 출처가 없습니다.")
    known = set(used) | {i["url"] for i in box["items"]} | set(box["rejected"])
    trouble = None
    try:
        found, rejected = sources.collect(known, allowed)
        box["items"] += found
        box["rejected"].update(rejected)
    except RuntimeError as error:
        trouble = error
    write_json(STATE / INBOX, box)
    ready = sorted((i for i in box["items"] if i["url"] not in used and i["org"] in allowed),
                   key=lambda i: i["date"], reverse=True)
    if trouble and not ready:
        raise trouble
    if trouble:
        print(f"[운영관리부] {trouble} 창고에 있는 {len(ready)}건으로 진행합니다.")
    return ready


def record(result, detail=""):
    log = read_json(STATE / "status.json", {"runs": []})
    log["runs"] = [{"at": datetime.now(KST).isoformat(timespec="minutes"), "result": result, "detail": detail}] + log["runs"][:29]
    write_json(STATE / "status.json", log)
