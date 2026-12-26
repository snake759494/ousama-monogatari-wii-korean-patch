# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow numpy opencv-python`
- Dolphin에 들어 있는 `DolphinTool.exe`
- [Wiimms ISO Tools](https://wit.wiimm.de/)의 `wit.exe`
- 원본 일본판 RO3J99 디스크(RVZ 또는 ISO). ISO로 바꿨을 때 MD5가 README 표의 값이어야 합니다.
- 글꼴([FONT_CREDITS.md](FONT_CREDITS.md)). `fonts/` 폴더에 둡니다.
- (배포 파일을 만들 때) xdelta3

## 순서

저장소 최상위에서 실행합니다.

```powershell
.\DolphinTool.exe convert -i '.\Ousama Monogatari (Japan).rvz' -o orig.iso -f iso
.\DolphinTool.exe extract -i orig.iso -o ext
```

`ext/files/`와 `ext/sys/main.dol`이 있어야 합니다. `ext/DATA/` 아래에 풀렸으면 한 단계 위로 옮기세요.

```powershell
python -X utf8 tools/build.py
wit.exe copy orig.iso dec.iso --enc decrypt --psel whole
python -X utf8 tools/inject.py dec.iso            # 바뀐 파일을 원본 배치 그대로 넣기
python -X utf8 tools/inject.py rehash dec.iso     # H0~H3 해시 다시 계산
wit.exe copy dec.iso out.iso --enc encrypt --psel whole
python -X utf8 tools/inject.py restore dec.iso out.iso orig.iso
python -X utf8 tools/inject.py fixtmd out.iso
wit.exe verify out.iso
```

`wit verify`에서 `TMD is fake signed`, `+OK`가 나와야 합니다.

일본어 원문은 저장소에 넣지 않았습니다. `build.py`가 디스크에서 원문을 뽑아 번호를 매기고(`corpus.py`, `mkjobs.py`), `text/out/*.txt`의 같은 번호 번역으로 바꿉니다.

## 배포 파일 만들기

```powershell
xdelta3 -e -0 -S none -A -B 2147483648 -s orig.iso out.iso Ousama_Monogatari_Wii_KO_v1.0.xdelta
```
