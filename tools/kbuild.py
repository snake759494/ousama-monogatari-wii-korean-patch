"""번역문 재삽입 + 폰트 생성 -> patch/files/…
python tools/kbuild.py"""
import sys,os,re,json,glob,struct,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pk,corpus as C,brfnt,checktr
from PIL import Image,ImageDraw,ImageFont
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=W+'/ext/files/'; O=W+'/patch/files/'
F=lambda n:W+'/fonts/'+n
TAG=re.compile(r'<[^>]*>')
TAB1='가강건경고공관구국군규근금기길김나남노누다단달대도동두라란람래량레로루류리린림마만매명모무문미민박배범별병보봄봉비빈빛사산상새서석선설섭성세소솔송수숙순슬승시신'
TAB2='아안애양언여연영예오온완왕용우욱운웅원월유윤은의이인일임자장재전정제조종주준중지진찬창채천철초최춘치코쿠크키타태토티파포푸피하한해향허현형혜호홍화환황효훈휘희힘'
assert len(TAB1)==80 and len(TAB2)==80 and len(set(TAB1+TAB2))==160
# ---- 번역 읽기
U=json.load(open(W+'/text/units.json',encoding='utf8')); T={}
for f in sorted(glob.glob(W+'/text/out/*.txt')):
    for n,(k,t) in checktr.parse(open(f,encoding='utf8').read()).items(): T[n]=t
TR={s:T[n] for n,l,s,g in U}
RND={k:v.replace('|','\r\n') for k,v in json.load(open(W+'/text/random.json',encoding='utf8')).items()}  # 원문 SHA-1 앞 16자리 -> 번역
hk=lambda s:hashlib.sha1(s.encode('utf8')).hexdigest()[:16]
TONE={l.split('\t')[0]:l.rstrip('\n').split('\t')[1:] for l in open(W+'/text/tones.txt',encoding='utf8')}
EXTRA=json.load(open(W+'/text/extra.json',encoding='utf8')) if os.path.exists(W+'/text/extra.json') else {}
def norm(s): return re.sub('・・・','…',s)
# ---- 글자 → SJIS 코드
def codemap(texts,main):
    H=sorted({c for t in texts for c in t if '가'<=c<='힣'})
    slots=[c for c in sorted(main['cmap']) if c>=0x889F and (c&255) not in(0x40,0x5C,0x7C)]
    print('한글 종류',len(H),'한자 칸',len(slots)); assert len(H)<=len(slots)
    return {h:slots[i] for i,h in enumerate(H)}
def enc(s,M):
    o=bytearray(); i=0
    for m in re.split(r'(<[^>]*>)',s):
        if m[:1]=='<' and m[-1:]=='>': o+=m.encode('cp932'); continue
        for c in m:
            if c in M: o+=M[c].to_bytes(2,'big')
            else: o+=c.encode('cp932')
    return bytes(o)
miss=set()
def trans(s,grp):
    """원문 문자열 s 안의 단위(core)를 번역으로 바꾼 문자열"""
    s2=s.replace('\r\r\n','\n').replace('\r\n','\n'); core=s2.strip('\n')
    if grp=='ev': core=re.sub(r'\n[ \u3000]*$','',core).rstrip('\n')
    if core not in TR: return None
    i=s2.index(core); eol='\r\r\n' if '\r\r\n' in s else '\r\n' if '\r\n' in s else '\n'
    return (s2[:i]+TR[core]+s2[i+len(core):]).replace('\n',eol)
def one(kind,path,key,s):
    """한 단위(디코드된 원문)의 번역. 바꿀 것이 없으면 None"""
    if kind=='ev':
        L=s.split('\n',1)
        if len(L)<2: return None
        t=trans(L[1],'ev'); return None if t is None else L[0]+'\n'+t
    if kind=='movie':
        m=re.match(r'(\s*\d+\s*\n\d+\s*\n\s*\n?)([\s\S]*)',s)
        t=trans(m.group(2),'x') if m else None
        return None if t is None else m.group(1)+t
    if kind=='item':
        s2=s.replace('\r\n','\n'); core=s2.strip('\n ')
        if core not in TR: return None
        i=s2.index(core); return (s2[:i]+TR[core]+s2[i+len(core):]).replace('\n','\r\n' if '\r\n' in s else '\n')
    if kind=='quest' and 'randam' in path[0]:
        k=path[1]
        if k in TONE and s: return TONE[k][key]
        if re.search('ID|Pos|Item|Letter',k): return None
        return RND.get(hk(s))
    return trans(s,'x')
J=re.compile('[ぁ-んァ-ヶ一-龥]')
def leaf(kind,path,b,emit):
    """emit(원문,번역)->바이트 로 새 잎 데이터를 만든다"""
    m=C.mode(kind,path); 
    if kind=='menu' and path[0]=='Name.bin' and path[1].startswith('JapanInput'):
        k=int(path[1][-1])
        if k<2: return b''.join(emit(c,c)+b'\0' for c in (TAB1,TAB2)[k])
        return b
    if path[-1]=='SaveBannerTitle.txt': return '왕님이야기'.encode('utf-16-be')
    if path[-1]=='SaveBannerComment.txt': return '백성들 이끌고 나가자! 임금님 라이프♪'.encode('utf-16-be')
    if not m: return b
    if m=='at':
        pre,L=C.at_split(b); o=pre
        for n,h,t in L:
            s=t.decode('cp932','replace'); r=one(kind,path,n,s)
            if r is None:
                if J.search(TAG.sub('',s.split('\n',1)[-1] if kind=='ev' else s)): miss.add((kind,'/'.join(path),n,s[:50]))
                o+=h+t
            else: o+=h+emit(s,r)
        return o
    if m=='nul':
        o=[]
        for i,t in enumerate(b.split(b'\0')):
            s=t.decode('cp932','replace'); r=one(kind,path,i,s) if t else None
            if r is None:
                if J.search(s) and not re.search('ID|Pos|Item|Letter',path[-1]): miss.add((kind,'/'.join(path),i,s[:50]))
                o.append(t)
            else: o.append(emit(s,r))
        return b'\0'.join(o)
    def f(mm):
        s=mm.group(1).decode('cp932'); r=one(kind,path,0,s)
        if r is None:
            if J.search(s): miss.add((kind,'/'.join(path),0,s))
            return mm.group(0)
        return b'NM_DAT "'+emit(s,r)+b'"'
    return C.NM.sub(f,b)
def pack(b,new):
    """PCKG 재조립. new: [데이터]"""
    E=pk.entries(b); o=bytearray(b[:0x20])
    for i,(e,d) in enumerate(zip(E,new)):
        st=0 if i==len(E)-1 else (e[3]+len(d)+31)&~31
        o+=struct.pack('>III',st,len(d),e[3])+e[1]+d; o+=bytes(-len(o)%32)
    return bytes(o)
_lz={}
def rebuild(kind,b,path,emit):
    if pk.is_pk(b): return pack(b,[rebuild(kind,e[2],path+(e[0],),emit) for e in pk.entries(b)])
    z=b[:1]==b'\x10' and kind in('ev','sys','talk','movie','chara','item')
    d=pk.unlz(b) if z else b
    n=leaf(kind,path,d,emit)
    if n==d: return b
    if not z: return n
    if emit is dry: return b
    if n not in _lz: _lz[n]=pk.lz(n)
    return _lz[n]
def dry(s,t): TX.append((CUR[0],s,t)); return b''
TX=[]; CUR=[None]
def files():
    for k,p in C.SRC.items():
        yield k,p%0
def run(emit,write):
    for k,p in files():
        CUR[0]=k; b=open(R+p,'rb').read()
        if k=='movietxt': n=leaf('movie',('movieMain.txt',),b,emit)
        elif b[:1]==b'\x10': n=pk.lz(rebuild(k,pk.unlz(b),(),emit)) if write else rebuild(k,pk.unlz(b),(),emit)
        else: n=rebuild(k,b,(),emit)
        if write:
            os.makedirs(os.path.dirname(O+p),exist_ok=True); open(O+p,'wb').write(n); print(p,len(b),'->',len(n))
# ---- 폰트
_ft={}
def ttf(n,s):
    k=(n,s)
    if k not in _ft: _ft[k]=ImageFont.truetype(n,s)
    return _ft[k]
def draw(ch,font,size,cw,chh,base,rot=0,dx=0,prop=False,gain=1.15,sx=1.0):
    """4배로 그려 축소. (이미지,(left,폭,전진)) 반환"""
    if ch=='・': ch='·'
    S=4; im=Image.new('L',((cw+8)*S,(chh+8)*S),0); d=ImageDraw.Draw(im); ft=ttf(font,size*S)
    l,t,r,b=d.textbbox((0,0),ch,font=ft,anchor='ls'); 
    d.text((((cw+8)*S-(r-l))/2-l,(base+4)*S),ch,fill=255,font=ft,anchor='ls')
    if sx!=1: 
        w=int(im.width*sx); q=im.resize((w,im.height),Image.LANCZOS); im=Image.new('L',im.size,0); im.paste(q,((im.width-w)//2,0))
    if rot: im=im.rotate(rot,Image.BICUBIC,center=(im.width/2,im.height/2))
    im=im.resize((cw+8,chh+8),Image.LANCZOS).point(lambda v:min(255,int(v*gain)))
    if prop:
        bb=im.point(lambda v:255 if v>40 else 0).getbbox() or (4,0,5,0); w=min(cw,bb[2]-bb[0]); x=bb[0]
        return im.crop((x,4,x+cw,4+chh)),(0,w,w)
    return im.crop((4,4,4+cw,4+chh)),None
def jit(c,a): return ((ord(c)*2654435761>>7)%1000/500-1)*a
def subset(f,chars,M,drawf,space):
    """필요한 글자만 담은 새 폰트"""
    cm,wd=f['cmap'],f['widths']; per=f['cols']*f['rows']; sheets={}
    G=[]
    for c in chars:
        k=M[c] if c in M else int.from_bytes(c.encode('cp932'),'big')
        if c not in M and k in cm:
            g=cm[k]; s,r=divmod(g,per); 
            if s not in sheets: sheets[s]=brfnt.sheet_img(f,s)
            y,x=divmod(r,f['cols']); x*=f['cw']+1; y*=f['ch']+1
            G.append((k,sheets[s].crop((x,y,x+f['cw'],y+f['ch'])),wd[g]))
        elif c==' ': G.append((k,Image.new('L',(f['cw'],f['ch'])),space))
        else: im,w=drawf(c); G.append((k,im,w))
    f['cmap']={}; f['widths']={}; f['sheets']=[bytes(len(f['sheets'][0])) for _ in range((len(G)+per-1)//per)]
    G.sort(key=lambda x:x[0]); im={}
    for i,(k,g,w) in enumerate(G):
        s,r=divmod(i,per); y,x=divmod(r,f['cols'])
        if s not in im: im[s]=Image.new('L',(f['sw'],f['sh']))
        im[s].paste(g,(x*(f['cw']+1),y*(f['ch']+1))); f['cmap'][k]=i; f['widths'][i]=w
    for s,v in im.items(): f['sheets'][s]=brfnt.sheet_bytes(v)
    f['alt']=f['cmap'].get(0x8148,0) or f['cmap'].get(ord('?'),0)
    return brfnt.build(f)
def main():
    run(dry,False)
    fp=open(R+'mes/font0.pac','rb').read(); E=pk.entries(fp); mf=brfnt.load(E[0][2])
    vis=lambda t:TAG.sub('',t)
    exs=[t for v in EXTRA.values() for t in v]
    texts=[t for k,s,t in TX]+exs
    M=codemap(texts,mf)
    # 글꼴에 없는 기호 점검
    allc={c for t in texts for c in vis(t)}-set('\r\n\t')
    bad=[c for c in sorted(allc) if c not in M and int.from_bytes(c.encode('cp932'),'big') not in mf['cmap']]
    print('주 폰트에 없는 기호',bad)
    # 메뉴용 폰트별 글자
    def sset(p): 
        f=brfnt.load(open(R+p,'rb').read()); r=set()
        for c in f['cmap']:
            try: r.add((bytes([c>>8,c&255]) if c>255 else bytes([c])).decode('cp932'))
            except: pass
        return f,r
    ASC=''.join(map(chr,range(0x20,0x7f)))
    menu,S1=sset('sys/menuFont/menuFontJAPAN.brfnt'); quest,S2=sset('sys/menuFont/questFont.brfnt'); oni,S3=sset('sys/menuFont/oniKingFont.brfnt'); kana,S4=sset('mes/res_font_kana.brfnt')
    base=set(ASC)|set('…、。・～！？☆♪“”‘’『』「」')
    inS=lambda s,S:all(ord(c)<128 or c=='\u3000' or c in S for c in vis(s)) and re.search('[^\x00-\x7f\u3000]',vis(s))
    inS2=lambda s,S:re.search('[^\x00-\x7f\u3000]',s) and all(c in S or c in '\r\n\u3000 ' for c in vis(s)); n1=[]
    c1,c2,c3,c4=set(),set(),set(),set()
    RK={v for v in RND.values()}|{x for v in TONE.values() for x in v}
    QT=set()
    for p,b in C.leaves('quest',0):
        if p[-1]=='QuestTitle': QT|={t.decode('cp932') for t in b.split(b'\0')}
    MS={x.decode('cp932') for p,b in C.leaves('menu',0) if p[-1]=='MenuString.bin' for x in b.split(b'\0')}
    for k,s,t in TX:
        v=set(vis(t)); one_=len(vis(s))<=16
        if s in MS and inS2(s,S1): c1|=v; n1.append(s)
        if t in RK or s in QT: c2|=set(re.sub(r'\[[^\]]*\]','',vis(t)))
        if inS(s,S3) and k in('ev','quest','menu','sys') and len(vis(s))>12: c3|=v
        if k=='chara': c4|=v
    for t in EXTRA.get('menu',[]): c1|=set(t)
    for t in EXTRA.get('oni',[]): c3|=set(t)
    c4|=set(TAB1+TAB2)
    clean=lambda x:sorted(c for c in x|{' '} if c not in '\r\n\t\0' and ord(c)>=32)
    han=lambda x:sum(c in M for c in x)
    print('메뉴 문구',len(n1)); print('메뉴',han(c1),'퀘스트',han(c2),'오니킹',han(c3),'가나',han(c4))
    os.makedirs(O+'sys/menuFont',exist_ok=True); os.makedirs(O+'mes',exist_ok=True)
    # 주 폰트: 한자 칸을 한글로
    bg=[]
    for h,c in M.items():
        im,_=draw(h,F('NanumSquareNeo-dEb.ttf'),21,22,22,18); bg.append((c,im,(1,20,22)))
    for c in '‘≠':  # 원본 글꼴에 없는 기호
        im,w=draw(c,F('NanumSquareNeo-dEb.ttf'),21,22,22,18,prop=c=='‘'); bg.append((int.from_bytes(c.encode('cp932'),'big'),im,(13,w[1],22) if w else (1,20,22)))
    brfnt.add_glyphs(mf,bg); used=set(M.values())
    nf=brfnt.build(mf)
    def menuglyph(c):
        big='가'<=c<='힣'
        return draw(c,F('NanumSquareNeo-dEb.ttf'),30 if big else 28,31,32,26,rot=jit(c,2.5),prop=True)
    def oniglyph(c):
        big='가'<=c<='힣'
        im,w=draw(c,F('SeoulHangangEB.ttf'),int(20+jit(c+'x' if 0 else c,1.6)),22,22,17+jit(chr(ord(c)^5),1.2),rot=jit(c,9),prop=not big)
        return im,((1,20,21) if big else (0,w[1],w[1]+1))
    def kanaglyph(c):
        ft=ttf(W+'/fonts/Galmuri9.ttf',10); im=Image.new('1',(10,11)); d=ImageDraw.Draw(im); d.fontmode='1'
        bb=d.textbbox((0,0),c,font=ft,anchor='ls'); d.text((0,9),c,fill=1,font=ft,anchor='ls')
        im=im.convert('L').crop((0,0,10,10)); adv=10 if '가'<=c<='힣' else max(3,round(ft.getlength(c)))
        return im,(0,min(10,adv),adv)
    def fit(im_w):  # 전진폭 보정: 글자 사이 1px
        im,(l,g,a)=im_w; return im,(l,min(31,g+1),min(33,g+1))
    a=subset(menu,clean(c1),M,lambda c:fit(menuglyph(c)),(0,1,11)); open(O+'sys/menuFont/menuFontJAPAN.brfnt','wb').write(a)
    b=subset(quest,clean(c2),M,lambda c:fit(menuglyph(c)),(0,1,11)); open(O+'sys/menuFont/questFont.brfnt','wb').write(b)
    c=subset(oni,clean(c3),M,oniglyph,(0,1,10)); open(O+'sys/menuFont/oniKingFont.brfnt','wb').write(c)
    kn=sorted(c for c in S4|c4|set(ASC) if c not in '\r\n\0'); d=subset(kana,kn,M,kanaglyph,(0,1,5)); open(O+'mes/res_font_kana.brfnt','wb').write(d)
    ne=[nf if e[0].startswith('00') else d if 'kana' in e[0] else e[2] for e in E]
    fn=pack(fp,ne); open(O+'mes/font0.pac','wb').write(fn)
    print('폰트 크기: 주',len(E[0][2]),len(nf),'menu',len(a),'quest',len(b),'oni',len(c),'kana',len(d),'font0.pac',len(fp),len(fn))
    miss.clear()
    run(lambda s,t:enc(t,M),True)
    print('번역 없는 것',len(miss)); 
    for m in [x for x in sorted(miss,key=str) if x[0]!='movie']: print('  ',m)
    json.dump({h:'%04X'%c for h,c in M.items()},open(W+'/text/codemap.json','w',encoding='utf8'),ensure_ascii=False)
def selftest():
    for k,p in C.SRC.items():
        b=open(R+p%0,'rb').read(); d=pk.unlz(b) if b[:1]==b'\x10' else b
        def rt(d): return pack(d,[rt(e[2]) if pk.is_pk(e[2]) else e[2] for e in pk.entries(d)]) if pk.is_pk(d) else d
        r=rt(d); print(k,b[:1]==b'\x10',len(d),len(r),r==d)
    b=open(R+'mes/font0.pac','rb').read(); print('font0',pack(b,[e[2] for e in pk.entries(b)])==b)
if __name__=='__main__': selftest() if 'test' in sys.argv else main()
