"""원본에서 번역 단위 추출/재삽입 공통 모듈.
단위: (파일, 경로, 키) -> 바이트문자열. @N 텍스트는 메시지 단위, NUL 테이블은 항목 단위."""
import sys,os,re,json; sys.path.insert(0,os.path.dirname(__file__)); import pk
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'ext/files/')
SRC={'ev':'event/message/%d/mes_LZ.bin','talk':'lifesim/TalkMessage/%d/npcTalk.pac0','chara':'mes/%d/Chara.pac','sys':'mes/%d/mes0.pac',
 'movie':'mes/%d/movieMsg.pac','item':'res/itemDB3_%d.pac','quest':'sys/menuDB/questdata4_%d.bin','menu':'sys/menuDB/menuDB_6_%d.pac'}
NUL_MENU={'Album.bin':['Name','Text'],'AnimalBook.bin':['Name','Text'],'ChairMessage.bin':['Verude','Hauzar','Riamu'],
 'mapdata.bin':['MapTitle0','MapTitle1','MapTitle2','MapTitle3','AreaName','QuestImage'],'Humming.bin':['Name','Text'],'Jewel.bin':['Name','Text'],
 'MonsterBook.bin':['MonsterName','MonsterText'],'Movie.bin':['String1','String2','Name','Text'],'Name.bin':['AutoFirstNmae','AutoLastNmae','NGlist'],
 'NPCMemo.bin':['MemoryMemoMan','MemoryMemoWoman','Name','Text'],'PublicArt.bin':['Name','Text','Detail'],'Record.bin':['Name','Text','Val','String1','String2'],
 'KingdomPlan.bin':['ListName','ListText','ElemName','ElemText'],'Explanation.bin':['ListName','ListText'],'MenuString.bin':[''],'CockpitLog.bin':['CockpitLog'],'Development.bin':[],'CastlePicture.bin':[]}
NUL_QUEST=['QuestEndMes','QuestText','QuestTitle']
AT=re.compile(rb'(?m)^@(\d+)[^\n]*\n')
def at_split(b):
    """[(번호, 머리줄, 본문)]"""
    ms=list(AT.finditer(b)); out=[]; pre=b[:ms[0].start()] if ms else b
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(b)
        out.append((int(m.group(1)),m.group(0),b[m.end():e]))
    return pre,out
def leaves(kind,L):
    b=open(R+SRC[kind]%L,'rb').read()
    if b[:1]==b'\x10': b=pk.unlz(b)
    def rec(b,path):
        if pk.is_pk(b):
            for e in pk.entries(b): yield from rec(e[2],path+(e[0],))
        else: yield path,b
    yield from rec(b,())
def mode(kind,path):
    """'at' | 'nul' | None"""
    n=path[-1]
    if kind=='ev': return 'at'
    if kind=='talk': return 'at' if n=='npc_talk.txt' else None
    if kind in('sys','movie'): return 'at'
    if kind=='chara': return 'nm'
    if kind=='item': return 'at' if n=='item1.lst' else None
    if kind=='menu':
        s=NUL_MENU.get(path[0]); 
        if s is None: return None
        return 'nul' if (len(path)==1 and s==['']) or (len(path)>1 and path[1] in s) else None
    if kind=='quest':
        if path[0]=='normalquestdata.bin': return 'nul' if path[1] in NUL_QUEST else None
        return 'nul'
NM=re.compile(rb'NM_DAT "([^"]*)"')
def units(kind,L):
    """{키: 바이트}"""
    out={}
    for path,b in leaves(kind,L):
        m=mode(kind,path)
        if not m: continue
        if kind=='ev' and b[:1]==b'\x10': b=pk.unlz(b)
        p='/'.join(path).replace('_LZ.bin','')
        if m=='at':
            seen={}
            for n,h,t in at_split(b)[1]:
                k=seen.get(n,0); seen[n]=k+1
                out[f'{p}@{n}'+(f'#{k}' if k else '')]=t
        elif m=='nul':
            for i,t in enumerate(b.split(b'\0')): out[f'{p}:{i}']=t
        else:
            for i,t in enumerate(NM.findall(b)): out[f'{p}:{i}']=t
    return out
if __name__=='__main__':
    os.makedirs('text',exist_ok=True); tot=0; allu={}
    for k in SRC:
        jp=units(k,0); en=units(k,1); r=[]; uq=set()
        for key,t in jp.items():
            s=t.decode('cp932','replace'); e=en.get(key,b'')
            e=e.decode('utf8','replace')
            if '\ufffd' in s: print('BAD',k,key,t[:40])
            r.append((key,s,e)); 
            if re.search('[^\x00-\x7f]',s): uq.add(s)
        n=sum(len(re.sub(r'<[^>]*>|[\s\x00-\x7f]','',x)) for x in uq); tot+=n
        print(k,len(r),len(uq),'chars',n,'en-keys',len(en))
        json.dump(r,open(f'text/{k}.src.json','w'),ensure_ascii=False,indent=0)
    print(tot)
