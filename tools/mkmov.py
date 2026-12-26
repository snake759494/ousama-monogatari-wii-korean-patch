"""오프닝 로고 영상 두 편에 작은 한글 제목을 자막처럼 넣는다. 프레임 크기는 그대로 유지."""
import os,sys,io,struct,shutil;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import thp,redraw as R
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
JOB={'Mov_Op.thp':(10,24,300,312),'Mov_05.thp':(1764,1780,2055,2066)}
def segs(d):
    i=2;o=[]
    while d[i+1]!=0xDA: L=struct.unpack('>H',d[i+2:i+4])[0]; o.append((d[i+1],d[i:i+2+L])); i+=2+L
    return o,i
def unesc(j):
    s,i=segs(j); L=struct.unpack('>H',j[i+2:i+4])[0]; st=i+2+L; e=j.rindex(b'\xff\xd9')
    return b'\xff\xd8'+b''.join(x for m,x in s if not 0xE0<=m<=0xEF)+j[i:st]+j[st:e].replace(b'\xff\x00',b'\xff')+j[e:e+2]
_cap=None
def cap():
    global _cap
    if _cap is None:
        m=R.textmask('왕님이야기',R.HV,19,300,0,track=5); _cap=R.put(Image.new('RGBA',(640,368),(0,0,0,0)),m,320,326,[(2.8,(60,8,4)),(1.2,(110,20,10))],(255,250,236))
    return _cap
def job(a):
    p,i=a; t=thp.THP(p); r=t.raw(i); j=t.jpg(i); im=Image.open(io.BytesIO(thp.esc(j))); q=im.quantization; im.draft('YCbCr',None); im=im.convert('RGB')
    x0,x1,y0,y1=JOB[os.path.basename(p)]; al=min(1,max(0,(i-x0)/(x1-x0)),max(0,(y1-i)/(y1-y0)))
    c=cap().copy(); c.putalpha(c.getchannel('A').point(lambda v:int(v*al))); n=im.convert('RGBA'); n.alpha_composite(c); n=n.convert('RGB')
    for k in range(40):
        f=1+k*.04; qt={a:[min(255,round(v*f)) for v in b] for a,b in q.items()}
        b=io.BytesIO(); n.save(b,'JPEG',qtables=qt,subsampling=2); e=unesc(b.getvalue())
        if len(e)<=len(j): break
    else: raise SystemExit(f'{p} {i} 크기 초과')
    h=8+4*t.nc; return i,r[:h]+e+bytes(len(j)-len(e))+r[h+len(j):],k
if __name__=='__main__':
    for n,(a,_,_,b) in JOB.items():
        s='ext/files/0_movie/'+n; d='patch/files/0_movie/'+n; os.makedirs(os.path.dirname(d),exist_ok=True)
        if os.path.exists(d): os.remove(d)
        shutil.copyfile(s,d); t=thp.THP(s)
        print([hex(m) for m,x in segs(t.jpg(30))[0]])
        with ProcessPoolExecutor(3) as ex, open(d,'r+b') as f:
            K=[]
            for i,r,k in ex.map(job,[(s,i) for i in range(a+1,b)],chunksize=16):
                assert len(r)==t.o[i+1]-t.o[i]; f.seek(t.data+t.o[i]); f.write(r); K.append(k)
        print(n,len(K),'양자화 배율 최대',1+max(K)*.04,'평균',1+sum(K)/len(K)*.04)
