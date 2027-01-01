"""계정관리팀: 올린 영상의 반응을 날짜별로 적고, 어떤 형식이 잘되는지 비교한다.
python -m marketing.company.account_desk                       지금까지의 성적표
python -m marketing.company.account_desk add 018-base-rate instagram 120 4 1 [저장] [공유]   조회수, 좋아요, 댓글을 적는다
숫자는 Buffer(인스타그램)와 research.yml(유튜브 공개 조회수)에서 본 것만 적는다."""
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

from newsroom.common import read_json, write_json

ROOT = Path(__file__).resolve().parent.parent
GOAL = 100000


def latest(rows):
    """영상마다 가장 나중에 본 기록 하나"""
    found = {}
    for r in sorted(rows, key=lambda r: r["at"]):
        found[r["episode"], r["platform"]] = r
    return list(found.values())


def report(rows, formats):
    out, now = [], latest(rows)
    for kind in sorted({formats.get(r["episode"], "?") for r in now}):
        views = [r["views"] for r in now if formats.get(r["episode"], "?") == kind]
        out.append({"format": kind, "videos": len(views), "median": int(median(views)), "best": max(views), "goal": sum(v >= GOAL for v in views)})
    return sorted(out, key=lambda r: -r["median"])


def main(args):
    store = ROOT / "stats.json"
    rows = read_json(store) if store.exists() else []
    if args[:1] == ["add"]:
        keys = ("views", "likes", "comments", "saves", "shares")
        rows.append({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "episode": args[1], "platform": args[2], **dict(zip(keys, map(int, args[3:])))})
        write_json(store, rows)
    formats = {p.stem: read_json(p).get("format", "story") for p in (ROOT / "episodes").glob("*.json")}
    for r in latest(rows):
        print(f"{r['episode']} {r['platform']} 조회 {r['views']} 좋아요 {r.get('likes', 0)} 댓글 {r.get('comments', 0)} ({r['at']})")
    for r in report(rows, formats):
        print(f"[{r['format']}] {r['videos']}편, 가운데 {r['median']}회, 최고 {r['best']}회, 10만 넘은 편 {r['goal']}")


if __name__ == "__main__":
    main(sys.argv[1:])
