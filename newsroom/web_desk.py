"""2부서 - 웹운영부: 쉬운 해설 + 퀴즈 3종 + 생애주기 안내 -> 세 단계 검수 -> 발행. 결과는 site/data/"""
import json

from . import fact_desk, legal_desk
from .checks import check_story
from .common import SITE_DATA, ask_gemini, prompt, read_json, today, write_json

FIELDS = ("title", "one_line", "explain", "terms", "stages", "quizzes")


def write_story(item, ask):
    source, brief = item["source"], item["brief"]
    original = source["title"] + "\n" + source["text"]
    feedback = ""
    for _ in range(3):
        story = ask(prompt("web_desk", brief=brief, source=original[:6000], feedback=feedback))
        # 독자에게 낯선 말만 바꾼다. 받침이 같아 조사는 그대로 맞는다.
        story = json.loads(json.dumps(story, ensure_ascii=False).replace("원문", "발표문"))
        # 기계 검수 -> 준법감시부 -> 사실검증부. 앞에서 걸리면 AI 요청을 아낀다.
        problems = check_story(story, original) or legal_desk.audit(story, source)
        if not problems:
            problems = fact_desk.review({k: story[k] for k in FIELDS}, original, ask)
        if not problems:
            return {
                "category": brief["category"],
                **{k: story[k] for k in FIELDS},
                "source": {k: source[k] for k in ("org", "title", "url", "date", "license")},
            }
        print(f"[검수] 반려: {source['title']} - {'; '.join(problems)}")
        feedback = "\n앞선 답은 아래 문제로 반려됐습니다. 모두 고쳐 전체를 다시 쓰세요.\n- " + "\n- ".join(problems)
    return None


def publish(date, stories):
    write_json(SITE_DATA / f"{date}.json", {"date": date, "stories": stories})
    index = read_json(SITE_DATA / "index.json", {"editions": []})
    editions = [e for e in index["editions"] if e["date"] != date]
    editions.append({"date": date, "titles": [s["title"] for s in stories]})
    editions.sort(key=lambda e: e["date"], reverse=True)
    write_json(SITE_DATA / "index.json", {"editions": editions})


def run(briefs, ask=ask_gemini):
    stories = []
    for item in briefs:
        try:
            story = write_story(item, ask)
        except RuntimeError as error:
            print(f"[웹운영부] {item['source']['title']} - {error}")
            continue
        if story:
            stories.append(story)
    if not stories:
        raise RuntimeError("검수를 통과한 글이 없어 어제 호를 그대로 둡니다.")
    publish(today(), stories)
    print(f"[웹운영부] {today()} 호 발행: {len(stories)}건")
