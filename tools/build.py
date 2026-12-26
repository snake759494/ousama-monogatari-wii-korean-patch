"""ext/ (원본 추출본) -> patch/files, patch_sys/main.dol
저장소 최상위에서: python -X utf8 tools/build.py"""
import subprocess,sys,os
for d in('text/jobs','img/ko','patch/files','patch_sys','x'): os.makedirs(d,exist_ok=True)
for s in('corpus','mkjobs',            # 원문 추출(번호 매기기)
         'imgs','redraw','strap','texins', # 그림 글자
         'kbuild','mksys','mkvmc',      # 문장·글꼴, 실행 파일·배너·HOME 메뉴, 스크립트 문장
         'mkmov'):                      # 로고 영상 자막
    print('==',s,flush=True); subprocess.run([sys.executable,'-X','utf8',f'tools/{s}.py'],check=True)
