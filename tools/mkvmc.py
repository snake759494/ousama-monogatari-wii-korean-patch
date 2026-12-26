"""이벤트 스크립트(.vmc0) 안에 직접 적힌 화면 문장을 같은 자리에 한글로 바꾼다 -> patch/files
text/script.json = [파일, 위치, 원문 바이트 수, 번역]"""
import os,json
M={k:int(v,16) for k,v in json.load(open('text/codemap.json',encoding='utf8')).items()}
enc=lambda t:b''.join(M[c].to_bytes(2,'big') if '가'<=c<='힣' else c.encode('cp932') for c in t)
F={}
for p,o,n,t in json.load(open('text/script.json',encoding='utf8')):
    b=F.setdefault(p,bytearray(open('ext/files/'+p,'rb').read())); e=enc(t); assert len(e)<=n,(t,len(e),n); assert b[o+n]==0
    b[o:o+n]=e.ljust(n,b'\0')
for p,b in F.items(): os.makedirs(os.path.dirname('patch/files/'+p),exist_ok=True); open('patch/files/'+p,'wb').write(b); print(p,len(b))
