"""인스타 조사원: 메타 공식 창구(Business Discovery)로 비즈니스·크리에이터 계정의 공개 게시물 목록을 본다.
비밀번호는 쓰지 않는다. 주인이 메타 화면에서 직접 허락하고 받은 조회용 열쇠(INSTAGRAM_TOKEN)만 쓴다. 영상 파일은 저장하지 않는다."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

GRAPH = "https://graph.facebook.com/v24.0/"
FIELDS = "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count,view_count"


def graph(path, **query):
    request = urllib.request.Request(GRAPH + path + "?" + urllib.parse.urlencode(query), headers={"Authorization": "Bearer " + os.environ["INSTAGRAM_TOKEN"]})
    with urllib.request.urlopen(request, timeout=40) as reply:
        return json.load(reply)


def account(handle, get=graph, pages=20):
    name = handle.strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", name):
        raise ValueError("계정 이름")
    ours = next(p["instagram_business_account"]["id"] for p in get("me/accounts", fields="instagram_business_account")["data"] if p.get("instagram_business_account"))
    rows, after, info = [], "", {}
    for _ in range(pages):
        media = f"media{f'.after({after})' if after else ''}.limit(50){{{FIELDS}}}"
        info = get(ours, fields=f"business_discovery.username({name}){{username,name,biography,followers_count,media_count,{media}}}")["business_discovery"]
        page = info.get("media", {})
        rows += [{"link": m.get("permalink"), "kind": m.get("media_product_type") or m.get("media_type"), "text": m.get("caption", "")[:400], "date": m.get("timestamp", "")[:16],
                  "views": m.get("view_count"), "likes": m.get("like_count"), "comments": m.get("comments_count")} for m in page.get("data", [])]
        after = page.get("paging", {}).get("cursors", {}).get("after", "")
        if not after or not page.get("data"):
            break
    return {"account": info.get("username"), "about": info.get("biography", ""), "followers": info.get("followers_count"), "posts": info.get("media_count"), "media": rows}


if __name__ == "__main__":
    if not os.environ.get("INSTAGRAM_TOKEN"):
        sys.exit("[인스타 조사원] 조회용 열쇠(INSTAGRAM_TOKEN)가 아직 없습니다.")
    try:
        found = account(sys.argv[2])
    except Exception as error:  # 오류 글에 열쇠가 섞일 수 있어 종류만 적는다
        sys.exit(f"[인스타 조사원] 조사 실패({type(error).__name__} {getattr(error, 'code', '')})")
    Path(sys.argv[1]).write_text(json.dumps(found, ensure_ascii=False), "utf-8")
    print(f"[인스타 조사원] 게시물 {len(found['media'])}개를 살폈습니다.")
