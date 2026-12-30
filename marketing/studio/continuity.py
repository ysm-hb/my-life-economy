"""연출팀 스크립터: 컷과 컷 사이에 물건, 숫자, 날씨, 사람이 어긋나는 곳을 찾는다."""
import re

VISIBLE_ELSEWHERE = {"chest", "letter", "pets", "dry", "board", "giant", "search"}


def last(value):
    return value[-1] if isinstance(value, list) else value


def first(value):
    return value[0] if isinstance(value, list) else value


def check(ep):
    notes, heads, before = [], {}, None
    for i, line in enumerate(ep["lines"]):
        at, on = f"{i + 1}번째 대사", line.get("on", [])
        for who, value in (line.get("heads") or {}).items():
            if who in heads and first(value) != heads[who]:
                notes.append(f"{at}: 머리 위 숫자가 {heads[who]}에서 {first(value)}(으)로 까닭 없이 바뀝니다")
            heads[who] = last(value)
        if not line.get("offscreen") and line["who"] not in ("narrator", *on) and line.get("shot") not in VISIBLE_ELSEWHERE:
            notes.append(f"{at}: 말하는 사람({line['who']})이 화면에 없습니다")
        umbrella = line.get("umbrella") or {}
        if umbrella.get("who") and umbrella["who"] not in on:
            notes.append(f"{at}: 우산을 든 사람이 화면에 없습니다")
        if before and before.get("set") == line.get("set"):
            if before.get("rain") and not line.get("rain") and before.get("mood") == line.get("mood"):
                notes.append(f"{at}: 같은 곳, 같은 때인데 비가 갑자기 그칩니다")
            if before.get("mood") == "night" and line.get("mood") == "day" and not line.get("fade"):
                notes.append(f"{at}: 밤에서 낮으로 바로 넘어갑니다. 암전(fade)이 필요합니다")
        numbers = re.findall(r"\d+", str(first((line.get("heads") or {}).get(line["who"], ""))))
        if numbers and int(numbers[0]) == 0 and line.get("act") == "jump":
            notes.append(f"{at}: 가진 돈이 0인데 기뻐합니다")
        before = line
    return notes
