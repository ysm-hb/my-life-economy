"""흥행분석부: 구독자 수에 비해 유난히 많이 본 쇼츠를 골라 제목, 설명, 반응이 큰 댓글로 무엇이 통했는지 살핀다.
공식 API만 쓰고 영상과 대사는 받지 않는다. 댓글 쓴 사람은 남기지 않으며, 결과는 주인만 보는 보관함에 두고 다음 조사 때 덮어쓴다."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .trend_desk import seconds, youtube

QUERIES = ["이 마을에서는", "이 마을에서는 애니메이션", "이 세계에서는 쇼츠", "블록 캐릭터 상황극", "3D 애니 감동 쇼츠", "감동 애니메이션 쇼츠", "반전 애니메이션 쇼츠",
           "돈 이야기 애니메이션 쇼츠", "빚 상황극 쇼츠", "월급 상황극 쇼츠", "보이스피싱 상황극 쇼츠", "아빠 감동 쇼츠", "할머니 감동 쇼츠", "경제 상식 쇼츠", "금융 애니메이션 쇼츠"]


CINEMA = ["공포 영화 클리셰", "영화 클리셰 상황극", "드라마 클리셰 쇼츠", "공포 애니메이션 쇼츠", "무서운 이야기 애니메이션 쇼츠", "로블록스 상황극", "로블록스 공포 상황극", "로블록스 상황극 2화", "괴담 애니메이션 쇼츠", "규칙 괴담 쇼츠",
          "막장 드라마 쇼츠", "복수 상황극 쇼츠", "반전 스릴러 쇼츠", "다음화 쇼츠 애니메이션", "학교 괴담 상황극", "서바이벌 게임 애니메이션 쇼츠", "3D 애니메이션 막장", "roblox horror story animation", "horror movie cliche animation", "animated horror series part 2", "scary 3d animation shorts"]

STUDY = ["기준금리 쇼츠", "코픽스", "경제 용어 쇼츠", "경제뉴스 쉽게 쇼츠", "금리 오르면 쇼츠", "대출 이자 쇼츠", "물가 쇼츠 경제", "환율 쇼츠 쉽게", "은행원이 알려주는", "은행 면접", "신용점수 쇼츠", "예금자보호 쇼츠", "사회초년생 돈 쇼츠", "경제 애니메이션 쇼츠", "월급 관리 쇼츠", "전세 대출 쇼츠"]


def run(get=youtube, days=90, queries=QUERIES):
    since, ids = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"), {}
    for query in queries:
        for item in get("search", part="id", q=query, type="video", videoDuration="short", order="viewCount", regionCode="KR",
                        relevanceLanguage="en" if query.isascii() else "ko", publishedAfter=since, maxResults=25)["items"]:
            ids.setdefault(item["id"]["videoId"], query)
    rows, keys = [], list(ids)
    for i in range(0, len(keys), 50):
        for v in get("videos", part="snippet,contentDetails,statistics", id=",".join(keys[i:i + 50]), maxResults=50)["items"]:
            s, n = v["snippet"], v["statistics"]
            if seconds(v["contentDetails"]["duration"]) > 180:
                continue
            rows.append({"id": v["id"], "query": ids[v["id"]], "title": s["title"], "about": s.get("description", "")[:300], "date": s["publishedAt"][:10],
                         "channel": s["channelId"], "channel_id": s["channelId"], "seconds": seconds(v["contentDetails"]["duration"]), "views": int(n.get("viewCount", 0)),
                         "likes": int(n.get("likeCount", 0)), "comments": int(n.get("commentCount", 0))})
    channels, keys = {}, list({r["channel"] for r in rows})
    for i in range(0, len(keys), 50):
        for c in get("channels", part="statistics", id=",".join(keys[i:i + 50]), maxResults=50)["items"]:
            channels[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    for r in rows:
        r["subs"] = channels.get(r.pop("channel"), 0)
        r["ratio"] = round(r["views"] / max(r["subs"], 1000), 1)
    rows.sort(key=lambda r: r["views"], reverse=True)
    best = {r["id"]: r for r in rows[:35] + sorted(rows, key=lambda r: r["ratio"], reverse=True)[:25]}
    for r in best.values():
        try:
            found = get("commentThreads", part="snippet", videoId=r["id"], order="relevance", maxResults=12, textFormat="plainText")["items"]
            r["top_comments"] = [[c["snippet"]["topLevelComment"]["snippet"]["likeCount"], c["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:220]] for c in found]
        except OSError:  # 댓글을 닫은 영상
            r["top_comments"] = []
    return rows


def typical(rows, get=youtube, most=14):
    """잘된 편만 보면 눈이 높아지므로, 그 채널들이 최근 올린 쇼츠의 가운데 조회수도 본다. 올린 지 이틀이 안 된 편은 뺀다."""
    out, seen = [], []
    for r in rows:
        if r["channel_id"] not in seen:
            seen.append(r["channel_id"])
    old = (datetime.now(timezone.utc) - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for key in seen[:most]:
        c = get("channels", part="snippet,statistics,contentDetails", id=key, maxResults=1)["items"][0]
        try:
            ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50)["items"]]
        except OSError:
            continue
        got = get("videos", part="snippet,contentDetails,statistics", id=",".join(ids), maxResults=50)["items"] if ids else []
        views = sorted(int(v["statistics"].get("viewCount", 0)) for v in got if seconds(v["contentDetails"]["duration"]) <= 180 and v["snippet"]["publishedAt"] < old)
        if len(views) >= 5:
            out.append({"channel": c["snippet"]["title"], "since": c["snippet"]["publishedAt"][:10], "subs": int(c["statistics"].get("subscriberCount", 0)), "shorts": len(views),
                        "median": views[len(views) // 2], "best": views[-1], "over100k": sum(v >= 100000 for v in views)})
    return out


def channel(handle, get=youtube, most=2000):
    """공개 채널 하나의 영상 목록과 조회수를 본다. 영상은 받지 않는다."""
    c = get("channels", part="snippet,statistics,contentDetails", **({"id": handle} if handle.startswith("UC") else {"forHandle": handle}), maxResults=1)["items"][0]
    ids, page = [], {}
    while len(ids) < most:
        try:
            r = get("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, **page)
        except OSError:  # 올린 영상이 없는 채널
            break
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        if not r.get("nextPageToken"):
            break
        page = {"pageToken": r["nextPageToken"]}
    rows = []
    for i in range(0, len(ids), 50):
        for v in get("videos", part="snippet,contentDetails,statistics", id=",".join(ids[i:i + 50]), maxResults=50)["items"]:
            n = v["statistics"]
            rows.append({"id": v["id"], "title": v["snippet"]["title"], "about": v["snippet"].get("description", "")[:400], "date": v["snippet"]["publishedAt"][:16], "seconds": seconds(v["contentDetails"]["duration"]),
                         "views": int(n.get("viewCount", 0)), "likes": int(n.get("likeCount", 0)), "comments": int(n.get("commentCount", 0))})
    return [{"channel": c["snippet"]["title"], "about": c["snippet"].get("description", ""), "since": c["snippet"]["publishedAt"][:10], "subs": int(c["statistics"].get("subscriberCount", 0)), "views": int(c["statistics"].get("viewCount", 0)), "videos": rows}]


if __name__ == "__main__":
    topic = sys.argv[2] if len(sys.argv) > 2 else ""
    try:
        found = [c for t in topic.split() for c in channel(t, most=150)] if topic.startswith(("@", "UC")) else run(queries=CINEMA) if topic == "cinema" else run(days=365, queries=STUDY) if topic == "study" else run()
        if topic == "study":
            found = {"videos": found, "typical": typical(found)}
    except Exception as error:  # 오류 글에 키가 섞일 수 있어 종류만 적는다
        sys.exit(f"[흥행분석부] 조사 실패({type(error).__name__})")
    Path(sys.argv[1]).write_text(json.dumps(found, ensure_ascii=False), "utf-8")
    print(f"[흥행분석부] {len(found[0]["videos"]) if topic.startswith(("@", "UC")) else len(found["videos"]) if topic == "study" else len(found)}편을 살폈습니다.")
