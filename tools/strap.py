import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
R='fonts/NanumSquareNeo-'
def line(d,x,y,parts,size,maxw):
    f=lambda b:ImageFont.truetype(R+('dEb' if b else 'cBd')+'.ttf',size)
    while sum(f(b).getlength(t) for t,c,b in parts)>maxw: size-=.5; f=lambda b:ImageFont.truetype(R+('dEb' if b else 'cBd')+'.ttf',size)
    for t,c,b in parts: d.text((x,y),t,fill=c,font=f(b),anchor='ls'); x+=f(b).getlength(t)
BL=(0,160,220);GY=(128,128,128);RD=(224,0,16)
for k in (111,112):
    im=Image.open(f'img/{k}.png').convert('RGB'); d=ImageDraw.Draw(im); W=(255,255,255)
    for y in range(348,358):
        for x in range(163,188):
            c=im.getpixel((x,y))
            if c[2]>c[0]+3: im.putpixel((x,y),(254,243,232) if y<353 else W)
    d.rectangle((38,357,600,440),fill=W); d.rectangle((276,350,600,360),fill=W)
    if k==111:
        d.rectangle((254,217,600,286),fill=W)
        line(d,259,247,[('주위에 사람이나 물건이 없는지',GY,0)],22,336); line(d,259,275,[('잘 확인해 주세요',GY,0)],22,336)
    else:
        d.rectangle((292,217,600,312),fill=W)
        line(d,299,247,[('확장 컨트롤러를 사용할 때는',GY,0)],22,296); line(d,299,275,[('스트랩 끈을 ',GY,0),('플러그의 고리',RD,1),('에',GY,0)],22,296); line(d,299,303,[('걸어 주세요',GY,0)],22,296)
    line(d,43,377,[('스트랩을 손목에 걸고 ',BL,0),('스토퍼',RD,1),('를 조여 고정해 주세요',BL,0)],22,556)
    line(d,43,405,[('단단히 쥐고, 손에서 놓거나 던지지 마세요',BL,0)],22,556); line(d,43,433,[('Wii 리모컨 재킷을 끼우는 것을 권장합니다',BL,0)],22,556)
    im.convert('RGBA').save(f'img/ko/{k}.png')
