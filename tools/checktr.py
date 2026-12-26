import sys,re,glob,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/text/'
H=re.compile(r'(?m)^#(\d+)(?: \[([^\n]*)\])?[ \t]*\n')
def parse(t):
    ms=list(H.finditer(t)); r={}
    for i,m in enumerate(ms):
        r[int(m.group(1))]=(m.group(2) or '',t[m.end():ms[i+1].start() if i+1<len(ms) else len(t)].rstrip('\n'))
    return r
W=lambda t:sum(1 if ord(c)<128 else 2 for c in t)
TAG=re.compile(r'<[^>]*>')
def check(job):
    src=parse(open(f'{B}jobs/{job}.txt',encoding='utf8').read()); out={}
    for f in sorted(glob.glob(f'{B}out/{job}.txt')+glob.glob(f'{B}out/{job}.p*.txt')): out.update(parse(open(f,encoding='utf8').read()))
    er=[]
    for n,(k,s) in src.items():
        if n not in out: er.append((n,'누락')); continue
        t=out[n][1]
        if s.strip() and not t.strip(): er.append((n,'빈 번역')); continue
        a,b=sorted(TAG.findall(s)),sorted(TAG.findall(t))
        if a!=b: er.append((n,f'태그 불일치 원문만:{[x for x in a if a.count(x)>b.count(x)]} 번역만:{[x for x in b if b.count(x)>a.count(x)]}'))
        if sorted(re.findall(r'%[sd]|%\d*d',s))!=sorted(re.findall(r'%[sd]|%\d*d',t)): er.append((n,'% 불일치'))
        p=TAG.sub('',t)
        m=re.search('[ぁ-んァ-ヶ一-龥ｦ-ﾟー]',p)
        if m: er.append((n,f'일본어 남음 {m.group()}'))
        for c in set(p):
            if '가'<=c<='힣' or c=='\n': continue
            try: c.encode('cp932')
            except UnicodeEncodeError: er.append((n,f'쓸 수 없는 글자 {c!r}'))
        if re.search('[ㄱ-ㅎㅏ-ㅣ]',p): er.append((n,'낱자모 사용 불가'))
        dlg=k.startswith(('ev','talk'))
        sp=re.split('<fb>|<waitkey>',s); tp=re.split('<fb>|<waitkey>',t)
        cl=lambda x:TAG.sub('',x).strip('\n').split('\n')
        lim=max([W(l.rstrip()) for q in sp for l in cl(q)]+[34 if dlg else 0 if k.startswith('name') else 26])
        if k.startswith('name'): lim=max(lim,8)
        if re.search(r'<scale=1[1-9]\d',s): pass
        for i,q in enumerate(tp):
            L=cl(q); o=len(cl(sp[i])) if i<len(sp) else 1
            if len(L)>max(o,3 if dlg else 0): er.append((n,f'{i+1}쪽 줄 수 {len(L)} > {max(o,3 if dlg else 0)}'))
            for l in L:
                if W(l.rstrip())>lim: er.append((n,f'폭 {W(l.rstrip())} > {lim}: {l}'))
    return src,out,er
if __name__=='__main__':
    for j in sys.argv[1:]:
        s,o,e=check(j); print(j,'단위',len(s),'번역',len(o),'오류',len(e))
        for x in e[:80]: print('  #%d %s'%x)
