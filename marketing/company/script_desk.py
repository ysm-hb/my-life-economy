"""시나리오부: 뉴스나 금융 상식 하나를 단편영화 같은 대본으로 쓴다.
아이디어 회의(세 편을 내고 한 편을 고른다) -> 대본 -> 심의. 심의에서 걸리면 다섯 번까지 고쳐 쓴다."""
import json
import sys
from pathlib import Path

from newsroom.common import SITE_DATA, STATE, read_json, today

from . import review_desk

HERE = Path(__file__).parent
LEVEL = {"high": 3, "mid": 2, "low": 1}


def original_of(story):
    """저장해 둔 발표문. 창고에서 지워졌으면 검수를 통과한 해설을 근거로 쓴다."""
    for item in (read_json(STATE / "inbox.json", {}) or {}).get("items", []):
        if item.get("url") == story["source"]["url"]:
            return item["title"] + "\n" + item["text"]
    return json.dumps({k: story[k] for k in ("title", "one_line", "explain", "stages")}, ensure_ascii=False)


def pick(stories):
    """생애주기 전반에 영향이 큰 소식을 고른다."""
    return max(stories, key=lambda s: sum(LEVEL.get(v["level"], 0) for v in s["stages"].values()))


def fill(name, **values):
    text = (HERE / "prompts" / f"{name}.md").read_text("utf-8")
    for key, value in values.items():
        text = text.replace(f"<<{key}>>", value)
    return text


def tidy(ep):
    """뜻과 상관없는 무대 실수만 고친다: 말하는 인물이 화면 명단에서 빠지면 넣어 준다. 대사는 건드리지 않는다."""
    room = {"close": 2, "pair": 2, "board": 2, "search": 2, "monster": 2, "chest": 2, "wide": 5, "table": 5}
    for line in (ep.get("lines") if isinstance(ep, dict) and isinstance(ep.get("lines"), list) else []):
        if not isinstance(line, dict) or not isinstance(line.get("on"), list):
            continue
        who, on, size = line.get("who"), line["on"], room.get(line.get("shot"))
        if who not in review_desk.PEOPLE or who in on or not size:
            continue
        if len(on) >= size:  # 자리가 없으면 악당이 아닌 마지막 인물과 바꾼다
            others = [p for p in on if p != "monster"]
            if not others:
                continue
            on.remove(others[-1])
        line["on"] = [who] + on
    return ep


def write(topic, source, notes, ask, knowledge):
    idea = ask(fill("story_room", topic=topic, source=source[:6000], notes=notes[:5000]))
    best = idea.get("best") if isinstance(idea, dict) else None
    if not isinstance(best, dict):
        raise RuntimeError("시나리오 회의 결과를 읽을 수 없습니다")
    print(f"[시나리오부] 고른 이야기: {str(best.get('logline', ''))[:120]}")
    feedback = ""
    for _ in range(5):
        ep = tidy(ask(fill("script_desk", idea=json.dumps(best, ensure_ascii=False), topic=topic, source=source[:6000], feedback=feedback)))
        problems = review_desk.review(ep, source, ask, knowledge)
        if not problems:
            hero = (ep.get("cover") or {}).get("who") if isinstance(ep.get("cover"), dict) else None
            print(f"[시나리오부] 완성: {ep['title']}")
            return {**{k: ep[k] for k in ("title", "villain", "summary", "todo", "lines")},
                    "cover": {"who": hero if hero in review_desk.PEOPLE else "starter", "act": "shock"}}
        print("[콘텐츠심의부] 반려: " + "; ".join(problems))
        feedback = ("\n앞선 대본은 아래 문제로 반려됐습니다. <앞선 대본>에서 문제가 된 곳만 고치고 나머지는 그대로 두어 전체 JSON을 다시 출력하세요. lines[0]은 첫 대사입니다. 발표에 없는 숫자는 숫자 없이 말로 바꾸세요.\n- "
                    + "\n- ".join(problems) + "\n<앞선 대본>\n" + json.dumps(ep, ensure_ascii=False) + "\n</앞선 대본>")
    sys.exit("심의를 통과한 대본이 없습니다. 영상을 만들지 않습니다.")


def from_news(notes, ask, number=None):
    date = read_json(SITE_DATA / "index.json")["editions"][0]["date"]
    stories = read_json(SITE_DATA / f"{date}.json")["stories"]
    story = stories[number - 1] if number else pick(stories)
    topic = json.dumps({k: story[k] for k in ("title", "one_line", "explain", "stages")}, ensure_ascii=False)
    ep = write(topic, original_of(story), notes, ask, False)
    return {"id": f"{date}-{stories.index(story) + 1}", **ep, "source": story["source"], "end": {"who": "narrator", "text": "더 많은 정보는, 내 생에 경제."}}


def from_knowledge(notes, ask, key):
    topics = read_json(HERE / "knowledge.json")
    found = next((t for t in topics if t["key"] == key), None)
    if not found:
        sys.exit("없는 상식 주제입니다. 쓸 수 있는 주제: " + ", ".join(t["key"] for t in topics))
    source = f"{found['title']}. {found['facts']} 오늘 할 일: {found['todo']}"
    ep = write(source, source, notes, ask, True)
    return {"id": f"{today()}-know-{topics.index(found) + 1}", **ep, "disclaimer": f"금융 상식: {found['title']}. 이야기 속 상황은 지어낸 거예요.",
            "end": {"who": "narrator", "text": "더 많은 정보는, 내 생에 경제."}}
