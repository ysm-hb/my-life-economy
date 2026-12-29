"""성과분석부: 우리 채널에 올린 영상의 공개 기록을 읽어 잘된 이야기를 대본부에 알려 준다.
YOUTUBE_API_KEY가 있을 때만 일한다."""
import os

from .channel_desks import TITLE_TAIL, YOUTUBE
from .trend_desk import details, youtube


def run(get=youtube):
    if get is youtube and not os.environ.get("YOUTUBE_API_KEY", "").strip():
        print("[성과분석부] 유튜브 키가 없어 쉽니다.")
        return ""
    try:
        channel = get("channels", part="snippet,contentDetails,statistics", id=YOUTUBE)["items"][0]
        print(f"[성과분석부] 우리 채널: {channel['snippet']['title']} ({channel['snippet'].get('customUrl', '')}), 공개 영상 {channel.get('statistics', {}).get('videoCount', '?')}편")
        box = channel["contentDetails"]["relatedPlaylists"]["uploads"]
        ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=box, maxResults=30)["items"]]
        # 채널에 있던 다른 영상은 빼고, 우리 제목 꼬리표가 붙은 영상만 본다
        rows = sorted((v for v in details(ids, get) if TITLE_TAIL in v["title"]), key=lambda v: v["views"], reverse=True) if ids else []
    except (OSError, KeyError, IndexError, ValueError, AttributeError) as error:
        print(f"[성과분석부] 기록을 읽지 못했습니다({type(error).__name__}).")
        return ""
    print(f"[성과분석부] 우리 영상 {len(rows)}편을 살폈습니다.")
    return "\n# 우리 채널 기록 (조회 순)\n" + "\n".join(
        f"- {v['title'][:80]} / {v['seconds']}초 / 조회 {v['views']:,} / 좋아요 {v['likes']:,}" for v in rows[:10]) if rows else ""
