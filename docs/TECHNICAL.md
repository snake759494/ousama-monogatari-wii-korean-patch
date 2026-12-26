# 기술 설명

일본판 RO3J99 디스크를 해석한 내용입니다. 경로는 데이터 파티션의 `files/` 기준입니다.

## 고친 파일

| 대상 | 내용 | 처리 |
| --- | --- | --- |
| `event/message/0/mes_LZ.bin` | 이벤트 대사 | `kbuild.py` |
| `lifesim/TalkMessage/0/npcTalk.pac0` | 마을 사람 대화 | `kbuild.py` |
| `mes/0/*.pac` | 시스템 문구, 인물 이름, 영상 자막 | `kbuild.py` |
| `sys/menuDB/menuDB_6_0.pac`, `questdata4_0.bin` | 메뉴, 도감, 퀘스트·편지 | `kbuild.py` |
| `res/itemDB3_0.pac` | 아이템 이름 | `kbuild.py` |
| `event/script/**/*.vmc0` 37개 | 스크립트 안에 직접 적힌 문장 | `mkvmc.py` |
| `mes/font0.pac`, `mes/res_font_kana.brfnt`, `sys/menuFont/*.brfnt` | 글꼴 | `kbuild.py`, `brfnt.py` |
| `*.brres`·`*.arc` 안의 그림 48장 | 그림 글자, 로고 아래 부제 | `redraw.py`, `strap.py`, `texins.py` |
| `0_movie/Mov_Op.thp`, `Mov_05.thp` | 로고 장면의 한글 부제 | `mkmov.py`, `thp.py` |
| `opening.bnr`, `wii/hbm/data1_0.dat` | 채널 배너·아이콘, HOME 메뉴 | `mksys.py` |
| `sys/main.dol` | 디스크 오류·리모컨 안내 | `mksys.py` |

## 문장

- 언어별 폴더 0~5 가운데 0이 일본어이고 글자는 Shift-JIS입니다. `PCKG` 묶음과 LZ10 압축이 여러 겹으로 들어 있어 `pk.py`가 풀고 다시 묶습니다.
- 한글 1,312자를 주 글꼴의 한자 칸(Shift-JIS 0x889F부터, 뒤쪽 바이트가 0x40·0x5C·0x7C인 칸 제외)에 배정하고, 번역문을 그 코드로 씁니다. 코드표는 빌드할 때마다 번역문에서 다시 만듭니다.
- `<...>` 제어 태그는 원문 그대로 둡니다.
- 퀘스트 편지의 무작위 문구는 원문 SHA-1 앞 16자리를 열쇠로 찾습니다(`text/random.json`). 말투별 어미는 `text/tones.txt`입니다.
- 이벤트 스크립트(`VMC `)는 상수 풀을 위치로 참조하므로, `text/script.json`에 적은 자리에서 원문 길이를 넘지 않게 바꿉니다. 화면에 문장을 찍는 네이티브 함수는 0x2BE입니다. 같은 풀에 있는 동작 이름은 열쇠로 쓰이므로 바꾸면 안 됩니다.

## 글꼴 (BRFNT)

- 메뉴 글꼴은 원본보다 커지면 메모리가 모자라 이름 입력 화면에서 멈춥니다. 그래서 메뉴·퀘스트·오니킹·이름표 글꼴은 쓰는 글자만 담아 원본과 비슷한 크기로 다시 만듭니다.

## 그림과 영상

- 그림은 크기와 형식을 그대로 두고, 바뀐 블록만 다시 부호화합니다.
- 로고는 원본을 가리지 않고 아래에 작은 한글 부제만 넣었습니다. 영상(THP)은 해당 장면의 프레임만 원래 프레임 크기 안에서 다시 압축합니다.

## 디스크 이미지

- `inject.py`가 원본 디스크의 파일 배치를 유지한 채 바뀐 파일만 넣고, 해시(H0~H3)와 TMD를 다시 계산합니다. `main.dol`은 FST보다 앞에 둡니다(USB 로더가 이 순서를 전제로 합니다).
- 바뀌지 않은 2MB 해시 그룹은 원본 암호화 데이터로 되돌려 xdelta를 작게 합니다.
