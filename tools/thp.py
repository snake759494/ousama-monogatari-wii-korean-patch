"""THP 프레임 추출 / 밀착 인화: python thp.py <이름접두> <열> 파일..."""
import struct,io,sys,os
from PIL import Image,ImageDraw
class THP:
    def __init__(s,p):
        s.f=open(p,'rb'); h=s.f.read(0x30)
        assert h[:4]==b'THP\0'
        s.ver,s.buf,s.aud=struct.unpack('>3I',h[4:16]); s.fps,=struct.unpack('>f',h[16:20])
        s.n,s.first,s.dsize,s.comp,s.offs,s.data,s.last=struct.unpack('>7I',h[20:48])
        s.f.seek(s.comp); nc,=struct.unpack('>I',s.f.read(4)); ids=s.f.read(16)[:nc]
        s.w,s.h=struct.unpack('>2I',s.f.read(8)); s.nc=nc; s.ids=ids
        s.f.seek(s.offs); o=[0]+list(struct.unpack(f'>{s.n}I',s.f.read(4*s.n))) if s.offs else None
        if o is None:
            o=[0]; pos=s.data; sz=s.first
            for i in range(s.n):
                s.f.seek(pos); nx,=struct.unpack('>I',s.f.read(4)); pos+=sz; o.append(pos-s.data); sz=nx
        s.o=o
    def raw(s,i):
        s.f.seek(s.data+s.o[i]); return s.f.read(s.o[i+1]-s.o[i])
    def jpg(s,i):
        r=s.raw(i); hl=8+4*s.nc; n,=struct.unpack('>I',r[8:12]); return r[hl:hl+n]
    def img(s,i): return Image.open(io.BytesIO(esc(s.jpg(i)))).convert('RGB')
def esc(d):
    i=d.index(b'\xff\xda'); L,=struct.unpack('>H',d[i+2:i+4]); st=i+2+L; e=d.rindex(b'\xff\xd9')
    b=d[st:e]
    return d[:st]+b.replace(b'\xff',b'\xff\x00')+d[e:]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    def sheet(p,out,k=30,cols=6,tw=300):
        t=THP(p); th=int(tw*t.h/t.w); im=Image.new('RGB',(cols*tw,((k-1)//cols+1)*th)); d=ImageDraw.Draw(im)
        for j in range(k):
            i=min(t.n-1,int((j+.5)*t.n/k)); f=t.img(i).resize((tw,th)); x,y=j%cols*tw,j//cols*th; im.paste(f,(x,y)); d.text((x+2,y+2),str(i),fill='yellow')
        im.save(out,quality=85); print(os.path.basename(p),t.n,round(t.fps,2),t.w,t.h,t.nc,round(t.n/t.fps,1),flush=True)
    for p in sys.argv[2:]:
        try: sheet(p,f'x/{sys.argv[1]}_{os.path.basename(p)[:-4]}.jpg')
        except Exception as e: print(p,repr(e))
