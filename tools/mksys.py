"""채널 배너(opening.bnr)·HOME 메뉴(data1_0.dat)·실행 파일 안내문 -> patch/, patch_sys/"""
import os,sys,struct,hashlib,json,io;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,u8,gx,pk,brfnt,redraw as R,csv
from PIL import Image,ImageDraw,ImageFont
from texins import enc
def save(p,b): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
def tplrep(d,name,raw,new):
    i=d.find(raw); assert i>=0 and d.find(raw,i+1)<0,name; return d[:i]+new+d[i+len(raw):]
def lzopt(b):
    """LZ10 최적 분할(동적 계획법)"""
    n=len(b); H={}; ML=[0]*n; MD=[0]*n
    for p in range(n-2):
        k=b[p:p+3]; L=H.setdefault(k,[]); bl=bd=0; m=min(18,n-p)
        for q in reversed(L):
            if p-q>4096: break
            if p-q<2: continue
            if bl and b[q+bl]!=b[p+bl]: continue
            l=3
            while l<m and b[q+l]==b[p+l]: l+=1
            if l>bl:
                bl,bd=l,p-q
                if l==m: break
        L.append(p); ML[p]=bl; MD[p]=bd
    C=[0]*(n+1); S=[1]*n
    for p in range(n-1,-1,-1):
        c=C[p+1]+9; s=1
        for l in range(3,ML[p]+1):
            v=C[p+l]+17
            if v<=c: c=v; s=l
        C[p]=c; S[p]=s
    o=bytearray(b'\x10'+n.to_bytes(3,'little')); p=0
    while p<n:
        f=len(o); o.append(0)
        for k in range(8):
            if p>=n: break
            l=S[p]
            if l>=3: o[f]|=0x80>>k; d=MD[p]; o+=bytes(((l-3)<<4|(d-1)>>8,(d-1)&255))
            else: o.append(b[p])
            p+=l
    assert pk.unlz(bytes(o))==b; return bytes(o)
def bnr():
    b=bytearray(open('ext/files/opening.bnr','rb').read()); PV=[]
    t='왕님이야기'; c='백성들과 함께! 임금님 라이프♪'; assert len(t)<21 and len(c)<=21
    b[0x5c:0x5c+84]=t.encode('utf-16-be').ljust(42,b'\0')+c.encode('utf-16-be').ljust(42,b'\0')
    U=bytes(b[0x600:])
    for n,(y1,cy,h,tr,ls) in {'meta/icon.bin':(9.6,5,8.2,14,[(1.4,(255,255,255))]),'meta/banner.bin':(26,13.5,20,40,[(2.4,(255,255,255))])}.items():
        d=dict(u8.parse(U))[n]; x=pk.unlz(d[0x24:])
        for k,w,hh,f,raw,pal,pf in gx.walk(x,n):
            if f==5:  # 완전 투명 화소의 색을 0으로(보이지 않음, 압축용)
                v=np.frombuffer(raw,'>u2').copy(); v[(v&0xF000)==0]=0; r2=v.tobytes()
                if r2!=raw: x=tplrep(x,k,raw,r2); raw=r2
            if 'JP_title' not in k: continue
            im=gx.decode(raw,w,hh,f); a=np.array(im)
            # 후리가나만 지우기: 로고와 떨어진 위쪽 띠
            y=int(y1); a[:y]=0; import cv2; nc,lb,st,_=cv2.connectedComponentsWithStats((a[...,3]>30).astype(np.uint8)); kill=[c for c in range(1,nc) if st[c,1]+st[c,3]<y+10 and st[c,4]<60]; a[np.isin(lb,kill)]=0; a[:y+8][a[:y+8,:,3]<=30]=0; im=Image.fromarray(a,'RGBA'); m=R.textmask(t,R.HV,h,w*.86,0,track=2,spread=True); im=R.put(im,m,w/2,cy,ls,(150,20,24))
            if w<200:  # 아이콘은 용량이 빠듯해 자막 띠의 색 수를 줄인다
                a=np.array(im); q=a[:10]; C=np.array([(255,255,255),(150,20,24),(206,138,140)]); q[...,:3]=C[np.abs(q[...,None,:3].astype(int)-C).sum(-1).argmin(-1)]; q[...,3]=np.where(q[...,3]>=96,255,0); q[q[...,3]==0]=0; im=Image.fromarray(a,'RGBA')
            PV.append(im)
            nr,_=enc(raw,w,hh,f,im); x=tplrep(x,k,raw,nr)
        z=lzopt(x); old=len(d)-0x24; print(n,'압축',old,'->',len(z)); assert len(z)<=old
        z=z.ljust(old,b'\0'); nd=bytearray(d); nd[0x24:]=z; nd[0x10:0x20]=hashlib.md5(bytes(nd[0x20:0x20+struct.unpack('>I',d[4:8])[0]])).digest(); assert hashlib.md5(d[0x20:0x20+struct.unpack('>I',d[4:8])[0]]).digest()==d[0x10:0x20]
        i=bytes(b).find(d); assert i>0; b[i:i+len(d)]=nd
    o=open('ext/files/opening.bnr','rb').read(); q=bytearray(o[:0x600]); m0=bytes(q[0x5f0:0x600]); q[0x5f0:0x600]=bytes(16); assert hashlib.md5(bytes(q)).digest()==m0,'IMET md5'
    q=bytearray(b[:0x600]); q[0x5f0:0x600]=bytes(16); b[0x5f0:0x600]=hashlib.md5(bytes(q)).digest()
    save('patch/files/opening.bnr',bytes(b)); return PV
T={'tx_btn_00':'닫기','tx_btn_L_00':'Wii 메뉴로','tx_btn_L_11':'리셋','tx_cntrl_00':'Wii 리모컨 설정','tx_cntrl_01':'Wii 리모컨 설정 닫기','tx_msgBtn_00':'예','tx_msgBtn_01':'아니요','tx_optnBtn_20':'다시 접속','tx_optn_00':'음량','tx_optn_10':'진동','tx_optn_20':'접속','tx_ttl_wrd_a':'HOME 버튼 메뉴'}
def hbm():
    b=open('ext/files/wii/hbm/data1_0.dat','rb').read(); E=pk.entries(b); new=[]; PV=[]; need=set()
    def cs(d):
        t=d[2:].decode('utf-16-be'); rows=[];row=[];f='';q=False
        for c in t:
            if c=='"': q=not q; f+=c
            elif c=='\t' and not q: row.append(f); f=''
            elif c=='\n' and not q: row.append(f); rows.append(row); row=[]; f=''
            else: f+=c
        row.append(f); rows.append(row); n=0
        for r in rows:
            if len(r)>=10: k=r[-1].rstrip('\r'); r[0]=k; need.update(k); n+=1
        assert n==4,n; return d[:2]+'\n'.join('\t'.join(r) for r in rows).encode('utf-16-be')
    D={e[0]:e[2] for e in E}; D['home.csv']=cs(D['home.csv']); D['home_nosave.csv']=cs(D['home_nosave.csv'])
    A=D['homeBtn.arc']
    for k,w,h,f,raw,_,_ in gx.walk(A,''):
        n=k.split('/')[-1][:-4]
        if n not in T: continue
        a=np.array(gx.decode(raw,w,h,f))[...,0]; ys,xs=np.where(a>110); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        m=R.textmask(T[n],R.EB,min(h-3,(y1-y0)*(1.0 if h>32 else .98)),w-8,0,track=.4); im=R.put(Image.new('RGBA',(w,h),(0,0,0,255)),m,x0 if n=='tx_ttl_wrd_a' else (x0+x1)/2,(y0+y1)/2,[],(255,255,255),'l' if n=='tx_ttl_wrd_a' else 'c'); PV.append(im)
        nr,_=enc(raw,w,h,f,im); A=tplrep(A,n,raw,nr)
    # 글꼴: 원본 가나를 빼고 한글을 넣는다(파일 크기 이하)
    P=[(n,d) for n,d in u8.parse(A) if d and n.endswith('.brfnt')][0]; f=brfnt.load(P[1]); cw,ch=f['cw']+1,f['ch']+1; per=f['cols']*f['rows']
    ok={0x20:1}|{ord(c):1 for c in need}; cells=[]
    ft=ImageFont.truetype(R.W+'/fonts/NanumSquareNeo-cBd.ttf',25)
    for c in sorted(ok):
        g=f['cmap'].get(c)
        if g is not None:
            s,r=divmod(g,per); y,x=divmod(r,f['cols']); cells.append((c,brfnt.sheet_img(f,s).crop((x*cw,y*ch,x*cw+f['cw'],y*ch+f['ch'])),f['widths'][g]))
        elif c>=32:
            im=Image.new('L',(f['cw'],f['ch'])); ImageDraw.Draw(im).text((0,f['base']-1),chr(c),255,font=ft,anchor='ls'); l=ft.getlength(chr(c)); cells.append((c,im,(0,min(f['cw'],round(l)),round(l))))
    f['cmap']={};f['widths']={};S=[]
    for i,(c,im,w) in enumerate(cells):
        s,r=divmod(i,per)
        if s==len(S): S.append(Image.new('L',(f['sw'],f['sh'])))
        y,x=divmod(r,f['cols']); S[s].paste(im,(x*cw,y*ch)); f['cmap'][c]=i; f['widths'][i]=w
    f['sheets']=[brfnt.sheet_bytes(s) for s in S]; f['alt']=0; nb=brfnt.build(f); print('HOME 글꼴',len(P[1]),'->',len(nb),len(cells)); assert len(nb)<=len(P[1])
    A=tplrep(A,'font',P[1],nb.ljust(len(P[1]),b'\0')); D['homeBtn.arc']=A
    import kbuild; n=kbuild.pack(b,[D[e[0]] for e in E]); print('data1_0',len(b),'->',len(n)); save('patch/files/wii/hbm/data1_0.dat',n); return PV
def dol():
    b=bytearray(open('ext/sys/main.dol','rb').read()); M={k:int(v,16) for k,v in json.load(open('text/codemap.json',encoding='utf8')).items()}
    for i,k,t in json.load(open('text/dol.json',encoding='utf8')):  # [위치, 바이트 수, 번역]
        n=b''.join(M[c].to_bytes(2,'big') if '가'<=c<='힣' else c.encode('cp932') for c in t)+b'\0'; assert len(n)<=k,(t,len(n),k); b[i:i+k]=n.ljust(k,b'\0')
    save('patch_sys/main.dol',bytes(b))
EX=[]
if __name__=='__main__':
    dol(); L=bnr()+hbm(); o=Image.new('RGB',(900,900),(90,90,130)); x=y=rh=0
    for i in L:
        if x+i.width>900: x=0;y+=rh+6;rh=0
        o.paste(i,(x,y),i); x+=i.width+6; rh=max(rh,i.height)
    o.crop((0,0,900,y+rh)).save('x/a1.png')
