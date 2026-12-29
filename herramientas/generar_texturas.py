#!/usr/bin/env python3
"""Monta las rejillas de texturas PBR (Poly Haven, CC0). Uso: generar_texturas.py <jpgs> <salida>"""
import sys
from PIL import Image,ImageEnhance,ImageDraw,ImageFilter,ImageFont
import random,math
D,O=sys.argv[1:3];S=1024
def hoja(nom,lst,cols):
    rows=(len(lst)+cols-1)//cols
    for m,suf in(('diff','color'),('nor_gl','normal'),('arm','arm')):
        im=Image.new('RGB',(cols*S,rows*S),(128,128,255) if m=='nor_gl' else (128,128,128))
        for i,(n,sat,br) in enumerate(lst):
            t=Image.open(f'{D}/{n}_{m}.jpg').convert('RGB').resize((S,S))
            if m=='diff': t=ImageEnhance.Brightness(ImageEnhance.Color(t).enhance(sat)).enhance(br)
            im.paste(t,(i%cols*S,i//cols*S))
        im.save(f'{O}/{nom}_{suf}.jpg',quality=88)
hoja('suelo',[('asphalt_04',.3,.8),('square_tiles_03',.35,1.02),('concrete_pavement_02',.6,.98),('leafy_grass',1.1,.95),('coast_sand_01',.9,1.1),('gravel_floor',.8,1.0),('concrete_floor_02',.4,1.15),('gravel_ground_01',.4,.95),('clay_roof_tiles_02',.72,.8),('asphalt_01',0,1.9)],4)
hoja('muro',[('large_red_bricks',.85,.85),('yellow_brick',.8,1.05),('plastered_wall',.8,1.15),('concrete_wall_008',.5,1.2),('corrugated_iron',.6,1.),('red_brick_03',.9,1.),('painted_plaster_wall',.35,1.2),('brick_wall_12',.7,1.05),('marble_01',.75,1.1),('grey_plaster_02',.45,1.35),('stone_tile_wall',.9,.95),('brick_wall_006',.85,.95)],4)
for m,s in(('diff','color'),('nor_gl','normal')): Image.open(f'{D}/bark_brown_02_{m}.jpg').resize((512,512)).save(f'{O}/corteza_{s}.jpg',quality=88)
# ramas con hojas (dibujo propio)
random.seed(3);im=Image.new('RGBA',(1024,1024),(62,84,34,0));d=ImageDraw.Draw(im)
def rama(x,y,a,l,g):
    for k in range(int(l/9)):
        x2=x+math.cos(a)*9;y2=y+math.sin(a)*9;d.line((x,y,x2,y2),fill=(70,54,38,255),width=max(1,int(g)));x,y=x2,y2;a+=random.uniform(-.13,.13);g*=.97
        if g>3 and random.random()<.34: rama(x,y,a+random.choice((-1,1))*random.uniform(.5,1.1),l*(1-k*9/l)*.75,g*.6)
        for _ in range(4):
            b=a+random.choice((-1,1))*random.uniform(.4,1.5);L=random.uniform(15,30);w=L*.3;cx,cy=x+math.cos(b)*L*.7,y+math.sin(b)*L*.7
            v=random.uniform(.65,1.3);c=(int(88*v),int(112*v),int(46*v),255)
            q=[(cx+math.cos(b)*L*.6*math.cos(t)-math.sin(b)*w*math.sin(t),cy+math.sin(b)*L*.6*math.cos(t)+math.cos(b)*w*math.sin(t)) for t in [i*math.pi/5 for i in range(10)]];d.polygon(q,fill=c)
for a in(-1.57,-2.15,-1.0,-2.75,-.4): rama(512,1000 if abs(a+1.57)<.1 else 880,a,820 if abs(a+1.57)<.1 else 560,11)
im.resize((512,512),Image.LANCZOS).save(f'{O}/hojas.png')
