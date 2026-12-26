# 왕님이야기 Wii 한글패치

Wii 일본판 **왕님이야기(王様物語, Little King's Story, RO3J99)**용 비공식 한국어 패치입니다. 대사, 메뉴, 그림 글자와 동영상 자막을 한국어로 바꿨습니다. 모든 문장은 직접 번역했습니다. 현재 배포판은 **v1.0 (2026-12-26)**입니다.

[패치 다운로드](https://github.com/snake759494/ousama-monogatari-wii-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에 첨부한 파일은 한글패치 **Ousama_Monogatari_Wii_KO_v1.0.xdelta** 하나입니다. 원본·완성 ISO, 게임에서 추출한 파일, 일본어 원문, 글꼴 파일과 외부 실행 파일은 넣지 않았습니다.

![타이틀](docs/images/title.jpg)

## 게임 소개

『왕님이야기』(王様物語)는 마벨러스 엔터테인먼트가 2009년 9월 3일 일본에서 발매한 Wii용 게임입니다. 해외에는 『Little King's Story』라는 제목으로 나왔습니다. 신비한 왕관을 주운 소년 코로보가 작은 나라의 왕이 되어, 빈둥거리는 국민에게 직업을 주고 행렬을 이끌며 나라를 넓혀 갑니다. 보물을 찾고, 건물을 짓고, 이웃 나라의 별난 왕들과 싸워 세계 통일을 노립니다. 장르명은 「왕국 와글와글 RPG」입니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | RO3J99 |
| 원본 형식 | 수정되지 않은 일본판 Wii 디스크 ISO (4,699,979,776 바이트) |
| **원본 ISO MD5** | `5c541821de34de5b95ea409e0de3b695` |
| 원본 ISO SHA-1 | `397857145adf73206830724f6f410c24f510aa04` |
| 원본 ISO SHA-256 | `c59b027ba5d1ea717d43d9894fafd6c9283342d1ec930f97ee9f614c8501c38f` |
| (참고) 작업에 쓴 RVZ의 MD5 | `e1cae883eb8033ecaa2c46633314d452` |
| xdelta 파일 크기 | 94,488,767 바이트 |
| xdelta SHA-256 | `1828ee884bf970054e02ba479283ba77b9e6d9c96e87d56b58c4ddf6d8196638` |
| 결과 ISO 크기 | 4,699,979,776 바이트 |
| 결과 ISO MD5 | `c965fe096b55b0e7f304c35686b56db0` |
| 결과 ISO SHA-256 | `35d63bd9bd9288f7b759cdae9a34c943eea11800855ba9352f6067a60f108409` |

원본 게임 파일은 사용자가 직접 준비해야 합니다. 파일 이름보다 위 표의 크기와 해시가 맞는지가 중요합니다.

## 적용 방법

1. 원본이 RVZ·WBFS 등이면 Dolphin 게임 목록에서 우클릭 → **파일 변환** → 형식 **ISO**로 바꿉니다. "쓰레기 데이터 제거"는 끄세요. 켜면 해시가 달라집니다.
2. 원본 ISO의 MD5가 위 표와 같은지 확인합니다.
   ```powershell
   Get-FileHash -Algorithm MD5 -LiteralPath '.\Ousama Monogatari (Japan).iso'
   ```
3. xdeltaUI의 **Apply Patch**에서 **Patch**에 xdelta 파일, **Source File**에 원본 ISO, **Output File**에 새 이름(예: `Ousama Monogatari (Korean).iso`)을 지정하고 적용합니다. 명령줄에서는 다음과 같습니다.
   ```powershell
   .\xdelta3.exe -d -s '.\Ousama Monogatari (Japan).iso' '.\Ousama_Monogatari_Wii_KO_v1.0.xdelta' '.\Ousama Monogatari (Korean).iso'
   ```
4. 만들어진 ISO를 Dolphin에서 실행합니다. 원하면 다시 RVZ로 바꿔 보관해도 됩니다.

원본판에서 만든 상태저장(세이브 스테이트)은 쓰지 마세요. 게임 ID는 원본과 같습니다.

## 한글화 범위

- **대사·이야기:** 이벤트 대사, 국민과 대신들의 대화, 내레이션, 편지, 퀘스트, 도감과 물건 설명 등 약 9,300문장
- **메뉴:** 저장·왕국 정보·왕국 플랜·소지품·조작 설명 등 모든 메뉴와 안내
- **그림 글자:** 메뉴, 칠판, 스트랩 안내 등의 글자 그림 48장을 원본의 위치와 크기를 재서 다시 그림
- **동영상:** 오프닝과 이벤트 영상에 한글 자막 추가
- **타이틀·오프닝 로고:** 원본 로고는 가리지 않고 아래에 작은 한글 「왕님이야기」 추가
- **Wii 공통 화면:** HOME 메뉴, 저장 데이터 설명, 디스크 오류와 리모컨 연결 안내

### 그대로 둔 것

- 음성과 음악
- 스태프롤 등 원본부터 영문인 글자
- 타이틀 로고 원본과 저작권 표기

## 확인 범위와 알려진 한계

- 스크립트가 들어 있는 이벤트 317개를 에뮬레이터에서 하나씩 띄워 확인했습니다. 진행 조건 때문에 바로 끝나는 이벤트의 대사(1,206쪽)는 시험용으로 다른 장면에 옮겨 넣어 실제 게임 화면에서 확인했습니다.
- 처음부터 엔딩까지 순서대로 이어서 플레이한 것은 아닙니다. 특정 진행 상황에서만 나오는 일부 메뉴와 도감은 파일 검사로만 확인했습니다.
- Dolphin에서 시험했습니다. 실제 Wii 본체에서는 시험하지 않았습니다.

문제를 발견하면 이슈로 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![오프닝 로고](docs/images/opening.jpg)<br>오프닝 로고 | ![이야기 영상 자막](docs/images/castle.jpg)<br>이야기 영상 자막 |
| ![공주님을 구출한 장면](docs/images/princess.jpg)<br>공주님을 구출한 장면 | ![뭐든지 대신 리암의 교실](docs/images/teacher.jpg)<br>뭐든지 대신 리암의 교실 |
| ![신의 메모 — 보스전 규칙 안내](docs/images/memo.jpg)<br>신의 메모 — 보스전 규칙 안내 | ![퀘스트 표창장](docs/images/award.jpg)<br>퀘스트 표창장 |
| ![보물 지도](docs/images/treasure.jpg)<br>보물 지도 | ![수수께끼의 해독표](docs/images/note.jpg)<br>수수께끼의 해독표 |
| ![텔레비전 나라 안내](docs/images/tv.jpg)<br>텔레비전 나라 안내 | ![코로보 왕의 방](docs/images/room.jpg)<br>코로보 왕의 방 |
| ![옵션](docs/images/option.jpg)<br>옵션 |  |

## 재빌드

[docs/BUILD.md](docs/BUILD.md)를 참고하세요.
