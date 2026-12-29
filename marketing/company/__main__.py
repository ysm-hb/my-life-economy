"""마케팅 회사. 저장소 맨 위에서 실행한다.
python -m marketing.company auto            최신 호에서 새 이야기를 쓴다 (auto:2는 두 번째 소식)
python -m marketing.company know:복리        금융 상식으로 이야기를 쓴다 (주제는 knowledge.json)
python -m marketing.company 001-lunch-tax   이미 있는 대본을 심의하고 게시 꾸러미를 만든다"""
import sys
from pathlib import Path

from newsroom.common import ask_gemini, read_json, write_json

from . import channel_desks, review_desk, script_desk, stats_desk, trend_desk

ROOT = Path(__file__).resolve().parent.parent


def main(name):
    kind, _, number = name.partition(":")
    if kind in ("auto", "know"):
        notes = trend_desk.run() + stats_desk.run()
        ep = script_desk.from_knowledge(notes, ask_gemini, number) if kind == "know" else script_desk.from_news(notes, ask_gemini, int(number) if number else None)
        write_json(ROOT / "episodes" / f"{ep['id']}.json", ep)
    else:
        ep = read_json(ROOT / "episodes" / f"{name}.json")
        if problems := review_desk.check(ep, script_desk.original_of(ep) if "source" in ep else ep["summary"], "source" not in ep):
            sys.exit("[콘텐츠심의부] 반려: " + "; ".join(problems))
        print("[콘텐츠심의부] 통과")
    out = ROOT / "out" / ep["id"]
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{ep['id']}.md").write_text(channel_desks.run(ep), "utf-8")
    (ROOT / "out" / "latest").write_text(ep["id"], "utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "auto")
