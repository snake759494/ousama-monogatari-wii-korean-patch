import json,re,os
g=lambda k:json.load(open(f'text/{k}.src.json'))
J=re.compile('[ぁ-んァ-ヶ一-龥Ａ-Ｚａ-ｚ０-９（）ｦ-ﾟー～・、。！？]')
seen={}; units=[]  # (n,label,text)
def add(label,s,grp):
    s2=s.replace('\r\r\n','\n').replace('\r\n','\n')
    lead=len(s2)-len(s2.lstrip('\n')); 
    core=s2.strip('\n')
    core=re.sub(r'\n[ \u3000]*$','',core) if grp in('ev',) else core
    core=core.rstrip('\n')
    if not core.strip() or not J.search(core): return
    if core in seen: return
    n=len(units); seen[core]=n; units.append((n,label,core,grp))
for a,s,e in g('ev'):
    L=s.split('\n',1); add('ev '+L[0]+' '+a, L[1] if len(L)>1 else '','ev')
for a,s,e in g('talk'): add('talk '+a.split('@')[1],s,'talk')
for a,s,e in g('sys'): add('sys '+a.split('@')[1],s,'sys')
for a,s,e in g('movie'): 
    m=re.match(r'\s*(\d+)\s*\n(\d+)\s*\n\s*\n?([\s\S]*)',s.replace('\r\n','\n')); 
    if m: add('sys 영화자막 '+a.split('@')[1],m.group(3),'sys')
for a,s,e in g('item'):
    s=s.replace('\r\n','\n').strip('\n '); add('sys 아이템 '+a.split('@')[1],s,'item')
for a,s,e in g('quest'):
    if 'randam' in a: continue
    add('sys 퀘스트 '+a.split('/')[1],s,'quest')
for a,s,e in g('menu'):
    nm=('AutoFirst' in a or '/Name:' in a or 'MonsterName' in a or 'ListName' in a or 'ElemName' in a or 'MapTitle' in a or 'AreaName' in a or 'PublicArt.bin/Text' in a)
    add(('name ' if nm else 'sys ')+a,s,'menu')
for a,s,e in g('chara'): add('name '+a.split('.')[0],s,'chara')
json.dump(units,open('text/units.json','w'),ensure_ascii=False,indent=0)
import collections
c=collections.Counter(); 
for u in units: c[u[3]]+=len(u[2])
print(len(units),c)
# 작업 분할
jobs=[]
def split(grps,name,parts):
    U=[u for u in units if u[3] in grps]; tot=sum(len(u[2])+6 for u in U); acc=0; cur=[]; k=1
    for u in U:
        cur.append(u); acc+=len(u[2])+6
        if acc>=tot*k/parts: jobs.append((f'{name}{k}',cur)); cur=[]; k+=1
    if cur: jobs[-1][1].extend(cur)
split(['ev'],'ev',5); split(['talk'],'talk',6); split(['sys','item'],'sys',1); split(['quest'],'quest',1); split(['menu'],'menu',3); split(['chara'],'chara',1)
for j,U in jobs:
    open(f'text/jobs/{j}.txt','w').write(''.join(f'#{n} [{l}]\n{t}\n' for n,l,t,_ in U)); print(j,len(U),sum(len(u[2]) for u in U))
