"""python -m studio <대본 이름> [--screen]   (marketing 폴더에서)
대본과 컷, 완성본을 팀마다 점검해 out/<이름>/<이름>.check.md와 자막 파일을 만든다. --screen은 AI 관객과 평론가에게도 보인다."""
import json
import os
import sys
from pathlib import Path

from . import continuity, editing, picture, screening

HERE = Path(__file__).resolve().parents[1]


def run(name, screen=False):
    ep = json.loads((HERE / "episodes" / f"{name}.json").read_text("utf-8"))
    out = HERE / "out" / name
    out.mkdir(parents=True, exist_ok=True)
    video = out / f"{name}.mp4"
    lines = [*ep["lines"], ep["end"]]
    page = [f"# {ep['title']} 검수표", ""]

    def section(title, notes, report=None):
        page.append(f"## {title}")
        if report:
            page.append(", ".join(f"{k} {v}" for k, v in report.items()))
        page.extend([f"- {n}" for n in notes] or ["- 이상 없음"])
        page.append("")
        (out / f"{name}.check.md").write_text("\n".join(page), "utf-8")

    section("연출팀 스크립터: 이어짐", continuity.check(ep))
    timing = json.loads((out / "timing.json").read_text("utf-8")) if (out / "timing.json").exists() else None
    cuts = json.loads((out / "cuts.json").read_text("utf-8")) if (out / "cuts.json").exists() else None
    if cuts:
        report, notes = editing.rhythm(cuts)
        section("편집팀: 박자", notes, report)
    if timing:
        (out / f"{name}.ko.srt").write_text(editing.subtitles(lines, timing), "utf-8")
    if video.exists() and cuts:
        report, notes = picture.check(picture.frames(video), cuts)
        section("화면기술팀: 밝기와 움직임", notes + picture.flicker(video), report)
        picture.sheet(video, cuts, out / f"{name}.sheet.jpg")
    if screen and os.environ.get("GEMINI_API_KEY"):
        if timing:
            for code, language in (("en", "영어"), ("ja", "일본어")):
                words = screening.translate(lines, language)
                if words:
                    (out / f"{name}.{code}.srt").write_text(editing.subtitles(words, timing), "utf-8")
                print(f"[자막] {language}", "완성" if words else "확인을 통과하지 못해 만들지 않음")
        if video.exists():
            for who, found in screening.screen(video):
                answer = found.get("answer")
                if not isinstance(answer, dict):
                    section(who, ["보지 못했습니다"])
                    continue
                rows = [f"{p.get('at')}초: {p.get('what')} → {p.get('fix')}" for p in answer.get("problems") or [] if isinstance(p, dict)]
                section(f"{who} (AI가 상상한 의견)", rows, {"점수": answer.get("score"), "넘기고 싶은 때": answer.get("leave_at"), "좋은 순간": answer.get("best")})
    print("\n".join(page))


if __name__ == "__main__":
    run(sys.argv[1], "--screen" in sys.argv)
