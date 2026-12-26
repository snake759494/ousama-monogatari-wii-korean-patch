"""GX 텍스처 디코드(numpy) + 컨테이너 순회. 인코드는 gxenc 참고"""
import struct,sys,os,re,hashlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pk, u8
from PIL import Image
BLK={0:(8,8,4),1:(8,4,8),2:(8,4,8),3:(4,4,16),4:(4,4,16),5:(4,4,16),6:(4,4,32),8:(8,8,4),9:(8,4,8),10:(4,4,16),14:(8,8,4)}
FN={0:'I4',1:'I8',2:'IA4',3:'IA8',4:'565',5:'5A3',6:'RGBA8',8:'C4',9:'C8',10:'C14',14:'CMPR'}
def size(w,h,f):
    bw,bh,b=BLK[f]; return -(-w//bw)*-(-h//bh)*bw*bh*b//8
def c565(v):
    v=v.astype(np.uint32); return np.stack([((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,np.full(v.shape,255)],-1).astype(np.uint8)
def c5a3(v):
    v=v.astype(np.uint32)
    a=np.stack([((v>>10)&31)*255//31,((v>>5)&31)*255//31,(v&31)*255//31,np.full(v.shape,255)],-1)
    b=np.stack([((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17,((v>>12)&7)*255//7],-1)
    return np.where((v&0x8000)[...,None]>0,a,b).astype(np.uint8)
def cia8(v):
    i=(v&255).astype(np.uint8); return np.stack([i,i,i,(v>>8).astype(np.uint8)],-1)
def untile(a,w,h,bw,bh):
    nx=-(-w//bw); ny=-(-h//bh)
    a=a.reshape((ny,nx,bh,bw)+a.shape[2:] if a.ndim>2 else (ny,nx,bh,bw))
    a=a.swapaxes(1,2); return a.reshape((ny*bh,nx*bw)+a.shape[4:])[:h,:w]
def decode(d,w,h,f,pal=None,pf=2):
    bw,bh,b=BLK[f]; n=size(w,h,f); d=np.frombuffer(d[:n],np.uint8)
    if len(d)<n: d=np.concatenate([d,np.zeros(n-len(d),np.uint8)])
    if f in(0,8): v=np.stack([d>>4,d&15],-1).reshape(-1)
    elif f in(1,2,9): v=d
    elif f in(3,4,5,10): v=d.reshape(-1,2).astype(np.uint16); v=v[:,0]<<8|v[:,1]
    if f==0: i=(v*17).astype(np.uint8); c=np.stack([i,i,i,np.full(i.shape,255,np.uint8)],-1)
    elif f==1: c=np.stack([v,v,v,np.full(v.shape,255,np.uint8)],-1)
    elif f==2: i=(v&15)*17; c=np.stack([i,i,i,(v>>4)*17],-1).astype(np.uint8)
    elif f==3: c=cia8(v)
    elif f==4: c=c565(v)
    elif f==5: c=c5a3(v)
    elif f in(8,9,10):
        p=np.frombuffer(pal,'>u2'); q={0:cia8,1:c565,2:c5a3}[pf](p); c=q[np.minimum(v.astype(np.uint16)&0x3fff,len(q)-1)]
    elif f==6:
        x=d.reshape(-1,4,16); c=np.stack([x[:,0:2].reshape(-1,32)[:,1::2],x[:,2:4].reshape(-1,32)[:,0::2],x[:,2:4].reshape(-1,32)[:,1::2],x[:,0:2].reshape(-1,32)[:,0::2]],-1)
    elif f==14:
        x=d.reshape(-1,8); c0=x[:,0].astype(np.uint16)<<8|x[:,1]; c1=x[:,2].astype(np.uint16)<<8|x[:,3]
        a=c565(c0).astype(int); e=c565(c1).astype(int); g=(c0>c1)[:,None]
        p2=np.where(g,(2*a+e)//3,(a+e)//2); p3=np.where(g,(a+2*e)//3,(a+e)//2*[1,1,1,0]); 
        P=np.stack([a,e,p2,p3],1).astype(np.uint8)
        bits=x[:,4:8]; ix=np.stack([(bits>>s)&3 for s in(6,4,2,0)],-1).reshape(-1,16)
        t=P[np.arange(len(P))[:,None],ix].reshape(-1,4,4,4,4)  # sb,y,x,c
        t=t.swapaxes(1,1); c=np.concatenate([np.concatenate([t[:,0],t[:,1]],2),np.concatenate([t[:,2],t[:,3]],2)],1)
        return Image.fromarray(untile(c.reshape(-1,64,4).reshape(-1,4)[None].reshape(-1,1,4).reshape(len(c)*64,4),w,h,8,8) if 0 else _ut(c,w,h,8,8),'RGBA')
    return Image.fromarray(_ut(c.reshape(-1,bh,bw,4),w,h,bw,bh),'RGBA')
def _ut(c,w,h,bw,bh):
    nx=-(-w//bw); ny=-(-h//bh); return c.reshape(ny,nx,bh,bw,4).swapaxes(1,2).reshape(ny*bh,nx*bw,4)[:h,:w].copy()
def tpl(b):
    """[(w,h,fmt,dataoff,pal,pf)]"""
    n,o=struct.unpack_from('>II',b,4); r=[]
    for i in range(n):
        io,po=struct.unpack_from('>II',b,o+i*8); h,w,f,do=struct.unpack_from('>HHII',b,io); pal=None;pf=2
        if po: cnt,_,pf,pdo=struct.unpack_from('>HHII',b,po); pal=b[pdo:pdo+cnt*2]
        r.append((w,h,f,do,pal,pf))
    return r
def tex0(d):
    out=[];p=0
    pl={}
    while True:
        p=d.find(b'PLT0',p)
        if p<0: break
        do,no,pf,n=struct.unpack_from('>IIIH',d,p+0x10); nl=u=struct.unpack_from('>I',d,p+no-4)[0]
        if nl<256: pl[d[p+no:p+no+nl]]=(d[p+do:p+do+n*2],pf)
        p+=4
    p=0
    while True:
        p=d.find(b'TEX0',p)
        if p<0: break
        ver=struct.unpack_from('>I',d,p+8)[0]; do,no=struct.unpack_from('>II',d,p+16)
        w,h,f=struct.unpack_from('>HHI',d,p+0x1c)
        if ver in(1,2,3) and f in BLK and 0<w<=1024 and 0<h<=1024 and no<0x4000000:
            nl=struct.unpack_from('>I',d,p+no-4)[0]; nm=d[p+no:p+no+nl]
            pal,pf=pl.get(nm,(None,2))
            if pal is None and pl and f in(8,9,10): pal,pf=list(pl.values())[0]
            out.append((nm.decode('latin1'),w,h,f,p+do,pal,pf))
        p+=4
    return out
def walk(b,path):
    """yield (path, w,h,fmt,raw,pal,pf)"""
    if b[:1]==b'\x10' and b[5:9]==b'PCKG': b=pk.unlz(b)
    if pk.is_pk(b):
        for e in pk.entries(b): yield from walk(e[2],path+'|'+e[0])
    elif b[:4]==b'\x55\xaa\x38\x2d':
        for n,d in u8.parse(b):
            if d is not None: yield from walk(d,path+'|'+n)
    elif b[:4]==b'\0\x20\xaf\x30':
        for i,(w,h,f,o,p,pf) in enumerate(tpl(b)): yield path+(f'#{i}' if i else ''),w,h,f,b[o:o+size(w,h,f)],p,pf
    elif b[:4]==b'bres':
        for n,w,h,f,o,p,pf in tex0(b): yield path+'|'+n,w,h,f,b[o:o+size(w,h,f)],p,pf
