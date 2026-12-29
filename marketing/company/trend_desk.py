"""트렌드조사부: 유튜브에서 최근 인기 쇼츠의 제목과 길이를 공식 API로 살핀다. 무료 키(YOUTUBE_API_KEY)가 없으면 교본만 쓴다.
영상이나 대사는 받지 않으며, 조사 결과는 대본을 쓸 때만 쓰고 저장소에 남기지 않는다."""
import json
import os
import re
import statistics
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
API = "https://www.googleapis.com/youtube/v3/"
QUERIES = ["이 마을에서는 애니메이션", "블록 캐릭터 상황극", "월급 세금 쇼츠", "경제 상식 쇼츠"]


def youtube(path, **params):
    params["key"] = os.environ["YOUTUBE_API_KEY"].strip()
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(params), timeout=30) as response:
        return json.load(response)


def seconds(iso):
    h, m, s = (int(x or 0) for x in re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso).groups())
    return h * 3600 + m * 60 + s


def details(ids, get):
    rows = []
    for item in get("videos", part="snippet,contentDetails,statistics", id=",".join(ids), maxResults=50)["items"]:
        rows.append({"title": item["snippet"]["title"], "views": int(item["statistics"].get("viewCount", 0)),
                     "likes": int(item["statistics"].get("likeCount", 0)), "seconds": seconds(item["contentDetails"]["duration"])})
    return rows


def run(get=youtube):
    notes = [(HERE / "playbook.md").read_text("utf-8"), (HERE / "instagram_notes.md").read_text("utf-8")]
    if get is youtube and not os.environ.get("YOUTUBE_API_KEY", "").strip():
        print("[트렌드조사부] 유튜브 키가 없어 연출 교본만 전달합니다.")
        return "\n".join(notes)
    since, ids = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"), []
    try:
        for query in QUERIES:
            found = get("search", part="id", q=query, type="video", videoDuration="short", order="viewCount",
                        regionCode="KR", relevanceLanguage="ko", publishedAfter=since, maxResults=12)
            ids += [i["id"]["videoId"] for i in found["items"]]
        shorts = [v for v in details(list(dict.fromkeys(ids))[:50], get) if v["seconds"] <= 180]
    except (OSError, KeyError, ValueError, AttributeError) as error:  # 오류 글에 키가 섞일 수 있어 종류만 적는다
        print(f"[트렌드조사부] 유튜브 조사 실패({type(error).__name__}). 연출 교본만 전달합니다.")
        return "\n".join(notes)
    shorts.sort(key=lambda v: v["views"], reverse=True)
    if shorts:
        top = shorts[:15]
        notes.append(f"# 최근 30일 유튜브 인기 쇼츠 (길이 중앙값 {statistics.median(v['seconds'] for v in top):.0f}초)\n"
                     + "\n".join(f"- {v['title'][:80]} / {v['seconds']}초 / 조회 {v['views']:,}" for v in top))
    print(f"[트렌드조사부] 인기 쇼츠 {len(shorts)}편을 살폈습니다.")
    return "\n".join(notes)
