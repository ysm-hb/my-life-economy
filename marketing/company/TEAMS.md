# 팀별 작업 지침

팀 명부는 `teams.json`에 있습니다. 여기에는 팀마다 지킬 기준만 적습니다. 공개된 무료 스킬을 읽고 우리 영상에 맞는 것만 골라 우리 말로 다시 썼습니다. 출처는 맨 아래에 있습니다.

## 시나리오팀
- 장면마다 다섯 가지를 한 문장으로 말할 수 있어야 한다: 원하는 것, 막는 것, 누가 어디에 섰는지, 어디를 보게 할지, 얼마나 머물지.
- 5~10초마다 관객이 새로 받는 것이 하나 있어야 한다. 앞 토막과 같은 감정이면 하나를 지운다.
- 가장 센 순간과 마지막 그림은 따로 정한다.
- 감정의 이름을 쓰지 않는다. "슬프다" 대신 몸이 하는 일을 쓴다.

## 연출팀
- 사람을 먼저 세우고 카메라는 나중에 둔다. 다가가는 사람이 무언가를 원하는 사람이고, 가만히 있는 사람이 힘을 가진 사람이다.
- 거리는 말이다. 한 장면에서 거리가 크게 바뀌는 일은 한 번만 쓴다.
- 새 장소에서는 누가 어디 있는지 보이는 컷이 하나 있어야 한다.
- 그리기 전에 `node render.mjs episodes/이름.json --board`로 모든 컷을 한 장에서 본다.
- 이어짐 목록: 숫자, 손에 든 물건, 옷과 젖은 정도, 상처와 눈물, 빛의 방향, 때, 날씨, 문의 위치, 보는 방향.

## 미술팀
- 크고 밋밋한 면을 두지 않는다. 바탕색, 얼룩, 모서리 때를 겹친다.
- 장소를 말해 주는 소품을 둔다. 이야기에 쓰이지 않는 빛나는 물건은 두지 않는다.
- 모자와 머리카락은 눈과 눈썹을 가리지 않는다.

## 촬영·조명팀
- 한 컷에 움직임은 하나만. 마음이 바뀌면 다가가고, 혼자가 되면 물러나고, 이미 센 연기는 가만히 둔다.
- 빛은 기분이 아니라 나오는 곳으로 정한다(창문, 가로등, 해). 밤에는 따뜻한 불빛을 네 개 이상 둔다.
- 뒤에서 오는 빛으로 사람을 배경에서 떼어 놓고, 눈에는 반짝임을 꼭 넣는다.
- 한 장면 안에서 해가 있는 쪽을 바꾸지 않는다.

## 연기팀
- 입은 실제 목소리를 따른다. ㅁ, ㅂ, ㅍ에서는 다문다.
- 큰 동작 앞에는 반대로 움츠리는 짧은 준비가 있고, 뒤에는 살짝 지나쳤다 돌아온다.
- 관절은 `motion.js`가 맡는다. 새 동작은 `arm(사람, 팔, 앞뒤, 벌림, 팔꿈치)`로 쓰고, 걷기는 `stride`로 간 거리에 발을 맞춘다. 무릎을 쓰지 않고 몸만 내리지 않는다.
- 손짓은 말에 힘이 들어갈 때 한 번 바뀌고 머문다. 계속 흔들지 않는다.
- 듣는 사람도 숨 쉬고, 눈을 깜빡이고, 고개를 끄덕인다. 굳어 있는 사람이 없어야 한다.

## 특수효과팀
- 효과는 이야기의 단서일 때만 크게 쓴다. 얼굴과 글자를 가리면 줄인다.
- 떠다니는 먼지와 빛줄기는 눈에 띄지 않을 만큼만 넣는다.

## 편집팀
- 평균 컷은 1.8초 이하. 짧은 컷을 많이, 긴 컷을 조금. 가장 센 순간은 평균의 두 배쯤 머문다.
- 자르는 까닭은 하나여야 한다: 동작, 시선, 소리, 생각, 충격. 까닭을 못 대면 자르지 않는다.
- 첫 장면은 그 자체로 표지가 될 만해야 하고, 첫 3초 안에 화면이 바뀌어야 한다.
- 가장 큰 순간 바로 앞에 조용히 멈추는 때를 하나 둔다.

## 음향팀
- 현장음은 장면이 바뀔 때만 바뀐다. 컷마다 끊지 않는다.
- 크기 순서는 말, 사건 소리, 몸 소리, 음악, 현장음이다. 완성본은 -14 LUFS, 가장 큰 순간은 -1 dBTP.
- 조용한 순간을 한 편에 한 번 정해 둔다.

## 화면기술팀, 시사·평론팀
- `python -m studio 이름 --screen`이 검수표를 만든다.
- 평론가는 자기 분야만 본다. 만든 까닭은 알려 주지 않는다.
- AI 관객의 의견은 실제 사람의 반응이 아니다. 문제를 찾는 데만 쓰고 조회수를 짐작하는 데 쓰지 않는다.
- 같은 문제를 두 명 이상이 말하면 고친다. 고친 뒤 끝없이 다시 채점하지 않는다.

## 심의·법무팀, 배급·마케팅팀
- 이용 조건을 모르는 소리, 그림, 글꼴은 쓰지 않는다.
- 표지는 얼굴 하나, 짧은 글자 하나. 영상에 없는 일을 표지에 넣지 않는다.

## 배운 무료 스킬
| 스킬 | 이용 조건 | 배운 팀 |
|---|---|---|
| [DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL) | MIT | 연출, 촬영·조명, 편집, 음향 |
| [cinematic-skills](https://github.com/AustinZ21/cinematic-skills) | MIT | 촬영, 편집 |
| [shorts-studio-skills](https://github.com/fahniazz/shorts-studio-skills) | MIT | 연기, 미술, 평론 |
| [motion-video-kit](https://github.com/echris6/motion-video-kit) | MIT | 화면기술, 평론 |
| [bang-motion](https://github.com/bangtutorial/bang-motion) | MIT | 도표·쪽지, 연출: 발표 자료처럼 화면을 갈아 끼우지 않고 한 세계에서 이어 가기 |
| [data-animation-skills](https://github.com/iart-ai/data-animation-skills) | MIT | 한 장 표: 멈춘 화면부터 완성하고, 중요한 차례로 드러내기 |
| [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) | MIT | 따라잡기 연구: 조회수를 그 채널의 보통 편과 견주기, 계정관리: 고칠 것 하나만 고르기 |
| [youtube-skills](https://github.com/sergebulaev/youtube-skills) | MIT | 제목 연구: 제목과 첫 3초가 같은 약속을 지키기 |
| [feynman-tutor](https://github.com/koukekoukej-glitch/feynman-tutor) | MIT | 뉴스 단어 교육: 배우는 사람이 직접 설명하게 하고 막히는 곳을 묻기 |
| [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | MIT | 단골 만들기: 프로필은 3초 안에 더 볼 까닭을 주는 곳, 고정 영상 세 개 |
| [viral-teardown-testing](https://github.com/SaifMHAlrefay/viral-teardown-testing) | MIT | 실험, 눈길 붙잡기: 숫자 읽는 차례, 한 번에 하나만 바꾸기 |
| [visual-skills](https://github.com/smixs/visual-skills) | CC BY 4.0 | 시나리오, 편집 |

visual-skills 저작자 표시: Serge Shima — github.com/smixs/visual-skills (원칙을 요약하고 고쳐 씀).

글과 코드를 옮겨 오지 않았고, 배운 원칙을 우리 기준으로 고쳐 썼습니다.
