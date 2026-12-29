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
e=lambda d:np.arange(int(S*d))/S
t=e(2.2);w('explosion',np.tanh((bp(g.normal(size=len(t)),30,900)*np.exp(-t*2.6)*3+np.sin(2*np.pi*(70*np.exp(-t*3)+26)*t)*np.exp(-t*2.2)*2.2)*1.2)+bp(g.normal(size=len(t)),400,5000)*np.exp(-t*7)*.6,.95)
t=e(.28);w('metralla',bp(g.normal(size=len(t)),120,6500)*np.exp(-t*38)+np.sin(2*np.pi*(190*np.exp(-t*50)+60)*t)*np.exp(-t*30)*1.6,.9)
t=e(1.1);w('escopetazo',bp(g.normal(size=len(t)),45,5200)*np.exp(-t*13)*1.4+np.sin(2*np.pi*(120*np.exp(-t*22)+38)*t)*np.exp(-t*10)*2.2+bp(g.normal(size=len(t)),150,1100)*np.exp(-t*4)*.4,.95)
t=e(.7);ck=lambda a,f:np.exp(-((t-a)*90).clip(0)**1.)*(t>=a)*bp(g.normal(size=len(t)),f,f*3.5);w('recarga',ck(.02,900)+ck(.30,600)*1.2+ck(.52,1400),.6)
t=e(.10);w('sinbala',bp(g.normal(size=len(t)),1500,6000)*np.exp(-t*90),.5)
t=e(.45);w('metal',sum(np.sin(2*np.pi*q*t)*np.exp(-t*(7+i*4)) for i,q in enumerate((420,910,1510,2330)))+bp(g.normal(size=len(t)),200,3000)*np.exp(-t*25)*2,.7)
t=e(.9);w('cristal',bp(g.normal(size=len(t)),2500,9000)*np.exp(-t*9)+sum(np.sin(2*np.pi*q*t)*np.exp(-t*14)*(t>i*.03) for i,q in enumerate((3100,4200,5300,3700,6100)))*.25,.6)
no=lambda f,t0,d,t,k=6:np.where(t>=t0,(np.sin(2*np.pi*f*(t-t0))+.35*np.sin(4*np.pi*f*(t-t0))+.12*np.sin(6*np.pi*f*(t-t0)))*np.exp(-np.maximum(t-t0,0)*k)*np.minimum(1,np.maximum(t-t0,0)*200),0)
t=e(.5);w('dinero',no(1318,0,.1,t,14)+no(1760,.07,.2,t,9),.5)
t=e(.35);w('punto',no(880,0,.1,t,12)+no(1174,.08,.2,t,10),.55)
t=e(2.6);w('logro',sum(no(f,a,1,t,k)*v for f,a,k,v in((523,0,5,1),(659,.14,5,1),(784,.28,5,1),(1046,.44,2.2,1.1),(784,.44,2.2,.7),(659,.44,2.2,.7),(261,.44,2,.9))),.65)
t=e(2.0);w('fallo',sum(no(f,a,1,t,k) for f,a,k in((392,0,4),(370,.28,4),(349,.56,4),(311,.84,1.8),(155,.84,1.8))),.6)
t=e(.18);w('tecla',no(1500,0,.1,t,40),.35)
# emisoras del coche: bucles compuestos aquí, sin muestras de nadie
def emisora(n,bpm,acor,mel,bom,caj,cha,baj,sw=0.,vueltas=2):
    q=60/bpm/4;N=int(len(acor)*16*q*S)*vueltas;o=np.zeros(N+S);hz=lambda m:440*2**((m-69)/12)
    def pon(x,a,v):
        i=int(a*S);x=x[:max(0,len(o)-i)];o[i:i+len(x)]+=x*v
    te=e(.32);bo=np.sin(2*np.pi*(95*np.exp(-te*34)+44)*te)*np.exp(-te*9);te=e(.2);ca=bp(g.normal(size=len(te)),900,6500)*np.exp(-te*22)+np.sin(2*np.pi*190*te)*np.exp(-te*30)*.7;te=e(.05);ch=bp(g.normal(size=len(te)),6000,10500)*np.exp(-te*85)
    for v in range(vueltas):
        for c,ac in enumerate(acor):
            t0=(v*len(acor)+c)*16*q
            for s in range(16):
                a=t0+s*q+(sw*q if s%2 else 0)
                if bom[s]=='x': pon(bo,a,1.)
                if caj[s]=='x': pon(ca,a,.62)
                if cha[s]!='.': pon(ch,a,.26 if cha[s]=='x' else .13)
                if baj[s]!='.': d=q*(3.2 if baj[s]=='l' else 1.7);tb=e(d);f=hz(ac[0]-12);pon((np.sin(2*np.pi*f*tb)+.32*np.tanh(3*np.sin(2*np.pi*f*tb)))*np.minimum(1,(d-tb)*40)*np.minimum(1,tb*300),a,.52)
                m=mel[(v*len(acor)*16+c*16+s)%len(mel)]
                if m: tm=e(q*3.2);f=hz(m);pon((np.sin(2*np.pi*f*tm+1.6*np.sin(2*np.pi*f*2*tm)*np.exp(-tm*7)))*np.exp(-tm*4.2)*np.minimum(1,tm*250),a,.20)
            d=16*q;tp=e(d)
            for m in ac[1:]: f=hz(m);pon((np.sin(2*np.pi*f*tp)+.4*np.sin(2*np.pi*f*1.004*tp)+.22*np.sin(4*np.pi*f*tp))*np.minimum(1,tp*3)*np.minimum(1,(d-tp)*5)*(1+.12*np.sin(2*np.pi*4.6*tp)),t0,.082)
    o[:S]+=o[N:N+S]*0;w(n,np.tanh(o[:N]*.9),.72)
A4=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]
emisora('radio1',88,A4,[0,0,76,0,0,74,0,72,0,0,69,0,0,0,72,0, 0,0,77,0,0,76,0,72,0,0,69,0,0,67,0,0, 0,0,76,0,79,0,0,76,0,0,72,0,0,0,74,0, 0,0,74,0,0,71,0,67,0,0,71,0,74,0,0,0],'x.....x..x......','....x.......x...','x.o.x.o.x.o.x.oo','x..l..x..x..l...',.28)
emisora('radio2',96,[(50,57,62,65),(46,58,62,65),(48,55,60,64),(45,57,61,64)],[74,0,0,77,0,0,74,0,81,0,79,0,77,0,0,0, 74,0,0,77,0,0,82,0,81,0,77,0,74,0,0,0, 72,0,0,76,0,0,79,0,76,0,74,0,72,0,0,0, 73,0,0,76,0,0,81,0,79,0,76,0,73,0,0,0],'x...x...x...x...','...x..x....x..x.','x.x.x.x.x.x.x.x.','x..x..x.x..x..x.')
emisora('radio3',122,[(40,55,59,64),(40,55,59,64),(43,55,59,62),(45,57,60,64)],[0,0,71,0,0,0,0,0,0,0,74,0,0,71,0,0, 0,0,0,0,76,0,0,0,0,0,74,0,0,0,0,0],'x...x...x...x...','....x.......x...','..x...x...x...xo','..x...x...x...x.',0.,3)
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
