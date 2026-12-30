"""편집팀: 컷 길이의 박자를 재고, 자막 파일을 만든다."""
from statistics import mean, median

TARGET = 1.8  # 참고 영상의 평균 컷은 1.0~1.8초


def rhythm(cuts):
    lengths = [c["dur"] for c in cuts]
    report = {"컷": len(cuts), "평균": round(mean(lengths), 2), "가운데값": round(median(lengths), 2), "가장 긴 컷": round(max(lengths), 2), "가장 짧은 컷": round(min(lengths), 2)}
    notes = []
    if report["평균"] > TARGET:
        notes.append(f"평균 컷이 {report['평균']}초로 깁니다 (목표 {TARGET}초 이하)")
    if report["가장 긴 컷"] < report["평균"] * 1.6:
        notes.append("머무는 컷이 없습니다. 감정이 터지는 순간은 평균의 두 배쯤 머물러야 합니다")
    for i in range(len(cuts) - 3):
        four = lengths[i:i + 4]
        if max(four) - min(four) < .12:
            notes.append(f"{cuts[i]['start']:.0f}초: 네 컷의 길이가 똑같아 박자가 밋밋합니다")
    for a, b in zip(cuts, cuts[1:]):
        if a["line"] != b["line"] and all(a.get(k) == b.get(k) for k in ("shot", "set", "who", "mood")):
            notes.append(f"{b['start']:.0f}초: 앞 컷과 구도가 같아 화면이 튀어 보입니다")
    hook = [c for c in cuts if c["start"] < 3]
    if len(hook) < 2:
        notes.append("첫 3초 안에 화면이 바뀌지 않습니다")
    return report, notes


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles(lines, timing):
    """유튜브에 올릴 자막 파일(srt)"""
    rows = []
    for i, (line, t) in enumerate(zip(lines, timing), 1):
        text = line["text"] if isinstance(line, dict) else line
        start = t["start"] + t["lead"]
        rows.append(f"{i}\n{stamp(start)} --> {stamp(min(t['start'] + t['dur'] - .04, start + t['voice'] + .5))}\n{text}\n")
    return "\n".join(rows)
