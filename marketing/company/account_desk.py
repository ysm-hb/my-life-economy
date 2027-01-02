"""계정관리팀: 올린 영상의 반응을 날짜별로 적고, 어떤 형식이 잘되는지 비교한다.
python -m marketing.company.account_desk                       지금까지의 성적표
python -m marketing.company.account_desk add 018-base-rate instagram 120 4 1 saves=2 shares=1 reach=100 follows=1 watch=5.6 length=8.8
  조회수, 좋아요, 댓글 뒤에 아는 것만 이름=값으로 적는다 (watch는 평균 시청 초, length는 영상 초)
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


def grip(r):
    """조회수 말고 사람이 머물고 돌아오는지를 본다. 모르는 값은 빼고 계산한다"""
    out, base = [], r.get("reach") or r["views"]
    if r.get("watch") and r.get("length"):
        out.append(f"끝까지의 {r['watch'] / r['length']:.0%} 시청")
    for key, name in (("saves", "저장"), ("shares", "공유"), ("follows", "팔로우")):
        if key in r and base:
            out.append(f"천 명에 {name} {1000 * r[key] / base:.1f}")
    return ", ".join(out)


def main(args):
    store = ROOT / "stats.json"
    rows = read_json(store) if store.exists() else []
    if args[:1] == ["add"]:
        plain, named = [a for a in args[3:] if "=" not in a], dict(a.split("=") for a in args[3:] if "=" in a)
        if unknown := set(named) - {"saves", "shares", "reach", "follows", "watch", "length"}:
            raise SystemExit(f"모르는 이름: {unknown}")
        rows.append({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "episode": args[1], "platform": args[2], **dict(zip(("views", "likes", "comments"), map(int, plain))), **{k: float(v) if k in ("watch", "length") else int(v) for k, v in named.items()}})
        write_json(store, rows)
    formats = {p.stem: read_json(p).get("format", "story") for p in (ROOT / "episodes").glob("*.json")}
    for r in latest(rows):
        print(f"{r['episode']} {r['platform']} 조회 {r['views']} 좋아요 {r.get('likes', 0)} 댓글 {r.get('comments', 0)} ({r['at']}) {grip(r)}")
    for r in report(rows, formats):
        print(f"[{r['format']}] {r['videos']}편, 가운데 {r['median']}회, 최고 {r['best']}회, 10만 넘은 편 {r['goal']}")


if __name__ == "__main__":
    main(sys.argv[1:])
