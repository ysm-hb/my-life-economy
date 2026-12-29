"""1부서 - 뉴스분석부: 수집 -> 선별 -> 해석 -> 사실 검수. 결과는 briefs/날짜.json"""
from .checks import check_brief, unsupported_numbers
from .common import BRIEFS, SITE_DATA, ask_gemini, prompt, read_json, today, write_json
from .ops_desk import gather

LIMIT = 3


def recent_titles():
    index = read_json(SITE_DATA / "index.json", {"editions": []})
    return [t for e in index["editions"][:5] for t in e["titles"]]


def used_urls():
    index = read_json(SITE_DATA / "index.json", {"editions": []})
    urls = set()
    for edition in index["editions"][:14]:
        if edition["date"] != today():
            data = read_json(SITE_DATA / f"{edition['date']}.json", {"stories": []})
            urls |= {s["source"]["url"] for s in data["stories"]}
    return urls


def run(ask=ask_gemini, items=None):
    items = gather(used_urls()) if items is None else items
    if not items:
        return []
    by_id = {f"s{n}": item for n, item in enumerate(items, 1)}
    listing = [{"id": k, "org": i["org"], "title": i["title"], "date": i["date"], "text": i["text"][:2500]}
               for k, i in by_id.items()]
    answer = ask(prompt("news_desk", limit=str(LIMIT), recent=recent_titles(), items=listing))
    briefs, seen = [], set()
    stories = answer.get("stories") if isinstance(answer, dict) else None
    for brief in stories or []:
        key = brief.get("source_id") if isinstance(brief, dict) else None
        if key not in by_id or key in seen:
            continue
        seen.add(key)
        original = by_id[key]["title"] + "\n" + by_id[key]["text"]
        if isinstance(brief.get("facts"), list):  # 숫자가 틀린 사실 한 줄 때문에 소식 전체를 버리지 않는다.
            brief["facts"] = [f for f in brief["facts"] if isinstance(f, str) and not unsupported_numbers(f, original)]
        problems = check_brief(brief, original)
        if problems:
            print(f"[뉴스분석부] 제외: {by_id[key]['title']} - {'; '.join(problems)}")
            continue
        # 출처는 AI 답이 아니라 수집한 값을 쓴다.
        briefs.append({"source": by_id[key], "brief": brief})
    briefs = briefs[:LIMIT]
    if not briefs:
        raise RuntimeError("검수를 통과한 브리프가 없습니다.")
    write_json(BRIEFS / f"{today()}.json", briefs)
    print(f"[뉴스분석부] 자료 {len(items)}건 중 {len(briefs)}건 전달")
    return briefs
