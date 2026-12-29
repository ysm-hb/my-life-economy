"""검수 담당: AI가 쓴 글을 그대로 믿지 않고 기계로 확인한다. 문제 목록이 비어야 발행된다."""
import re

STAGES = ["student", "starter", "family", "midlife", "senior"]
QUIZ_TYPES = ["ox", "choice", "scenario"]

# 투자 권유·수익 보장으로 읽힐 수 있는 표현
BANNED = [
    r"매수하(?:세요|십시오|자)", r"매도하(?:세요|십시오|자)", r"(?:주식|종목|코인|펀드|ETF)[을를]?\s*(?:사세요|파세요|사두세요|담으세요)",
    r"추천\s*(?:종목|주)", r"(?:수익|원금)[을이]?\s*보장(?:됩니다|돼요|합니다|해요)", r"무조건\s*(?:오르|내리|이득|수익)",
    r"반드시\s*(?:오르|내리|수익)", r"목표\s*주가", r"대출(?:을)?\s*받아\s*투자하세요",
    r"(?:원금|수익)[이은]?\s*(?:보장되|보장돼)", r"(?:투자|배분|가입|청약|신청)할\s*금액(?:을)?\s*정하",
    r"(?:국채|채권|펀드|주식|예금|적금|보험|연금저축)[에을를]?\s*(?:가입하세요|투자하세요|넣으세요|청약하세요)",
    r"원문|브리프",  # 독자가 볼 수 없는 내부 자료 이름
]
# 금융상품이 나오는 글에서만 막는 평가 표현. 다른 소식의 '안전'은 막지 않는다.
PRODUCT = re.compile(r"국채|채권|펀드|주식|예금|적금|보험|연금저축|ETF")
BANNED_PRODUCT = [
    r"(?:매우|아주|가장|정말)\s*안전", r"안전하게", r"안전한\s*(?:투자|상품|자산|수단|방법|저축)",
    r"(?:확정된|정해진|안정적인|높은)\s*수익[을이]?\s*(?:기대할|얻을|받을|낼)\s*수\s*있", r"자산\s*형성\s*기회",
]
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
UNIT = re.compile(r"\s*(?:%|퍼센트|포인트|bp|천|백|만|억|조|원|달러|배)")


def numbers(text):
    """(정규화한 숫자, 확인이 필요한지). 한 자리 수는 단위가 붙을 때만 확인한다."""
    found = []
    for match in NUMBER.finditer(text):
        value = match.group().replace(",", "").rstrip(".")
        value = str(float(value)) if "." in value else str(int(value))
        if value.endswith(".0"):
            value = value[:-2]
        needs = "." in value or len(value) > 1 or bool(UNIT.match(text, match.end()))
        found.append((value, needs))
    return found


def unsupported_numbers(text, source):
    known = {value for value, _ in numbers(source)}
    # 보도자료의 ’23년, ’26.1월 같은 표기는 2023, 2026과 같은 해로 본다.
    known |= {"20" + year for year in re.findall(r"[’‘'`´](\d{2})(?!\d)|(?<!\d)(\d{2})(?=년)", source) for year in year if year}
    return sorted({value for value, needs in numbers(text) if needs and value not in known})


def _text(problems, where, value, low, high):
    if not isinstance(value, str) or not low <= len(value.strip()) <= high:
        problems.append(f"{where}: {low}~{high}자 글이어야 합니다")
        return ""
    if re.search(r"<[a-zA-Z/!]|https?://", value):
        problems.append(f"{where}: 태그나 링크를 넣을 수 없습니다")
    return value


def _list(problems, where, value, low, high):
    if not isinstance(value, list) or not low <= len(value) <= high:
        problems.append(f"{where}: {low}~{high}개여야 합니다")
        return []
    return value


def _dict(problems, where, value):
    if not isinstance(value, dict):
        problems.append(f"{where}: 항목이 빠졌습니다")
        return {}
    return value


def check_brief(brief, source):
    problems, texts = [], []
    brief = _dict(problems, "brief", brief)
    for key, low, high in [("category", 2, 12), ("what_happened", 20, 500),
                           ("background", 10, 500), ("why_it_matters", 10, 500)]:
        texts.append(_text(problems, key, brief.get(key), low, high))
    for i, fact in enumerate(_list(problems, "facts", brief.get("facts"), 2, 8)):
        texts.append(_text(problems, f"facts[{i}]", fact, 5, 300))
    bad = unsupported_numbers("\n".join(texts), source)
    if bad:
        problems.append("원문에 없는 숫자: " + ", ".join(bad))
    return problems


def check_story(story, source):
    """source: 원문 제목과 본문. 오답 보기는 틀린 내용이므로 숫자·표현 검사에서 뺀다."""
    problems, texts = [], []
    story = _dict(problems, "story", story)

    def take(where, value, low, high):
        text = _text(problems, where, value, low, high)
        texts.append(text)
        return text

    take("title", story.get("title"), 6, 45)
    take("one_line", story.get("one_line"), 10, 120)
    explain = _dict(problems, "explain", story.get("explain"))
    for key in ("what", "analogy", "why"):
        take(f"explain.{key}", explain.get(key), 20, 450)
    for i, term in enumerate(_list(problems, "terms", story.get("terms"), 2, 4)):
        term = _dict(problems, f"terms[{i}]", term)
        take(f"terms[{i}].word", term.get("word"), 1, 25)
        take(f"terms[{i}].meaning", term.get("meaning"), 10, 200)

    stages = _dict(problems, "stages", story.get("stages"))
    if stages and set(stages) != set(STAGES):
        problems.append("stages: 다섯 시기가 정확히 있어야 합니다")
    for name in STAGES:
        stage = _dict(problems, f"stages.{name}", stages.get(name))
        if stage.get("level") not in ("high", "mid", "low"):
            problems.append(f"stages.{name}.level: high, mid, low 중 하나")
        take(f"stages.{name}.impact", stage.get("impact"), 20, 350)
        take(f"stages.{name}.mindset", stage.get("mindset"), 20, 350)
        for i, action in enumerate(_list(problems, f"stages.{name}.actions", stage.get("actions"), 2, 3)):
            take(f"stages.{name}.actions[{i}]", action, 8, 150)

    quizzes = _list(problems, "quizzes", story.get("quizzes"), 3, 3)
    if [q.get("type") if isinstance(q, dict) else None for q in quizzes] != QUIZ_TYPES:
        problems.append("quizzes: ox, choice, scenario 순서로 하나씩 있어야 합니다")
    else:
        for q, count in zip(quizzes, (0, 4, 3)):
            where = f"quizzes.{q['type']}"
            _text(problems, where + ".question", q.get("question"), 10, 250)
            take(where + ".explanation", q.get("explanation"), 15, 400)
            if q["type"] == "ox":
                if not isinstance(q.get("answer"), bool):
                    problems.append(where + ".answer: true 또는 false")
                continue
            options = _list(problems, where + ".options", q.get("options"), count, count)
            for option in options:
                _text(problems, where + ".options", option, 1, 120)
            if len({str(o) for o in options}) != len(options):
                problems.append(where + ".options: 보기가 겹칩니다")
            answer = q.get("answer")
            if type(answer) is not int or not 0 <= answer < count:
                problems.append(where + f".answer: 0~{count - 1} 정수")
            elif options and isinstance(options[answer], str):
                texts.append(options[answer])

    whole = "\n".join(texts)
    bad = unsupported_numbers(whole, source)
    if bad:
        problems.append("원문에 없는 숫자: " + ", ".join(bad))
    for pattern in BANNED + (BANNED_PRODUCT if PRODUCT.search(whole) else []):
        hit = re.search(pattern, whole)
        if hit:
            problems.append(f"쓸 수 없는 표현: {hit.group()}")
    # 개인투자용 국채는 남에게 팔 수 없고 중도환매만 된다. AI가 자주 틀리는 부분이라 따로 막는다.
    if "개인투자용 국채" in whole and re.search(r"사고\s*팔\s*수\s*있", whole):
        problems.append("틀린 설명: 개인투자용 국채는 다른 사람과 사고팔 수 없습니다")
    return problems
