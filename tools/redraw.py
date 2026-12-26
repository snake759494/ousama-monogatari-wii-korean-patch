"""일본어 그림을 한글로 다시 그린다: img/<번호>.png -> img/ko/<번호>.png"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
import numpy as np,cv2
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HV=W+'/fonts/NanumSquareNeo-eHv.ttf'; EB=W+'/fonts/NanumSquareNeo-dEb.ttf'
S=8
def glyphs(text,font,size,rot,track):
    """글자를 하나씩 살짝 기울여 S배로 그린 마스크"""
    ft=ImageFont.truetype(font,round(size*S)); x=0; P=[]
    for i,c in enumerate(text):
        if c==' ': x+=ft.getlength(' ')*.8+track*S; continue
        P.append((c,x,i)); x+=ft.getlength(c)+track*S
    m=Image.new('L',(int(x)+80*S//4,int(size*S*2)),0)
    for c,px,i in P:
        g=Image.new('L',(int(size*S*1.6),int(size*S*1.6)),0); ImageDraw.Draw(g).text((g.width/2,g.height/2),c,fill=255,font=ft,anchor='mm')
        a=((i*37+ord(c))%5-2)/2*rot; dy=((i*53+ord(c))%5-2)/2*rot*.12*S
        if a: g=g.rotate(a,Image.BICUBIC)
        X=int(px+ft.getlength(c)/2-g.width/2)+10*S; Y=int(m.height/2-g.height/2+dy)
        m.paste(ImageChops.lighter(m.crop((X,Y,X+g.width,Y+g.height)),g),(X,Y))
    return m.crop(m.getbbox())
def textmask(text,font,h,maxw,rot=0,track=0,spread=False):
    """잉크 높이 h, 폭 maxw 이하(S배)"""
    s=h; m=glyphs(text,font,s,rot,track)
    for _ in range(3): s*=h*S/m.height; m=glyphs(text,font,s,rot,track)
    if spread and m.width<maxw*S: 
        t=track+(maxw-m.width/S)/max(1,len(text)-1); m=glyphs(text,font,s,rot,t)
    if m.width>maxw*S: m=m.resize((int(maxw*S),m.height),Image.LANCZOS)
    return m
def put(im,m,cx,cy,layers,fill,align='c'):
    """layers: [(두께px,색)] 바깥->안쪽, fill: 색 또는 (위,아래)"""
    w,h=im.size; M=Image.new('L',(w*S,h*S),0)
    x=cx*S-m.width/2 if align=='c' else cx*S if align=='l' else cx*S-m.width; M.paste(m,(int(x),int(cy*S-m.height/2)))
    big=np.array(M); out=np.array(im.convert('RGBA')).astype(float)
    def comp(mask,col):
        nonlocal out
        a=np.array(Image.fromarray(mask).resize((w,h),Image.BOX)).astype(float)/255; a=a[...,None]
        c=np.array(col,float); c=c if c.ndim>1 else np.broadcast_to(c,(h,w,3))
        oa=out[...,3:]/255; na=a+oa*(1-a); rgb=(c*a+out[...,:3]*oa*(1-a))/np.maximum(na,1e-6)
        out=np.concatenate([np.where(na>0,rgb,out[...,:3]),na*255],-1)
    for r,c in layers:
        k=int(r*S)*2+1; comp(cv2.dilate(big,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))),c)
    if isinstance(fill[0],tuple):
        y0=cy-m.height/S/2; y1=cy+m.height/S/2; t=np.clip((np.arange(h)-y0)/(y1-y0),0,1)[:,None,None]
        fill=(np.array(fill[0])*(1-t)+np.array(fill[1])*t)*np.ones((h,w,1))
    comp(big,fill); return Image.fromarray(out.round().clip(0,255).astype(np.uint8),'RGBA')
def rowfill(im,b):
    a=np.array(im).astype(float); x0,y0,x1,y1=b; rng=np.random.RandomState(1)
    L=a[y0:y1,x0-3:x0].mean(1); R=a[y0:y1,x1:x1+3].mean(1); t=np.linspace(0,1,x1-x0)[None,:,None]
    f=L[:,None]*(1-t)+R[:,None]*t; f[...,:3]+=rng.normal(0,2,(y1-y0,x1-x0,1)); a[y0:y1,x0:x1]=f
    return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
def clear(im,b): im=im.copy(); im.paste((0,0,0,0),b); return im
BR=(60,30,8)
def swirl(im,xl,xr,text,font,yc,h,layers,fill,ov,rot=2):
    cx=(xl+xr)/2; w=im.width; mw=xr-xl-2*layers[0][0]; xl-=4; xr+=4
    m=textmask(text,font,h,mw,rot,track=.6); nl=cx-m.width/S/2-layers[0][0]; nr=cx+m.width/S/2+layers[0][0]
    o=Image.new('RGBA',im.size,(0,0,0,0)); L=im.crop((0,0,xl,im.height)); R=im.crop((xr,0,w,im.height))
    o.alpha_composite(L,(max(0,round(nl-xl+ov)),0)); q=round(nr-xr-ov)+xr; o.alpha_composite(R,(q,0))
    return put(o,m,cx,yc,layers,fill)
RED=((165,52,24),(134,22,10)); CR=(204,186,150)
def run():
    os.makedirs(W+'/img/ko',exist_ok=True); I=lambda k:Image.open(f'{W}/img/{k}.png').convert('RGBA'); sv=lambda k,im:im.save(f'{W}/img/ko/{k}.png')
    # 예/아니요
    for k,t,b,h,c,o in ((8,'아니요',(11,9,84,37),22,(255,255,255),(56,24,8)),(9,'아니요',(11,9,84,37),22,(158,158,150),(60,26,8)),(10,'예',(8,11,58,39),23,(255,255,255),(56,24,8)),(11,'예',(8,11,58,39),23,(158,158,150),(60,26,8)),
        (106,'아니요',(11,9,98,42),24,(236,236,232),(58,22,6)),(107,'아니요',(11,9,98,42),24,(150,150,146),(54,24,8)),(108,'예',(14,9,75,42),25,(236,236,232),(58,22,6)),(109,'예',(14,9,75,42),25,(150,150,146),(54,24,8))):
        im=rowfill(I(k),b); m=textmask(t,HV,h,b[2]-b[0]-8,3); sv(k,put(im,m,(b[0]+b[2])/2,(b[1]+b[3])/2,[(2.6,o)],c))
    # 소용돌이 제목
    d=((3.6,(62,38,10)),(2.0,CR)); d66=((3.6,(62,38,10)),(2.0,(224,208,160)))
    sv(66,swirl(I(66),55,234,'임금님 전람회',HV,22,28,d66,((192,44,16),(178,10,0)),4))
    for k,xl,xr,t,yc,h in ((68,62,293,'몇 시에 일어날까?',22.5,28),(69,56,403,'그림을 골라 주세요',22.5,28),(82,58,166,'불러오기',20,28),(87,55,422,'임금님의 존함은?',20,28),(101,52,226,'옵션',21.5,28)): sv(k,swirl(I(k),xl,xr,t,HV,yc,h,d,RED,4))
    g=((3.4,(70,66,84)),(2.0,CR))
    for k,xl,xr,t in ((84,54,229,'왕국의 영토'),(85,59,265,'퀘스트 정보'),(86,56,194,'세계 지도')):
        im=I(k); px=np.array(im); op=px[(px[...,3]>60)&(px[...,3]<200)][:,:3]; oc=tuple(int(v) for v in np.median(op,0)); al=int(np.median(px[(px[...,3]>60)&(px[...,3]<230)][:,3]))
        cx=(xl+xr)/2; m=textmask(t,HV,27,xr-xl-7,2,track=.6); xl-=4; xr+=4
        # 반투명 바깥 테두리: 소용돌이만 옮기고 테두리는 같은 알파로
        o=Image.new('RGBA',im.size,(0,0,0,0)); nl=cx-m.width/S/2-3.6; nr=cx+m.width/S/2+3.6
        halo=put(o,m,cx,21,[(3.8,oc)],oc); a=np.array(halo); a[...,3]=(a[...,3].astype(int)*al//255); halo=Image.fromarray(a,'RGBA')
        L=im.crop((0,0,xl,im.height)); R=im.crop((xr,0,im.width,im.height)); base=Image.new('RGBA',im.size,(0,0,0,0)); base.paste(L,(round(nl-xl+3),0)); base.paste(R,(round(nr-xr-3)+xr,0))
        A,B=np.array(base).astype(int),np.array(halo).astype(int); take=(B[...,3]>A[...,3])[...,None]; mix=np.where(take,B,A).astype(np.uint8)
        sv(k,put(Image.fromarray(mix,'RGBA'),m,cx,21,[(2.0,CR)],RED))
    gr=((2.4,(255,255,255)),)
    for k,xl,xr,t,yc,h in ((67,57,197,'직업 설명',17.5,25),(105,56,225,'게임 규칙',17,25),('L977',58,200,'조작 설명',18,25)): sv(k,swirl(I(k),xl,xr,t,EB,yc,h,gr,(16,52,28),2))
    sv(27,swirl(I(27),25,173,'의뢰인이 보낸 선물',EB,10,14.5,((2.2,(52,44,28)),),(200,200,180),2,0))
    sv(99,swirl(I(99),32,131,'전리품',HV,17.5,28,((3,(58,48,34)),),(216,208,16),2,0))
    # 글자만
    for k,t,h in ((70,'왕국 플랜',29),(71,'국민 목록',29),(78,'왕국 정보',29),(98,'의견함',29),(100,'저장',28),(102,'보물창고',29)):
        im=I(k); bb=im.point(lambda v:v).getchannel('A').point(lambda v:255 if v>40 else 0).getbbox(); m=textmask(t,EB,h,bb[2]-bb[0]-5,2,track=.5)
        cx=(bb[0]+bb[2])/2 if k!=98 else bb[0]+2.6+m.width/S/2
        sv(k,put(Image.new('RGBA',im.size,(0,0,0,0)),m,cx,(bb[1]+bb[3])/2,[(2.7,(58,22,8))],(232,232,230)))
    y=[(2.2,(104,6,0))]
    im=clear(I(88),(54,0,300,32)); sv(88,put(im,textmask('버튼을 눌러 주세요',EB,22,236,0,spread=True),176,16.5,y,(255,204,0)))
    im=clear(I(96),(69,0,318,40)); sv(96,put(im,textmask('버튼을 눌러 주세요',EB,24.5,238,0,spread=True),193,20.5,y,(255,204,0)))
    for a,b,t in ((89,90,'이어하기'),(91,92,'옵션'),(93,94,'처음부터')):
        f,mm=I(a),I(b); m=textmask(t,HV,17.5,mm.width-8,0,track=1.2)
        sv(b,put(Image.new('RGBA',mm.size,(255,255,255,255)),m,mm.width/2,mm.height/2,[],(0,0,0))); sv(a,put(Image.new('RGBA',f.size,(255,255,255,255)),m,f.width/2,f.height/2,[(3,(0,0,0))],(0,0,0)))
    # 탭
    for k,t,b,c,o in ((72,'설계도',(72,16,161,45),(204,204,186),(116,98,40)),(73,'전리품',(67,16,158,45),(204,204,186),(116,98,40)),(74,'중요',(82,16,147,45),(204,204,186),(116,98,40)),
        (75,'설계도',(70,13,161,49),(184,62,22),(234,232,224)),(76,'중요',(79,13,146,49),(184,62,22),(234,232,224)),('L764','전리품',(65,13,158,49),(184,62,22),(234,232,224))):
        im=rowfill(I(k),b); on=k in(75,76,'L764'); m=textmask(t,EB,24,b[2]-b[0]-6,1,track=1.5); sv(k,put(im,m,(b[0]+b[2])/2,29 if on else 30.5,[(2.6 if on else 1.2,o)],c))
    im=clear(I('L976'),(20,0,204,26)); sv('L976',put(im,textmask('눈차크 설명으로',EB,17.5,176,0,track=.3),24,13,gr,(16,52,28),'l'))
    im=clear(I('L978'),(0,0,186,26)); sv('L978',put(im,textmask('Wii 리모컨 설명으로',EB,17.5,178,0,track=.1),182,13,gr,(16,52,28),'r'))
    # 세이브 배너: 후리가나 자리에
    im=I(110); a=np.array(im); a[3:15,38:158]=a[1:2,38:158]; im=Image.fromarray(a,'RGBA'); sv(110,put(im,textmask('왕님이야기',EB,9.5,110,0,track=3),97,8.6,[(1.3,(20,8,8))],(255,255,255)))
    # 타이틀 양탄자: 로고 아래 작은 글씨
    im=I('M197'); sv('M197',put(im,textmask('왕님이야기',HV,17,150,0,track=5),256,173,[(2.6,(40,20,12)),(1.8,(236,216,164))],(186,30,16)))
if __name__=='__main__':
    run(); from imgs import WANT
    L=[(k,Image.open(f'{W}/img/ko/{k}.png').convert('RGBA'),Image.open(f'{W}/img/{k}.png').convert('RGBA')) for k in WANT if k not in(111,112)]
    WW=1900;x=y=rh=0;o=Image.new('RGB',(WW,3200),(70,90,140));dr=ImageDraw.Draw(o)
    for k,a,b in L:
        s=2 if a.width<500 else 1; a=a.resize((a.width*s,a.height*s),0); b=b.resize(a.size,0)
        if x+a.width>WW: x=0;y+=rh+18;rh=0
        o.paste(b,(x,y+14),b); o.paste(a,(x,y+16+a.height),a); dr.text((x,y),str(k),fill='yellow'); x+=a.width+8; rh=max(rh,2*a.height+2)
    o.crop((0,0,WW,y+rh+20)).save(W+'/x/imgs2.png')
