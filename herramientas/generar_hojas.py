"""Tarjeta de rama con hojas fotografiadas (ambientCG LeafSet009, CC0). Uso: generar_hojas.py <carpeta LeafSet009> <salida.png>"""
import sys,glob,math,random,numpy as np
from PIL import Image,ImageDraw
D,O=sys.argv[1:3];random.seed(7);S=1024;H=[]
c=Image.open(glob.glob(D+'/*_Color.jpg')[0]).convert('RGB');c.putalpha(Image.open(glob.glob(D+'/*_Opacity.jpg')[0]).convert('L').resize(c.size));w,h=c.size[0]//3,c.size[1]//2
for a in range(3):
    for b in range(2): q=c.crop((a*w,b*h,a*w+w,b*h+h));H.append(q.crop(q.getchannel('A').point(lambda v:255*(v>60)).getbbox()))
im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im);P=[]
def rama(x,y,a,l,g):
    n=int(l/12)
    for k in range(n):
        x2=x+math.cos(a)*12;y2=y+math.sin(a)*12;d.line((x,y,x2,y2),fill=(74,60,44,255),width=max(2,int(g)));x,y=x2,y2;a+=random.uniform(-.09,.09);g*=.965
        if g>2.6 and k%3==1: rama(x,y,a+(1 if k%2 else -1)*random.uniform(.55,.95),(l-k*12)*random.uniform(.45,.62),g*.6)
        if 30<x<S-30 and 30<y<S-30: P.append((x,y,a+random.choice((-1,1))*random.uniform(.3,1.3)))
rama(512,1015,-1.57,930,14);rama(512,960,-2.35,640,9);rama(512,960,-.8,640,9);rama(512,800,-2.75,480,8);rama(512,800,-.4,480,8)
cel={}
for p in P: cel.setdefault((int(p[0]/56),int(p[1]/56)),[]).append(p)
Q=[q for l in cel.values() for q in random.sample(l,min(3,len(l)))];random.shuffle(Q);print(len(Q))
for i,(x,y,b) in enumerate(Q):
    L=random.uniform(54,84);h=random.choice(H);h=h.resize((max(4,int(L*h.size[0]/h.size[1]*random.uniform(.55,.95))),int(L)),Image.LANCZOS).rotate(-math.degrees(b)-90,expand=True,resample=Image.BICUBIC);pr=.40+.75*i/len(Q);r,g,bb,al=h.split();f=lambda c,k:c.point(lambda v:int(min(255,v*k*pr)))
    h=Image.merge('RGBA',(f(r,.62),f(g,.72),f(bb,.7),al));cx,cy=x+math.cos(b)*L*.45,y+math.sin(b)*L*.45;im.alpha_composite(h,(int(np.clip(cx-h.size[0]/2,0,S-h.size[0])),int(np.clip(cy-h.size[1]/2,0,S-h.size[1]))))
a=np.asarray(im).copy();v=a[...,3]>30;a[~v,:3]=a[v][:,:3].mean(0);Image.fromarray(a).save(O);print('cubre',v.mean())
