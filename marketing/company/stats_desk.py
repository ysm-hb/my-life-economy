"""성과분석부: 우리 채널에 올린 영상의 공개 기록을 읽어 잘된 이야기를 대본부에 알려 준다.
YOUTUBE_API_KEY와 YOUTUBE_CHANNEL_ID가 있을 때만 일한다."""
import os

from .trend_desk import details, youtube


def run(get=youtube):
    channel = os.environ.get("YOUTUBE_CHANNEL_ID", "").strip()
    if not channel or (get is youtube and not os.environ.get("YOUTUBE_API_KEY", "").strip()):
        print("[성과분석부] 아직 연결된 채널이 없습니다.")
        return ""
    try:
        box = get("channels", part="contentDetails", id=channel)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=box, maxResults=30)["items"]]
        rows = sorted(details(ids, get), key=lambda v: v["views"], reverse=True) if ids else []
    except (OSError, KeyError, IndexError, ValueError, AttributeError) as error:
        print(f"[성과분석부] 기록을 읽지 못했습니다({type(error).__name__}).")
        return ""
    print(f"[성과분석부] 우리 영상 {len(rows)}편을 살폈습니다.")
    return "\n# 우리 채널 기록 (조회 순)\n" + "\n".join(
        f"- {v['title'][:80]} / {v['seconds']}초 / 조회 {v['views']:,} / 좋아요 {v['likes']:,}" for v in rows[:10]) if rows else ""
