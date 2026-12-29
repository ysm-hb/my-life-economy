"""3부서 - 사실검증부: 글쓴이와 별도로 원문과 글을 대조한다. 숫자 검사로 못 잡는 틀린 설명을 찾는다."""
import json

from .common import prompt


def review(story, source, ask):
    """문제 목록. 비어 있으면 통과. 답의 모양이 이상하면 통과시키지 않는다."""
    answer = ask(prompt("fact_desk", story=story, source=source[:9000]))
    found = answer.get("problems") if isinstance(answer, dict) else answer or None  # 지적 목록만 바로 답할 때도 있다. 빈 답은 통과로 보지 않는다
    if not isinstance(found, list):
        return ["사실검증 결과를 읽을 수 없습니다"]
    whole = json.dumps(story, ensure_ascii=False)
    problems = []
    for item in found:
        if not isinstance(item, dict):
            return ["사실검증 결과를 읽을 수 없습니다"]
        quote, reason = str(item.get("quote", "")).strip(), str(item.get("reason", "")).strip()
        if item.get("verdict") == "ok":  # 살펴보니 맞다고 스스로 적은 항목
            continue
        # 글에 없는 문장을 문제 삼은 지적은 검증부의 착각이므로 버린다.
        if quote and json.dumps(quote, ensure_ascii=False)[1:-1] in whole:
            problems.append(f"원문과 맞지 않음: “{quote}” ({reason})")
    return problems
