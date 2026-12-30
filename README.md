# 내 생에 경제

공공기관 경제 발표를 매일 쉬운 해설, 퀴즈 3종, 생애주기별 안내로 바꿔 발행하는 무료 정적 사이트입니다.

## 부서

| 부서 | 하는 일 | 코드 |
|---|---|---|
| 뉴스분석부 | 발표를 고르고 사실만 정리 | `newsroom/news_desk.py`, `prompts/news_desk.md` |
| 웹운영부 | 쉬운 해설, 퀴즈 3종, 생애주기 안내, 발행 | `newsroom/web_desk.py`, `prompts/web_desk.md`, `site/` |
| 사실검증부 | 완성된 글을 원문과 다시 대조 | `newsroom/fact_desk.py`, `prompts/fact_desk.md` |
| 준법감시부 | 승인한 출처, 이용허락, 베껴 쓰기, 개인정보 확인. 저작권 정책 변경 감시 | `newsroom/legal_desk.py`, `docs/legal.md` |
| 운영관리부 | 자료 창고, 재시도, 실행 기록, 실패 알림 | `newsroom/ops_desk.py`, `.github/workflows/daily.yml` |

`PUBLISH`를 켜면 매일 한국시간 오전 7시 23분에 시작하고, 실패하면 10시 23분과 오후 1시 23분에 이어서 다시 합니다. 마지막까지 실패하면 저장소 Issues에 알림이 생기고 사이트는 지난 호를 유지합니다.
말투나 고르는 기준은 `newsroom/prompts/`의 업무 지시서만 고치면 바뀝니다.

## 처음 한 번만

1. 저장소는 **Public**으로 둡니다. 무료 계정의 Pages와 무료 Actions에 필요합니다.
2. Settings > Secrets and variables > Actions > Secrets에 `GEMINI_API_KEY`를 추가합니다.
3. Actions > 매일 발행 > Run workflow로 시험합니다. 글만 만들어 저장하고 공개하지는 않습니다. 오늘 호가 이미 있으면 쉽니다. `시험만 하기`를 고르면 오늘 호가 있어도 전 과정을 돌리고, 결과는 실행 기록에만 남깁니다.

## 공개하기

`docs/legal.md`의 확인을 마친 뒤에 합니다.

1. Settings > Pages > Source에서 **GitHub Actions**를 고릅니다.
2. Settings > Secrets and variables > Actions > **Variables**에 이름 `PUBLISH`, 값 `on`을 추가합니다. 이때부터 매일 자동으로 발행합니다.
3. Actions > 매일 발행 > Run workflow로 바로 공개합니다.

멈추려면 `PUBLISH`를 `off`로 바꿉니다. 이미 공개된 사이트를 내리려면 Settings > Pages에서 Unpublish site를 누릅니다.

## 비용이 들지 않게

- Google AI Studio에서 **결제를 연결하지 않은 프로젝트**의 키를 쓰세요. 결제를 연결하면 한도를 넘을 때 요금이 나올 수 있습니다. 연결하지 않으면 멈추기만 합니다.
- 하루 요청은 보통 7번, 세 건을 모두 두 번씩 다시 쓰면 19번입니다(접속 재시도 제외). 무료 모델이 붐비거나 한도에 닿으면 다음 무료 모델로 넘어갑니다. 한도는 프로젝트 단위이므로 moneysense-v2와 다른 프로젝트의 키를 권합니다.
- 무료 등급에 보낸 내용은 Google의 제품 개선에 쓰일 수 있습니다. 공개 발표문만 보내며 개인정보는 보내지 않습니다.

## 출처를 늘릴 때

`newsroom/sources.py`의 `FEEDS`에 추가합니다. `newsroom/legal_desk.py`의 `APPROVED`에도 등록해야 합니다. 추가하기 전에 그 기관의 저작권 정책을 확인하세요. 2026-12-29에 확인한 내용입니다.

| 기관 | 상태 |
|---|---|
| 재정경제부 | 사용 중. 공식 RSS 제공, 문서에 공공누리 제1유형 표시 |
| 정책브리핑 | 제외. 2026-07-01 권리 보호를 이유로 RSS 중단 |
| 한국은행 | 제외. 공공데이터 목록 밖의 자료는 사전 승인 없이 링크만 가능 |
| 금융위원회 | 제외. RSS 점검 중이고, 수익을 얻는 이용은 사전 협의 필요 |
| 언론사 | 제외. 기사 저작권과 RSS 이용 제한 |

## 직접 해보기

```bash
python -m unittest discover -s tests
```

```bash
python -m http.server 8000 -d site
```

## 마케팅 회사 (숏폼)

`marketing/`에서 블록 캐릭터 숏폼을 만듭니다. 매일 아침 7시 23분과 7시 53분쯤 한 편씩, 하루 두 편이 자동으로 만들어집니다. 주인이 승인한 영상만 유튜브와 인스타그램에 올리고 `marketing/posted.json`에 적습니다. 사이트를 열면 `marketing/site.json`의 `open`을 `true`로 바꿉니다. `episodes/`의 써 둔 대본(`008-이름.json`처럼 번호로 시작하는 파일)을 차례로 쓰고, 다 쓰면 AI가 금융 상식으로 새로 씁니다. 심의를 통과하지 못한 날은 영상이 없습니다. 멈추려면 Actions > **숏폼 만들기** > ⋯ > Disable workflow를 누릅니다.

직접 만들 때는 Actions > **숏폼 만들기** > Run workflow에서 `daily`(써 둔 대본 다음 편), `auto`(최신 뉴스), `know:복리`(금융 상식), 또는 이미 있는 대본 이름을 넣습니다. 결과는 Releases의 비공개 초안 '숏폼 보관함'에 저장되고, 자동으로 게시하지 않습니다.

팀 명부는 `marketing/company/teams.json`, 팀별 기준은 `marketing/company/TEAMS.md`에 있습니다.

| 팀 | 직원 | 파일 |
|---|---|---|
| 기획·제작팀 | 편성 담당, 제작 진행, 보관·기록 담당 | `company/__main__.py`, `.github/workflows/shorts.yml`, `posted.json` |
| 조사팀 | 트렌드 조사원, 흥행 분석가, 영상 관람원, 성과 분석가 | `company/trend_desk.py`, `company/research_desk.py`, `company/watch_desk.py`, `company/stats_desk.py` |
| 시나리오팀 | 작가 3명, 대본 작가, 이야기 감독, 이야기 평론가 2명 | `company/WRITER.md`, `company/script_desk.py`, `company/prompts/story_editor.md` |
| 연출팀 | 감독, 콘티 작가, 스크립터 | `stage.js`, `render.mjs`, `studio/continuity.py` |
| 미술팀 | 무대 디자이너, 의상·분장 담당, 소품 담당 | `stage.js`, `film.js` |
| 촬영·조명팀 | 촬영감독, 조명감독, 색보정 담당 | `stage.js`, `film.js` |
| 연기팀 | 입모양 담당, 표정 담당, 동작 담당 | `audio/lips.py`, `film.js`, `stage.js` |
| 특수효과팀 | 날씨 담당, 빛·먼지 담당, 화면 합성 담당 | `stage.js`, `film.js` |
| 음향팀 | 성우부 (목소리 7개), 작곡팀, 효과음팀, 현장음팀, 믹싱팀, 발음 검사원, 청음 평론가 | `sound.py`, `audio/score.py`, `audio/foley.py`, `audio/ambience.py`, `audio/mixer.py`, `listen.py`, `audio/critic.py` |
| 편집팀 | 컷 편집자, 박자 검사원, 자막 담당, 번역 담당 | `stage.js`, `studio/editing.py`, `studio/screening.py` |
| 화면기술팀 | 렌더링 담당, 화면 검사원, 마감 담당 | `render.mjs`, `studio/picture.py` |
| 시사·평론팀 | AI 관객 3명, 화면 평론가, 연기 평론가, 편집 평론가 | `studio/screening.py` |
| 심의·법무팀 | 사실 검사원, 표현 심의원, 이용 허락 담당 | `newsroom/fact_desk.py`, `company/review_desk.py`, `audio/samples/LICENSES.md` |
| 배급·마케팅팀 | 표지 담당, 유튜브 담당, 인스타 담당 | `stage.js`, `company/channel_desks.py` |

완성되면 Actions **검수와 시사회**(`python -m studio 이름 --screen`)가 검수표(`이름.check.md`), 컷 모음 그림, 표지 후보, 자막 파일(한국어, 영어, 일본어)을 만들어 보관함에 함께 넣습니다.

선택 설정: 비밀값 `YOUTUBE_API_KEY`(무료). Actions > **유튜브 연결 확인**으로 시험할 수 있습니다. 없으면 트렌드조사부는 교본만 쓰고 성과분석부는 쉽니다.
목소리는 Supertonic 3(OpenRAIL-M)로 만들며, AI로 만들었다는 표시를 지우면 안 됩니다. 글꼴은 Jua(OFL), 3D는 Three.js(MIT)입니다. 악기와 효과음은 모두 CC0 음원이고 출처는 `marketing/audio/samples/LICENSES.md`에 있습니다.
소리만 빨리 들어 보려면 Actions > **소리만 만들어 듣기**를 씁니다.
