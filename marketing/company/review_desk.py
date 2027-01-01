"""콘텐츠심의부: 대본이 무대에 올릴 수 있는 모양인지, 사실과 다르거나 권리를 침해할 말이 없는지 확인한다."""
import json
import re
from pathlib import Path

from newsroom import fact_desk
from newsroom.checks import BANNED, BANNED_PRODUCT, PRODUCT, unsupported_numbers

PEOPLE = ["student", "starter", "family", "midlife", "senior"]
SHOTS = ["wide", "close", "pair", "monster", "board", "chest", "letter", "giant", "table", "search", "pets", "dry"]
FILM_SHOTS = ["ecu", "react", "over", "aerial", "floor", "back"]  # look가 film일 때만: 눈 클로즈업, 듣는 얼굴, 어깨 너머, 하늘에서, 바닥에서, 뒷모습
MOODS = ["day", "night", "sunset", "flashback", "evil"]
CAMS = ["low", "pull", "crane", "creep"]
SETS = ["town", "office", "home", "market", "bank"]
ACTS = ["idle", "talk", "shock", "jump", "shake", "think", "shrug", "nod", "point", "run", "look", "drop", "loom", "cry", "sad", "stun", "warm"]
# 남의 상표나 캐릭터로 보일 말, 과장 광고로 보일 말
RIGHTS = r"로블록스|[Rr]oblox|마인크래프트|[Mm]inecraft|포켓몬|짱구|디즈니|레고"
HYPE = r"무조건\s*(?:받|돌려)|100%|충격|긴급|공짜\s*돈|안\s*보면\s*손해"


def spoken(ep):
    lines = ep.get("lines") or []
    return "\n".join([str(ep.get("title", "")), str(ep.get("todo", "")), str(ep.get("summary", ""))] + [str(l.get(k, "")) for l in lines if isinstance(l, dict) for k in ("text", "big", "small")]
                     + [str(row) for l in lines if isinstance(l, dict) for row in (l.get("board") or []) + (l.get("letter") or [])])


def cues():
    """대본에서 부를 수 있는 소리 이름"""
    return set(re.findall(r'"(\w+)": ', (Path(__file__).parent.parent / "audio/scary.py").read_text("utf-8").split("CUES = {")[1]))


def check_cinema(ep):
    """클리셰 극장: 배우, 무대, 소리가 모두 있는 이름인지, 남의 작품으로 보일 말이 없는지 본다"""
    here = Path(__file__).parent.parent  # 이 단계에는 소리 도구가 아직 없어 파일에서 이름만 읽는다
    cast, problems = set(json.loads((here / "cast-cinema.json").read_text("utf-8"))), []
    lines = ep.get("lines") or []
    if not 10 <= len(lines) <= 30:
        problems.append("lines: 10~30개여야 합니다")
    for i, line in enumerate(lines):
        at = f"lines[{i}]"
        shots = [line, *line.get("cuts", [])]
        if line.get("who") not in cast or any(set(s.get("blocks", {})) - cast for s in shots):
            problems.append(at + ": 배우 명단에 없는 이름입니다")
        if any(s.get("set", "hall") not in ("villa", "hall", "cellar") or s.get("mood", "hall") not in ("dread", "hall", "cellar", "chase") for s in shots) or len(line.get("lens") or []) not in (6, 7):
            problems.append(at + ": 무대, 빛, 카메라 값이 잘못됐습니다")
        if any(name not in cues() or not 0 <= when <= 1 for name, when in line.get("cue", [])):
            problems.append(at + ": 없는 소리입니다")
        if [c["at"] for c in line.get("cuts", [{"at": 0}])] != sorted(c["at"] for c in line.get("cuts", [{"at": 0}])) or line.get("cuts", [{"at": 0}])[0]["at"] != 0:
            problems.append(at + ": 컷은 0에서 시작해 차례로 이어져야 합니다")
        if ep.get("lang") == "en":  # 영어판은 화면에 한국어가 남으면 안 된다
            if re.search("[가-힣]", " ".join(str(line.get(k, "")) for k in ("text", "cap", "head", "title", "say"))):
                problems.append(at + ": 영어판에 한국어가 남아 있습니다")
        elif not line.get("silent") and (not line.get("en") or len(line["en"].split("|")) != len(line.get("cap", line["text"]).split("|"))):
            problems.append(at + ": 한국어와 영어 자막의 토막 수가 다릅니다")
    words = " ".join([ep["title"], ep["summary"]] + [str(l.get(k, "")) for l in lines for k in ("text", "en", "tag", "head")])
    if hit := re.search(RIGHTS, words):
        problems.append(f"쓸 수 없는 표현: {hit.group()}")
    return problems


CARDS = {"term": (2, 3), "flow": (2, 4), "case": None, "check": (2, 4), "answer": (1, 3)}  # 쪽지 종류와 줄 수
ADVICE = r"(?:가입|매수|매도|대출받|갈아타)(?:하세요|으세요|세요)|사세요|파세요|오를\s*(?:겁|거예|것|전망)|내릴\s*(?:겁|거예|것)|반드시\s*오|추천(?:해|합|드)"


def check_study(ep):
    """경제뉴스 공부 편: 뜻, 내게 오는 길, 누구에게 어떤지, 할 일이 모두 있고 숫자마다 공식 근거가 있는지 본다"""
    problems, lines, facts = [], ep.get("lines") or [], ep.get("facts") or []
    for key, low, high in (("title", 6, 22), ("word", 2, 12), ("badge", 6, 24), ("summary", 20, 200), ("todo", 6, 60), ("ask", 6, 60), ("next", 4, 20), ("disclaimer", 10, 70)):
        if not isinstance(ep.get(key), str) or not low <= len(ep[key]) <= high:
            problems.append(f"{key}: {low}~{high}자여야 합니다")
    if not facts or any(not f.get("text") or not f.get("source") or not f.get("checked") or (not f.get("url") and "계산" not in f["source"]) for f in facts):
        problems.append("facts: 근거마다 text, source, url, checked(확인한 날)가 있어야 합니다")
    if not 12 <= len(lines) <= 30 or sum(len(l.get("text", "")) for l in lines) > 680:
        problems.append("lines: 12~30줄, 모두 합쳐 680자 아래여야 합니다")
    kinds = []
    for i, line in enumerate(lines):
        at, card, on, cuts = f"lines[{i}]", line.get("card"), line.get("on") or [], line.get("cuts", [{"at": 0}])
        if not 4 <= len(line.get("text", "")) <= 38 or line.get("act") not in ACTS or line.get("set") not in SETS or line.get("mood", "day") not in MOODS or line.get("shot") not in ["study", "steps", "close", "pair", "wide", "table", *FILM_SHOTS]:
            problems.append(at + ": 대사 길이(4~38자)나 act, set, mood, shot이 잘못됐습니다")
        if not on or set(on) - set(PEOPLE) or (line.get("who") not in on and not line.get("offscreen") and line.get("who") != "narrator"):
            problems.append(at + ": 말하는 사람이 화면에 없습니다")
        if cuts[0]["at"] != 0 or [c["at"] for c in cuts] != sorted(c["at"] for c in cuts) or any(c.get("focus", on[0] if on else None) not in on for c in cuts):
            problems.append(at + ".cuts: 0에서 시작해 차례로, focus는 화면에 있는 사람이어야 합니다")
        if line.get("act") == "look":
            problems.append(at + ".act: look은 뒤로 돌아서는 동작이라 얼굴이 안 보입니다")
        if any(len(str(v)) > 8 for v in line.get("heads", {}).values()) or set(line.get("heads", {})) - set(on):
            problems.append(at + ".heads: 화면에 있는 사람 머리 위 8자까지입니다")
        if (line.get("shot") == "steps") != ("steps" in line) or ("steps" in line and not 1 <= line["steps"] <= len(ep.get("steps", [])) <= 4):
            problems.append(at + ".steps: steps 화면에서 1~4칸이고 맨 위 steps에 값이 있어야 합니다")
        if card:
            kinds.append(card.get("kind"))
            if card.get("kind") not in CARDS or line.get("shot") != "study":
                problems.append(at + ".card: 없는 쪽지이거나 study 화면이 아닙니다")
            elif (size := CARDS[card["kind"]]) and not (size[0] <= len(card.get("rows", [])) <= size[1] and all(1 <= len(r) <= 15 for r in card["rows"]) and 0 <= card.get("n", 0) <= len(card["rows"])):
                problems.append(at + f".card: 1~15자 글 {size[0]}~{size[1]}줄이어야 합니다")
            elif not size and not all(isinstance(card.get(k), str) and len(card[k]) <= 20 for k in ("head", "ask", "big", "note")):
                problems.append(at + ".card: head, ask, big, note가 20자 안이어야 합니다")
    if not any("steps" in l or (l.get("card") or {}).get("kind") in ("flow", "case") for l in lines):
        problems.append("원인이나 크기를 보여 주는 flow, case, steps가 하나는 있어야 합니다")
    if missing := {"term", "check", "answer"} - set(kinds):
        problems.append("빠진 쪽지: " + ", ".join(sorted(missing)))
    if len({p for l in lines for p in l.get("on", [])} & set(PEOPLE)) < 4:
        problems.append("누구에게 어떤 영향인지 보이도록 네 명 이상 나와야 합니다")
    if len({l.get("set") for l in lines}) < 2:
        problems.append("무대를 두 곳 이상 쓰세요")
    cards = [str(v) for l in lines for c in [l.get("card") or {}] for v in [c.get("word", ""), c.get("head", ""), c.get("ask", ""), c.get("big", ""), c.get("note", ""), *c.get("rows", [])]]
    whole = "\n".join([spoken(ep), ep.get("headline", ""), *cards, *(str(v) for l in lines for v in l.get("heads", {}).values()), *(str(x) for s in ep.get("steps", []) for x in s), ep.get("steps_note", "")])
    if bad := unsupported_numbers(whole, " ".join(f.get("text", "") + " " + f.get("checked", "").replace("-", "년 ") for f in facts) + " 3번 3가지"):
        problems.append("근거에 없는 숫자: " + ", ".join(bad))
    for pattern in BANNED + [RIGHTS, HYPE, ADVICE] + (BANNED_PRODUCT if PRODUCT.search(whole) else []):
        if hit := re.search(pattern, whole):
            problems.append(f"쓸 수 없는 표현: {hit.group()}")
    return problems


def check_sheet(ep):
    """한 장 표: 한눈에 읽히는지, 값이 모두 근거에 있는지 본다"""
    problems, s, facts = [], ep.get("sheet") or {}, ep.get("facts") or []
    for key, low, high in (("title", 6, 34), ("word", 2, 12), ("summary", 20, 400), ("todo", 6, 60), ("ask", 6, 60), ("next", 4, 20), ("disclaimer", 10, 70)):
        if not isinstance(ep.get(key), str) or not low <= len(ep[key]) <= high:
            problems.append(f"{key}: {low}~{high}자여야 합니다")
    if not facts or any(not f.get("text") or not f.get("source") or not f.get("checked") or (not f.get("url") and "계산" not in f["source"]) for f in facts):
        problems.append("facts: 근거마다 text, source, url, checked(확인한 날)가 있어야 합니다")
    rows = s.get("rows") or []
    if len(s.get("title") or []) != 2 or any(not 3 <= len(x) <= 12 for x in s["title"]):
        problems.append("sheet.title: 3~12자 두 줄이어야 합니다")
    if not 5 <= len(rows) <= 10 or any(len(r) != 2 or not 1 <= len(r[0]) <= 10 or not 1 <= len(r[1]) <= 11 for r in rows):
        problems.append("sheet.rows: 왼쪽 10자, 오른쪽 11자 안으로 5~10줄이어야 합니다")
    if len(s.get("cols") or []) != 2 or not isinstance(s.get("hot"), int) or not 0 <= s["hot"] < len(rows) or not 6 <= len(s.get("punch", "")) <= 24 or not 6 <= len(s.get("note", "")) <= 44:
        problems.append("sheet: cols 둘, hot(강조할 줄), punch 6~24자, note(조건과 자료) 6~44자가 있어야 합니다")
    lines = [*(ep.get("lines") or []), ep.get("end") or {}]
    if len(lines) != 2 or any(not 6 <= len(l.get("text", "")) <= 30 or l.get("act") not in ACTS or l.get("act") == "look" for l in lines) or lines[0].get("shot") != "sheet" or lines[0].get("set") not in SETS or not 1 <= len(lines[0].get("on") or []) <= 2 or any(l.get("who") not in lines[0]["on"] for l in lines):
        problems.append("lines: 질문 한 줄과 end의 답 한 줄(6~30자)이고, 말하는 사람이 화면에 있어야 합니다")
    whole = "\n".join([spoken(ep), ep.get("title", ""), *(s.get("title") or []), *(" ".join(r) for r in rows), *(s.get("cols") or []), s.get("punch", ""), s.get("note", ""), lines[-1].get("text", "")])
    if bad := unsupported_numbers(whole, " ".join(f.get("text", "") + " " + f.get("checked", "").replace("-", "년 ") for f in facts)):
        problems.append("근거에 없는 숫자: " + ", ".join(bad))
    for pattern in BANNED + [RIGHTS, HYPE, ADVICE] + (BANNED_PRODUCT if PRODUCT.search(whole) else []):
        if hit := re.search(pattern, whole):
            problems.append(f"쓸 수 없는 표현: {hit.group()}")
    return problems


def check(ep, original, knowledge=False):
    if isinstance(ep, dict) and ep.get("channel") == "cinema":
        return check_cinema(ep)
    if isinstance(ep, dict) and ep.get("format") == "sheet":
        return check_sheet(ep)
    if isinstance(ep, dict) and ep.get("format") == "study":
        return check_study(ep)
    problems = []
    if not isinstance(ep, dict) or not isinstance(ep.get("lines"), list):
        return ["대본 모양이 아닙니다"]

    def text(where, value, low, high):
        if not isinstance(value, str) or not low <= len(value.strip()) <= high:
            problems.append(f"{where}: {low}~{high}자여야 합니다")

    text("title", ep.get("title"), 6, 22)
    text("summary", ep.get("summary"), 20, 200)
    text("todo", ep.get("todo"), 6, 60)
    text("villain", ep.get("villain"), 2, 10)
    text("ask", ep.get("ask", "여러분은 어떠세요?"), 6, 60)
    film = ep.get("look") == "film"
    if ep.get("look", "film") != "film":
        problems.append("look: film만 쓸 수 있습니다")
    lines = ep["lines"]
    if not 10 <= len(lines) <= 30:
        problems.append("lines: 10~30개여야 합니다")
    for i, line in enumerate(lines):
        at = f"lines[{i}]"
        if not isinstance(line, dict):
            problems.append(at + ": 항목 모양이 아닙니다")
            continue
        text(at + ".text", line.get("text"), 4, 38)
        if "say" in line:
            text(at + ".say", line["say"], 4, 45)
        if "big" in line:
            text(at + ".big", line["big"], 2, 18)
        if "small" in line:
            text(at + ".small", line["small"], 5, 45)
        on, who, shot, act = line.get("on"), line.get("who"), line.get("shot"), line.get("act")
        if not isinstance(on, list) or (not on and line.get("shot") not in ("chest", "letter", "pets", "dry")) or len(set(map(str, on))) != len(on) or any(p not in PEOPLE + ["monster"] for p in on):
            problems.append(at + ".on: 등장인물이 잘못됐습니다")
            continue
        if who != "narrator" and who not in on and not ((shot in ("letter", "dry", "chest") or line.get("offscreen") is True) and who in PEOPLE + ["monster"]):
            problems.append(at + ".who: 말하는 인물이 화면에 없습니다")
        if shot not in SHOTS + (FILM_SHOTS if film else []) or line.get("set") not in SETS or act not in ACTS:
            problems.append(at + ": shot, set, act 중 없는 값이 있습니다")
        if (shot in ("monster", "giant") and "monster" not in on) or ("monster" in on and shot not in ("monster", "giant", "close", *FILM_SHOTS)) or (act in ("drop", "loom", "cry") and "monster" not in on):
            problems.append(at + ": 악당은 monster, giant, close 화면에만 나오고 drop, loom, cry는 악당이 있어야 합니다")
        if (shot in ("monster", "pair", "board", "search") and len(on) != 2) or (shot == "giant" and len(on) != 3) or (shot == "close" and len(on) > 2) or (shot == "chest" and len(on) > 2) or (shot in ("letter", "dry") and on):
            problems.append(at + ": 화면에 맞지 않는 인원입니다")
        for key, allowed in (("mood", MOODS), ("cam", CAMS), ("fade", ["black", "white"])):
            if key in line and line[key] not in allowed:
                problems.append(at + f".{key}: 없는 값입니다")
        cuts = line.get("cuts")
        if cuts is not None and (not film or not isinstance(cuts, list) or not 1 <= len(cuts) <= 6 or any(not isinstance(c, dict) or type(c.get("at")) not in (int, float) or not 0 <= c["at"] < 1 or c.get("shot", "close") not in SHOTS + FILM_SHOTS or c.get("focus", c.get("on", on)[0] if c.get("on", on) else None) not in (c.get("on", on) or [None]) for c in cuts) or cuts[0]["at"] != 0 or [c["at"] for c in cuts] != sorted(c["at"] for c in cuts)):
            problems.append(at + ".cuts: at은 0에서 시작해 커지는 0~1, shot은 있는 화면, focus는 화면에 있는 인물입니다")
        if line.get("voice_as", "student") not in PEOPLE:
            problems.append(at + ".voice_as: 등장인물이 아닙니다")
        if (line.get("tear") and who not in PEOPLE) or ("speed" in line and (type(line["speed"]) not in (int, float) or not .8 <= line["speed"] <= 1.2)):
            problems.append(at + ": tear는 말하는 사람에게만, speed는 0.8~1.2입니다")
        if any(k in line and type(line[k]) is not bool for k in ("open", "spoons", "tear", "slide", "echo", "quiet", "empty", "counter", "silent", "view", "rain", "box", "photos", "floatspoon")) or ("bowls" in line and line["bowls"] not in range(1, 6)) or ("hold" in line and (type(line["hold"]) not in (int, float) or not 0 <= line["hold"] <= 2)):
            problems.append(at + ": open, spoons, tear, slide, echo, quiet, empty는 true/false, bowls는 1~5, hold는 0~2입니다")
        pets = line.get("pets")
        if (shot == "pets" and not pets) or (pets is not None and (type(pets) is not int or not 1 <= pets <= 28)) or line.get("petact", "pop") not in ("pop", "hungry", "leave") or type(line.get("tag", True)) is not bool or (shot == "pets" and len(on) > 2):
            problems.append(at + ": pets는 1~28마리, petact는 pop, hungry, leave입니다")
        size, heads = line.get("size", {}), line.get("heads", {})
        ok = lambda v: type(v) in (int, float) and .3 <= v <= 1.2
        if not isinstance(size, dict) or any(k not in on or not (ok(v) or (isinstance(v, list) and len(v) == 2 and all(map(ok, v)))) for k, v in size.items()):
            problems.append(at + ".size: 화면에 있는 인물의 크기 0.3~1.2이거나 [처음, 나중]입니다")
        if not isinstance(heads, dict) or any(k not in on or not all(isinstance(x, str) and 1 <= len(x) <= 8 for x in (v if isinstance(v, list) and len(v) == 2 else [v])) for k, v in heads.items()):
            problems.append(at + ".heads: 화면에 있는 인물의 머리 위에 띄울 1~8자 글이거나 [처음, 나중]입니다")
        if line.get("kneel", on[0] if on else None) not in (on or [None]):
            problems.append(at + ".kneel: 화면에 있는 인물이어야 합니다")
        mute, umbrella, sack = line.get("mute"), line.get("umbrella"), line.get("sack")
        if any(k in line and line[k] not in PEOPLE for k in ("viewer", "lurk")) or ("note" in line and line["note"] not in on):
            problems.append(at + ": viewer, lurk, note는 등장인물이어야 합니다")
        if mute is not None and (not isinstance(mute, dict) or mute.get("who") not in on or not isinstance(mute.get("text"), str) or not 2 <= len(mute["text"]) <= 8):
            problems.append(at + ".mute: 화면에 있는 사람(who)과 2~8자 글(text)이어야 합니다")
        if line.get("silent") and not mute:
            problems.append(at + ".silent: mute와 함께 씁니다")
        if umbrella is not None and (not isinstance(umbrella, dict) or umbrella.get("who") not in on):
            problems.append(at + ".umbrella: 화면에 있는 사람(who)이 들어야 합니다")
        if sack is not None and (not isinstance(sack, dict) or sack.get("at") not in ("monster", "ground") or not all(type(v) in (int, float) and .2 <= v <= 2.5 for v in (sack.get("size") if isinstance(sack.get("size"), list) else [sack.get("size")]))):
            problems.append(at + ".sack: at은 monster나 ground, size는 0.2~2.5입니다")
        if any(k in line and line[k] not in on for k in ("reveal", "away", "calm", "crier")) or not isinstance(line.get("ghost", []), list) or any(g not in on for g in line.get("ghost", [])):
            problems.append(at + ": reveal, away, calm, crier, ghost는 화면에 있는 인물이어야 합니다")
        rise = line.get("rise", {})
        if not isinstance(rise, dict) or any(k not in on for k in rise) or any(x not in on for x in [*(line["shoe"] if isinstance(line.get("shoe"), list) else [line["shoe"]] if "shoe" in line else []), *line.get("rope", [])]):
            problems.append(at + ": rise(떠오르는 높이), shoe(신발), rope(줄)는 화면에 있는 인물이어야 합니다")
        if "pitch" in line and not .8 <= line["pitch"] <= 1.35 or any(name not in cues() or not 0 <= when <= 1 for name, when in line.get("cue", [])):
            problems.append(at + ": pitch는 0.8~1.35, cue는 audio/scary.py에 있는 소리입니다")
        walk = line.get("walk")
        if walk is not None and (not isinstance(walk, dict) or walk.get("what") not in ("box", "sack") or walk.get("n", 1) not in range(1, 7) or any(type(walk.get(k, 0)) not in (int, float) or not -9 <= walk.get(k, 0) <= 9 for k in ("from", "to", "z"))):
            problems.append(at + ".walk: what은 box나 sack, n은 1~6, from과 to는 -9~9입니다")
        letter = line.get("letter")
        if (shot == "letter") != (letter is not None) or (letter is not None and (not isinstance(letter, list) or not 2 <= len(letter) <= 5 or any(not isinstance(b, str) or not 1 <= len(b) <= 12 for b in letter))):
            problems.append(at + ".letter: 편지 화면에만 1~12자 글 2~5줄을 넣습니다")
        board = line.get("board")
        if (shot == "board") != (board is not None) or (board is not None and (not isinstance(board, list) or len(board) != 3 or any(not isinstance(b, str) or not 2 <= len(b) <= 18 for b in board))):
            problems.append(at + ".board: 공지판 화면에만 2~18자 세 줄을 넣습니다")
    if problems:
        return problems
    if not lines[0]["text"].startswith("이 마을에서는"):
        problems.append("첫 대사는 '이 마을에서는'으로 시작해야 합니다")
    if sum(len(l["text"]) for l in lines) > 640:
        problems.append("대사가 너무 깁니다. 모두 합쳐 640자 아래로 줄이세요")
    if len({p for l in lines for p in l["on"]} & set(PEOPLE)) < 4:
        problems.append("생애주기 인물이 네 명 이상 나와야 합니다")
    if knowledge and (len(lines) < 14 or len({l.get("mood", "day") for l in lines}) < 3):
        problems.append("이야기 편은 대사 14개 이상, mood 세 가지 이상이어야 합니다")
    if len({l["set"] for l in lines}) < 2:
        problems.append("무대를 두 곳 이상 쓰세요")
    whole = spoken(ep)
    if knowledge:
        whole = re.sub(r"(?<!\d)0원", "빈 통장", whole)  # 이야기 속 빈 통장
    if bad := unsupported_numbers(re.sub(r"\d+년 (?:전|내내|뒤|동안)", "", whole) if knowledge else whole, original):
        problems.append("발표에 없는 숫자: " + ", ".join(bad))
    for pattern in BANNED + [RIGHTS, HYPE] + (BANNED_PRODUCT if PRODUCT.search(whole) else []):
        if hit := re.search(pattern, whole):
            problems.append(f"쓸 수 없는 표현: {hit.group()}")
    if not knowledge and re.search(r"계획|개정안|추진|검토|예정", original) and not re.search(r"계획|예정|아직|확정|바뀌면|통과", whole):
        problems.append("아직 계획 단계라는 점을 대사에 넣어야 합니다")
    return problems


def review(ep, original, ask, knowledge=False):
    """모양과 표현을 통과하면 사실검증부에 대사의 사실을 묻는다."""
    problems = check(ep, original, knowledge)
    if problems:
        return problems
    facts = {"안내": "블록 마을을 배경으로 한 상황극 대본입니다. 악당이 나타나는 일, 인물의 직업과 월급, 옛날 사연, 물건값의 비유, 착각했다가 바로 고쳐지는 대사는 지어낸 이야기이므로 문제 삼지 않습니다. 제도와 숫자 설명만 봅니다.",
             "summary": ep["summary"], "todo": ep["todo"], "lines": [{"who": l["who"], "text": l["text"], **{k: l[k] for k in ("big", "small", "board", "letter") if k in l}} for l in ep["lines"]]}
    return fact_desk.review(facts, original, ask)
