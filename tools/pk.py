"""PCKG 컨테이너 + LZ10"""
import struct
u32=lambda b,o:struct.unpack_from('>I',b,o)[0]
def is_pk(b): return b[:4]==b'PCKG'
def entries(b):
    """[(name, namefield, data, hdrsize, pos, stride)]"""
    o=0x20; r=[]
    while o+0x20<=len(b):
        st,sz,h=struct.unpack_from('>III',b,o)
        if h not in(0x20,0x40,0x60,0x80): break
        nf=b[o+12:o+h]; r.append((nf.split(b'\0')[0].decode('cp932').strip(),nf,b[o+h:o+h+sz],h,o,st))
        if st==0: break
        o+=st
    return r
def unlz(b):
    assert b[0]==0x10
    n=int.from_bytes(b[1:4],'little'); o=4; out=bytearray()
    while len(out)<n:
        f=b[o]; o+=1
        for k in range(8):
            if len(out)>=n: break
            if f&(0x80>>k):
                v=b[o]<<8|b[o+1]; o+=2; l=(v>>12)+3; d=(v&0xfff)+1
                for _ in range(l): out.append(out[-d])
            else: out.append(b[o]); o+=1
    return bytes(out)
def lz(b, chain=48):
    """LZ10 압축 (거리 2 이상: VRAM 안전)"""
    n=len(b); out=bytearray([0x10])+n.to_bytes(3,'little'); pos={}; i=0
    def add(i):
        k=b[i:i+3]
        if len(k)==3: pos.setdefault(k,[]).append(i)
    while i<n:
        fi=len(out); out.append(0); f=0
        for k in range(8):
            if i>=n: break
            best=0;bd=0
            c=pos.get(b[i:i+3])
            if c:
                m=min(18,n-i); cnt=0
                for p in reversed(c):
                    d=i-p
                    if d>4096: break
                    if d<2: continue
                    cnt+=1
                    if cnt>chain: break
                    if best and b[p+best]!=b[i+best]: continue
                    l=3
                    while l<m and b[p+l]==b[i+l]: l+=1
                    if l>best:
                        best=l;bd=d
                        if l==m: break
            if best>=3:
                f|=0x80>>k; v=(best-3)<<12|(bd-1); out+=bytes([v>>8,v&255])
                for j in range(i,i+best): add(j)
                i+=best
            else: out.append(b[i]); add(i); i+=1
        out[fi]=f
    return bytes(out)
