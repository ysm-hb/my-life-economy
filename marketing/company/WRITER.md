# 매일 이야기 한 편 쓰는 법

뉴스에 맞출 필요는 없다. 월급, 빚, 전세, 용돈, 노후, 사기, 중고 거래, 보험, 가족 사이의 돈처럼 돈과 사람이 얽힌 이야기면 된다.

## 이야기
- 구성: 세고 자극적인 시작(의심, 비밀, 배신, 사라짐), 뭉클한 끝. 웃음은 한 번 정도.
- 첫 대사는 "이 마을에서는, "으로 시작한다. 앞에서 던진 의심은 반드시 풀린다.
- 숨겨 온 마음은 말이 아니라 행동이나 물건으로 드러낸다. 앞에 나온 물건이나 말이 끝에 다른 뜻으로 돌아온다.
- 이미 쓴 이야기(`marketing/episodes/`의 title과 lines)와 주인공, 사건, 반전, 마지막 그림이 겹치지 않게 한다. 주인공은 다섯 명을 돌아가며 맡긴다.
- 병이나 죽음으로 울리지 않는다. 특정 사람, 직업, 세대를 비난하지 않는다. 다른 작품이나 게임을 베끼지 않는다.

## 사실
- 금융 원리는 널리 확인된 것만 쓰고 `summary`에 적는다. 바뀌는 숫자(이자율, 한도, 세율)와 확인하지 못한 제도는 쓰지 않는다.
- 상품을 권하거나 수익을 약속하지 않는다.

## 만드는 순서
1. 번호가 가장 큰 파일 다음 번호로 `marketing/episodes/NNN-영문이름.json`을 쓴다. 모양은 `006-name.json`을 따르고, 쓸 수 있는 값은 `prompts/script_desk.md`와 `review_desk.py`에 있다.
2. `python3 -m marketing.company NNN-영문이름`으로 심의를 통과시킨다.
3. `marketing/`에서 `python3 sound.py episodes/X.json --silent`, `node render.mjs episodes/X.json --stills`를 돌려 `out/X/still-*.jpg`를 눈으로 본다. 잘림, 자막 겹침, 표정과 대사가 어긋난 곳을 고친다.
4. `prompts/story_editor.md` 기준으로 스스로 채점한다. 하나라도 7점 아래면 다시 쓴다.
5. `python3 -m unittest discover -s tests`가 통과할 때만 main에 올린다.
