#!/usr/bin/env python3
"""Efectos de sonido, ruido y icono hechos por código. Uso: generar_sonidos.py <raíz>"""
import sys,wave,numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=sys.argv[1];S=22050;g=np.random.default_rng(7)
def w(n,a,v=.8):
    a=a/max(1e-9,abs(a).max())*v;f=wave.open(f'{R}/sonidos/{n}.wav','wb');f.setnchannels(1);f.setsampwidth(2);f.setframerate(S);f.writeframes((a*32767).astype('<i2').tobytes())
def bp(x,lo,hi):
    F=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/S);F*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);return np.fft.irfft(F,len(x))
t=np.arange(S*2)/S;f=45.
m=sum(np.sin(2*np.pi*f*k*t+k*k)/k**.85*(1+.25*np.sin(2*np.pi*f/2*t*k)) for k in range(1,22));w('motor',m+bp(g.normal(size=len(t)),200,1800)*.9,.6)
t=np.arange(int(S*.9))/S;w('disparo',bp(g.normal(size=len(t)),60,7000)*np.exp(-t*22)+np.sin(2*np.pi*(150*np.exp(-t*30)+45)*t)*np.exp(-t*16)*2+bp(g.normal(size=len(t)),200,1500)*np.exp(-t*5)*.35,.95)
t=np.arange(int(S*.12))/S;w('paso',bp(g.normal(size=len(t)),120,1400)*np.exp(-t*55),.5)
t=np.arange(int(S*.8))/S;w('choque',bp(g.normal(size=len(t)),80,3500)*np.exp(-t*11)+sum(np.sin(2*np.pi*q*t)*np.exp(-t*(9+i*3)) for i,q in enumerate((311,523,887,1370)))*.25,.9)
t=np.arange(int(S*.25))/S;w('golpe',bp(g.normal(size=len(t)),60,900)*np.exp(-t*28)+np.sin(2*np.pi*80*t)*np.exp(-t*24),.8)
t=np.arange(S*4)/S;fr=np.where((t%1.0)<.5,650,870);ph=np.cumsum(fr)*2*np.pi/S;w('sirena',np.tanh(2.2*np.sin(ph))+.3*np.sin(2*ph),.5)
t=np.arange(int(S*.6))/S;w('claxon',(np.sign(np.sin(2*np.pi*415*t))+np.sign(np.sin(2*np.pi*523*t))+.0)*np.minimum(1,np.minimum(t*60,(.6-t)*40)),.4)
t=np.arange(S*8)/S;a=bp(g.normal(size=len(t)),40,420)*(1+.35*np.sin(2*np.pi*t/8))+bp(g.normal(size=len(t)),500,2500)*.1;w('ambiente',a,.35)
t=np.arange(S)/S;w('derrape',bp(g.normal(size=len(t)),700,2600)*.5+np.sin(2*np.pi*(930+25*np.sin(2*np.pi*31*t))*t),.4)
t=np.arange(int(S*.35))/S;w('puerta',bp(g.normal(size=len(t)),70,1100)*(np.exp(-t*40)+.7*np.exp(-((t-.16)*60)**2)),.7)
# ruido repetible de 4 canales
N=512;c=[]
for k in range(4):
    F=np.fft.fft2(g.normal(size=(N,N)));q=np.hypot(*np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N));F*=1/np.maximum(q,2.2)**(1.25+.15*k);x=np.fft.ifft2(F).real;r=x.ravel().argsort().argsort().reshape(N,N)/N/N;c.append((.5+.5*(x-x.mean())/x.std()/2.6).clip(0,1)*.5+r*.5)
Image.fromarray((np.stack(c[:3],2)*255).astype('uint8')).save(f'{R}/texturas/ruido.png')
# icono propio: bloque de ladrillo al atardecer
im=Image.new('RGB',(1024,1024));d=ImageDraw.Draw(im)
for y in range(1024):
    k=y/1023;d.line((0,y,1024,y),fill=(int(38+217*k**1.3),int(24+110*k**1.6),int(74-10*k)))
d.ellipse((560,430,860,730),fill=(255,214,140));im=im.filter(ImageFilter.GaussianBlur(3));d=ImageDraw.Draw(im)
rn=np.random.default_rng(4)
for x,wd,h,col in((60,250,520,(58,24,26)),(690,280,430,(48,20,26)),(290,410,680,(92,36,28))):
    d.rectangle((x,1024-h,x+wd,1024),fill=col);n=wd//68
    for i in range(n):
        for j in range(int(h//92)):
            X=x+18+i*(wd-20)/n;Y=1024-h+34+j*92;d.rectangle((X,Y,X+38,Y+50),fill=(255,200,110) if rn.random()<.5 else (24,14,22))
im.save(f'{R}/icono.png')
