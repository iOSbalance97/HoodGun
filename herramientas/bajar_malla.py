#!/usr/bin/env python3
"""Baja la malla fotorrealista 2024 del Ayuntamiento alrededor de un punto del juego.
Uso: bajar_malla.py <salida> <x> <z> <radio_m> [error_geometrico_maximo]"""
import sys,os,json,hashlib,numpy as np,subprocess,threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
from pyproj import Transformer
OUT,X,Z,R=sys.argv[1],*map(float,sys.argv[2:5]);GE=float(sys.argv[5]) if len(sys.argv)>5 else 0
B='https://tiles-eu1.arcgis.com/UrtTdLP2PYSxwtI6/arcgis/rest/services/'
T=Transformer.from_crs(4326,25830,always_xy=True);E0,N0=T.transform(-3.6213251,40.3794304)
I=Transformer.from_crs(25830,4326,always_xy=True);lo,la=I.transform(E0+X,N0-Z)
C=Transformer.from_crs(4979,4978,always_xy=True);P=np.array(C.transform(lo,la,700.))
lr,ar=np.radians(lo),np.radians(la)
ENU=np.array([[-np.sin(lr),np.cos(lr),0],[-np.sin(ar)*np.cos(lr),-np.sin(ar)*np.sin(lr),np.cos(ar)],[np.cos(ar)*np.cos(lr),np.cos(ar)*np.sin(lr),np.sin(ar)]])
os.makedirs(OUT,exist_ok=True);loc=threading.local()
def baja(u,f=None):
    import requests
    if not hasattr(loc,'s'): loc.s=requests.Session();loc.s.headers['User-Agent']='HoodGun/0.1 (+https://github.com/iOSbalance97/HoodGun)'
    if f and os.path.exists(f): return open(f,'rb').read()
    for i in range(4):
        try:
            r=loc.s.get(u,timeout=90)
            if r.status_code==200:
                if f: open(f,'wb').write(r.content)
                return r.content
        except Exception as e: pass
    print('FALLO',u);return b''
def toca(bv,M):
    if 'box' not in bv: return True
    b=np.array(bv['box'],float);c=(M@np.append(b[:3],1))[:3];A=M[:3,:3]@b[3:].reshape(3,3).T
    d=ENU@(c-P);h=np.abs(ENU@A).sum(1);return abs(d[0])<=h[0]+R and abs(d[1])<=h[1]+R
hojas=[];js=0
def rec(t,M,base):
    global js
    if 'transform' in t: M=M@np.array(t['transform'],float).reshape(4,4).T
    if not toca(t['boundingVolume'],M): return
    c=t.get('content') or {};u=c.get('uri') or c.get('url');ch=t.get('children',[]);g=t.get('geometricError',0)
    if u and u.split('?')[0].endswith('.json'):
        uu=urljoin(base,u);js+=1;f=f'{OUT}/j_{hashlib.md5(uu.encode()).hexdigest()}.json';d=baja(uu,f)
        if d: rec(json.loads(d)['root'],M,uu)
        return
    if ch and g>GE:
        for q in ch: rec(q,M,base)
    elif u: hojas.append((urljoin(base,u),M,g))
    elif ch:
        for q in ch: rec(q,M,base)
for z in('ZONA1','ZONA2','ZONA3','ZONA4','ZONA5','ZONA6','ZONA7','ZONA8_PRO35_servicio'):
    n=len(hojas);b=f'{B}{z}/3DTilesServer/tileset.json';r=json.loads(baja(b));rec(r['root'],np.eye(4),b)
    if len(hojas)>n: print(z,len(hojas)-n,'teselas; error',sorted({round(h[2],3) for h in hojas[n:]})[:6])
print('índices',js,'teselas',len(hojas))
idx=[]
def una(h):
    f=hashlib.md5(h[0].encode()).hexdigest()+'.b3dm';d=baja(h[0],f'{OUT}/{f}');return [f,h[1].tolist(),len(d)]
with ThreadPoolExecutor(8) as p: idx=list(p.map(una,hojas))
json.dump(idx,open(f'{OUT}/indice.json','w'));print('MB',sum(i[2] for i in idx)/1e6)
