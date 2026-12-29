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
