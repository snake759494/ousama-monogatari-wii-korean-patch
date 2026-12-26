import json,os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import gx
IX=json.load(open('text/images.json',encoding='utf8'))  # 그림 번호 -> 원본 위치
WANT=[8,9,10,11,27,66,67,68,69,70,71,72,73,74,75,76,78,82,84,85,86,87,88,89,90,91,92,93,94,96,98,99,100,101,102,105,106,107,108,109,110,111,112,'L764','L976','L977','L978','M197']
def rec(k): return IX[str(k)]
def load(k):
    v=rec(k); u=v['use'][0].replace('\\','/').replace('ext/files/',''); p=u.split('|')[0]
    for n,w,h,f,raw,pal,pf in gx.walk(open('ext/files/'+p,'rb').read(),p):
        if n==u: return u,w,h,f,raw,pal,pf
if __name__=='__main__':
    from PIL import Image,ImageDraw
    os.makedirs('img',exist_ok=True); L=[]
    for k in WANT:
        u,w,h,f,raw,pal,pf=load(k); im=gx.decode(raw,w,h,f,pal,pf); im.save(f'img/{k}.png')
        if k not in(111,112): L.append((k,im))
    W=1500;x=y=rh=0;o=Image.new('RGB',(W,2600),(70,90,140));d=ImageDraw.Draw(o)
    for k,im in L:
        s=1 if im.width>500 else 2; im=im.resize((im.width*s,im.height*s),0)
        if x+im.width>W: x=0;y+=rh+18;rh=0
        o.paste(im,(x,y+14),im); d.text((x,y),str(k),fill='yellow'); x+=im.width+8; rh=max(rh,im.height)
    print('그림',len(WANT))
