#!/usr/bin/env python3
"""Baja la malla fina de una lista de zonas de 200 m, en orden, dejando una marca por zona terminada.
Uso: bajar_zonas.py <salida> <caché de índices> <zonas.json [[kx,ky],...]>"""
import sys,os,json,hashlib,shutil,numpy as np,threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
from malla import _t,_c,E0,N0
OUT,CJ,ZJ=sys.argv[1:4];ZO=[tuple(z) for z in json.load(open(ZJ))];os.makedirs(OUT,exist_ok=True);T=200;MG=60;loc=threading.local()
nec=set()
for x,y in ZO:
    for i in range(-1,2):
        for j in range(-1,2): nec.add((x+i,y+j))
B='https://tiles-eu1.arcgis.com/UrtTdLP2PYSxwtI6/arcgis/rest/services/'
def pide(u,fs,g):
    import requests
    if not hasattr(loc,'s'): loc.s=requests.Session();loc.s.headers['User-Agent']='HoodGun/0.1 (+https://github.com/iOSbalance97/HoodGun)'
    for f in fs:
        if os.path.exists(f) and os.path.getsize(f): return open(f,'rb').read() if g else True
    for i in range(5):
        try:
            r=loc.s.get(u,timeout=60)
            if r.status_code==200: open(fs[-1]+'.tmp','wb').write(r.content);os.rename(fs[-1]+'.tmp',fs[-1]);return r.content if g else True
        except Exception: pass
    print('FALLO',u,flush=True);return b''
def caja(bv,M):
    b=np.array(bv['box'],float);c=(M@np.append(b[:3],1))[:3];A=M[:3,:3]@b[3:].reshape(3,3).T;lo,la,al=_c.transform(*c);e,n=_t.transform(lo,la);lr,ar=np.radians(lo),np.radians(la)
    R=np.array([[-np.sin(lr),np.cos(lr),0],[-np.sin(ar)*np.cos(lr),-np.sin(ar)*np.sin(lr),np.cos(ar)]]);h=np.abs(R@A).sum(1)*1.01+.5;x,z=e-E0,N0-n;return x-h[0],z-h[1],x+h[0],z+h[1]
def toca(c):
    return any((i,-j-1) in nec for i in range(int(c[0]//T),int(c[2]//T)+1) for j in range(int(c[1]//T),int(c[3]//T)+1))
H=[]
def rec(t,M,base):
    if 'transform' in t: M=M@np.array(t['transform'],float).reshape(4,4).T
    if 'box' in t['boundingVolume']:
        k=caja(t['boundingVolume'],M)
        if k[2]-k[0]<20000 and not toca(k): return
    c=t.get('content') or {};u=c.get('uri') or c.get('url');ch=t.get('children',[])
    if u and u.split('?')[0].endswith('.json'):
        uu=urljoin(base,u);n='j_'+hashlib.md5(uu.encode()).hexdigest()+'.json';d=pide(uu,[f'{CJ}/{n}',f'{OUT}/{n}'],1)
        if d: rec(json.loads(d)['root'],M,uu)
        return
    if ch:
        for q in ch: rec(q,M,base)
    elif u: H.append((urljoin(base,u),M.tolist(),k))
if not os.path.exists(OUT+'/indice.json'):
    for z in('ZONA1','ZONA2','ZONA3','ZONA4','ZONA5','ZONA6','ZONA7','ZONA8_PRO35_servicio'):
        n=len(H);b=f'{B}{z}/3DTilesServer/tileset.json';r=json.loads(pide(b,[f'{OUT}/{z}.json'],1));rec(r['root'],np.eye(4),b);print(z,len(H)-n,flush=True)
    json.dump([[hashlib.md5(u.encode()).hexdigest()+'.b3dm',M,0,k,u] for u,M,k in H],open(OUT+'/indice.tmp','w'));os.rename(OUT+'/indice.tmp',OUT+'/indice.json')
J=json.load(open(OUT+'/indice.json'));C=np.array([j[3] for j in J]);print('teselas',len(J),flush=True);cas=os.path.dirname(OUT.rstrip('/'))+'/casco'
with ThreadPoolExecutor(14) as p:
    for n,(kx,ky) in enumerate(ZO):
        if os.path.exists(f'{OUT}/ok_{kx}_{ky}'): continue
        x,z=kx*T,-(ky+1)*T;I=np.where((C[:,0]<x+T+MG)&(C[:,2]>x-MG)&(C[:,1]<z+T+MG)&(C[:,3]>z-MG))[0]
        r=list(p.map(lambda i:bool(pide(J[i][4],[f'{cas}/{J[i][0]}',f'{OUT}/{J[i][0]}'],0)),I));open(f'{OUT}/ok_{kx}_{ky}','w').write(f'{sum(r)}/{len(r)}');print(n,kx,ky,len(I),r.count(False),flush=True)
print('FIN',flush=True)
