"""img/ko 의 그림을 원본과 같은 크기·형식으로 되넣는다 -> patch/files"""
import os,sys,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,gx,pk
from PIL import Image
import tex
from imgs import WANT,rec,load
def enc(raw,w,h,f,ko):
    """바뀐 블록만 다시 부호화"""
    o=np.array(gx.decode(raw,w,h,f)); n=np.array(ko.convert('RGBA')); assert o.shape==n.shape,(o.shape,n.shape)
    bw,bh=(4,4) if f==14 else gx.BLK[f][:2]; bs=8 if f==14 else bw*bh*gx.BLK[f][2]//8; out=bytearray(raw); ch=0
    BW,BH=gx.BLK[f][:2]; nx=-(-w//BW)
    for y in range(0,h,bh):
        for x in range(0,w,bw):
            A,B=o[y:y+bh,x:x+bw],n[y:y+bh,x:x+bw]
            if (A==B).all() or (A[...,3].max()==0 and B[...,3].max()==0): continue
            c=np.zeros((bh,bw,4),np.uint8); c[:B.shape[0],:B.shape[1]]=B
            if f==14: e=tex.cmpr_block([tuple(int(v) for v in p) for p in c.reshape(-1,4)]); i=(y//8*nx+x//8)*4+(y%8//4)*2+(x%8//4)
            else: e=tex.encode(Image.fromarray(c,'RGBA'),f); i=y//bh*nx+x//bw
            out[i*bs:i*bs+bs]=e; ch+=1
    return bytes(out),ch
def run():
    F={}
    for k in WANT:
        u,w,h,f,raw,pal,pf=load(k); new,ch=enc(raw,w,h,f,Image.open(f'img/ko/{k}.png')); assert len(new)==len(raw); n=0
        for p in sorted({x.replace('\\','/').replace('ext/files/','').split('|')[0] for x in rec(k)['use']}):
            if p not in F:
                b=open('ext/files/'+p,'rb').read(); F[p]=[bytearray(pk.unlz(b) if b[:1]==b'\x10' else b),b[:1]==b'\x10']
            b=F[p][0]; i=b.find(raw); assert i>=0,(k,p)
            while i>=0: b[i:i+len(raw)]=new; n+=1; i=b.find(raw,i+len(raw))
        print(k,ch,n,end=' / ')
    for p,(b,z) in F.items():
        os.makedirs(os.path.dirname('patch/files/'+p),exist_ok=True); open('patch/files/'+p,'wb').write(pk.lz(bytes(b)) if z else bytes(b))
    print('\n파일',len(F),[p for p in F if F[p][1]])
if __name__=='__main__': run()
