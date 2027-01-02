"""유튜브관리부와 인스타관리부: 올릴 때 그대로 붙여 넣을 제목, 설명, 태그와 확인표를 만든다.
AI 대신 심의를 통과한 대본의 문장만 써서 새로운 오류가 끼어들지 않게 한다. 실제 게시는 사람이 한다."""
import json
from pathlib import Path

TITLE_TAIL = "| 이 마을에서는"
YOUTUBE = "UCaHFqeehykKCHFVrONiXLwQ"  # 유튜브 채널 ID (전용 채널)
INSTAGRAM = "mylife_economy"
OPEN = json.loads((Path(__file__).resolve().parent.parent / "site.json").read_text("utf-8"))["open"]  # 사이트가 열리기 전에는 링크를 안내하지 않는다
SITE = "https://ysm-hb.github.io/my-life-economy/"
CAST = "김도윤(학생), 윤수빈(사회초년생), 정민재(결혼·육아기), 최영수(중장년), 한순자(은퇴·노년기)"
ASK = "여러분은 다섯 명 중 누구와 가장 가까우세요?"
MORE = f"더 많은 정보는 '내 생에 경제' (채널 프로필 링크)\n{SITE}" if OPEN else "블록 마을의 새 이야기가 매일 올라와요. 구독하고 다음 편을 기다려 주세요."
PINNED = "나이대별로 무엇이 달라지는지는 프로필 링크에 정리해 두었어요." if OPEN else "여러분 이야기도 댓글로 들려주세요."
INSTA_MORE = "자세한 내용은 프로필 링크 '내 생에 경제'에서 볼 수 있어요." if OPEN else "블록 마을의 새 이야기가 매일 올라와요. 팔로우하고 다음 편도 만나요."
REPLIES = """- 개인 사정을 묻는 댓글: "사람마다 조건이 달라요. 담당 기관이나 전문가에게 확인하시는 게 정확해요."
- 틀렸다는 댓글: 원문을 먼저 확인합니다. 맞는 지적이면 감사 인사와 고친 내용을 고정 댓글로 남기고, 큰 오류면 영상을 내립니다.
- 투자나 대출 상품을 묻는 댓글: "특정 상품은 추천하지 않아요."
- 주민번호, 연락처, 계좌가 적힌 댓글: 바로 지웁니다."""


def credit(ep):
    s = ep.get("source")
    if not s:
        return ep["disclaimer"]
    return f"출처: {s['org']}, {s['title']} ({s['date'].replace('-', '.')}, {s['license']})\n{s['url']}"


def cinema(ep):
    """클리셰 극장은 다른 계정에 올리므로 '내 생에 경제' 안내를 넣지 않는다"""
    if ep.get("lang") == "en":
        return f"""# {ep['title']}

**Title**
```
{ep['upload']}
```
**Description**
```
{ep['summary']}

{ep['ask']}
Story and voices made with AI. All characters and events are fictional.

{ep['hashtags']}
```
**Pinned comment**
```
{ep['pin']}
```
"""
    tags = "\n".join(f"{l['tag'][0]}. {l['tag'][1]}" for l in ep["lines"] if l.get("tag"))
    about = f"이 영상에 나온 클리셰\n{tags}\n\n" if tags else ""
    return f"""# {ep['title']}

**제목**
```
{ep['title']} | {ep['end']['lines'][1]}
```
**설명**
```
{ep['summary']}

{about}{ep.get('ask', '몇 개 맞혔나요? 다음 영화는 댓글로 골라 주세요.')}
AI로 만든 이야기와 목소리입니다. 인물과 사건은 모두 지어낸 것입니다.

{ep.get('hashtags', '#클리셰 #공포영화 #koreanhorror')}
```
"""


STUDY_MORE = "은행 면접까지 30일, 매일 경제뉴스를 같이 공부해요."


def study(ep):
    """경제뉴스 공부 편: 뜻, 할 일, 근거를 그대로 적는다"""
    facts = "\n".join(f"- {f['source']} ({f['checked'].replace('-', '.')} 확인) {f['url']}".rstrip() for f in ep["facts"])
    body = f"""{ep['summary']}

✔ 오늘 확인할 것: {ep['todo']}
💬 {ep['ask']}

{STUDY_MORE}"""
    note = "AI로 만든 영상과 목소리예요. 일반적인 경제 공부 자료이고 대출, 투자 권유가 아니에요."
    word = ep["word"].replace(" ", "")
    return f"""## 유튜브 쇼츠

**제목**
```
{ep.get('headline', ep['title'])} | 은행 면접 D-{ep['day']}
```
**설명**
```
{body}

근거
{facts}
{note}

#경제뉴스 #{word} #은행취업
```
**고정 댓글**
```
{ep['ask']} 다음 단어는 {(w := ep['next'].split(': ')[-1])}{'이에요' if (ord(w[-1]) - 0xAC00) % 28 else '예요'}.
```

## 인스타그램 릴스

**본문**
```
{ep.get('headline', ep['title'])}

{body}

근거: {ep['disclaimer'].removeprefix('자료: ')}
{note}

#경제뉴스 #경제공부 #{word} #은행취업 #내생에경제
```
**올릴 때 확인**
- [ ] `facts`의 숫자가 오늘도 그대로인지 공식 자료에서 다시 보기
- [ ] 유튜브 '변경되거나 합성된 콘텐츠'는 예, 인스타그램 AI 라벨은 켜기
"""


def sheet(ep):
    """한 장 표: 화면의 표를 글로도 적어 저장하고 찾아보기 쉽게 한다"""
    table = "\n".join(f"{a} → {b}" for a, b in ep["sheet"]["rows"])
    facts = "\n".join(f"- {f['source']} ({f['checked'].replace('-', '.')} 확인) {f['url']}".rstrip() for f in ep["facts"])
    note, word = "AI로 만든 영상과 목소리예요. 일반적인 경제 공부 자료이고 대출, 투자 권유가 아니에요.", ep["word"].replace(" ", "")
    follow = "📌 저장해 두고 내 줄을 찾아보세요. 매일 낮 12시에 돈 계산표가 한 장씩 올라와요."
    if ep["sheet"].get("guess"):  # 정답은 영상에서 보게 하고, 글에는 스포일러를 마지막에 둔다
        rows, hot = ep["sheet"]["rows"], ep["sheet"]["hot"]
        table = "\n".join(f"{a} → {'영상에서 맞혀 보세요' if i == hot else b}" for i, (a, b) in enumerate(rows)) + f"\n\n정답: {rows[hot][0]} {rows[hot][1]}"
    body = f"{ep['summary']}\n\n{table}\n({ep['sheet']['note']})\n\n✔ {ep['todo']}\n💬 {ep['ask']}\n{follow}"
    return f"""## 유튜브 쇼츠

**제목**
```
{ep['title']} #shorts
```
**설명**
```
{body}

근거
{facts}
{note}

#경제공부 #{word} #돈공부
```

## 인스타그램 릴스

**본문**
```
{ep['title']}

{body}

{ep['disclaimer']}
{note}

#경제공부 #{word} #돈공부 #사회초년생 #내생에경제
```
**올릴 때 확인**
- [ ] `facts`의 숫자가 오늘도 그대로인지 공식 자료에서 다시 보기
- [ ] 유튜브 '변경되거나 합성된 콘텐츠'는 예, 인스타그램 AI 라벨은 켜기
"""


def youtube(ep):
    return f"""## 유튜브 쇼츠

**제목**
```
{ep['title']} {TITLE_TAIL}
```
**설명**
```
{ep['summary']}

오늘 할 일: {ep['todo']}

{MORE}

나오는 사람들: {CAST}
{credit(ep)}
AI로 만든 이야기와 목소리입니다. 세금, 법률, 투자 조언이 아니며 중요한 결정 전에는 원문을 확인하세요.

#경제상식 #내생에경제 #이마을에서는
```
**고정 댓글**
```
{ep.get('ask', ASK)} {PINNED}
```
**올릴 때 확인**
- [ ] 표지는 함께 받은 jpg로 고르기
- [ ] 시청자층: 어른까지 보는 경제 정보라 보통 '아동용 아님'. 유튜브 기준을 읽고 직접 고르기
- [ ] 변경되거나 합성된 콘텐츠 질문: 현실처럼 보이는 장면은 없지만 AI 목소리를 썼으니 '예'로 표시하기
"""


def instagram(ep):
    return f"""## 인스타그램 릴스

**본문**
```
{ep['title']}

{ep['summary']}

✔ 오늘 할 일: {ep['todo']}
{ep.get('ask', ASK)}

{INSTA_MORE}

{credit(ep).splitlines()[0]}
AI로 만든 이야기와 목소리예요. 조언이 아니니 중요한 결정 전에는 원문을 확인하세요.

#경제상식 #경제공부 #사회초년생 #생활경제 #내생에경제
```
**스토리에 올릴 말**
```
{ep['lines'][0]['text']} 궁금하면 릴스로!
```
**올릴 때 확인**
- [ ] 표지는 함께 받은 jpg로 고르기 (프로필에서는 가운데만 보임)
- [ ] AI 라벨 켜기
- [ ] 인스타그램 음악은 덧붙이지 않기. 영상에 직접 만든 음악이 들어 있음
"""


def run(ep):
    if ep.get("channel") == "cinema":
        return cinema(ep)
    print("[유튜브관리부] [인스타관리부] 게시 꾸러미를 만들었습니다.")
    if ep.get("format") == "sheet":
        return f"# {ep['title']}\n\n{sheet(ep)}\n## 댓글 답변 기준\n{REPLIES}\n"
    if ep.get("format") == "study":
        return f"# {ep['title']}\n\n{study(ep)}\n## 댓글 답변 기준\n{REPLIES}\n"
    return f"# {ep['title']}\n\n올릴 곳: https://www.youtube.com/channel/{YOUTUBE} , https://www.instagram.com/{INSTAGRAM}/\n\n{youtube(ep)}\n{instagram(ep)}\n## 댓글 답변 기준\n{REPLIES}\n"
