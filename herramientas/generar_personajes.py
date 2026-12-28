#!/usr/bin/env python3
"""Personajes con esqueleto a partir de la malla base de MakeHuman (CC0). Uso: generar_personajes.py <makehuman/data> <salida>"""
import sys,json,collections,numpy as np,fast_simplification
from glb import escribir,normales
D,O=sys.argv[1:3]
V=[];F=[];grp=None;G=collections.defaultdict(list)
for l in open(f'{D}/3dobjs/base.obj'):
    s=l.split()
    if not s: continue
    if s[0]=='v': V.append([float(x) for x in s[1:4]])
    elif s[0]=='g': grp=s[1]
    elif s[0]=='f':
        q=[int(x.split('/')[0])-1 for x in s[1:]]; G[grp].append(q)
V=np.array(V)
def tris(qs): return np.array([t for q in qs for t in ([q[0],q[1],q[2]],[q[0],q[2],q[3]])[:1 if len(q)==3 or q[3]==q[0] else 2]])
SK=json.load(open(f'{D}/rigs/default.mhskel'));WT=json.load(open(f'{D}/rigs/default_weights.mhw'))['weights']
KEEP=['root','spine04','spine02','neck01','head']+[f'{b}.{s}' for s in 'LR' for b in('clavicle','upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot')]
PAD={'root':None,'spine04':'root','spine02':'spine04','neck01':'spine02','head':'neck01'}
for s in 'LR': PAD.update({f'clavicle.{s}':'spine02',f'upperarm01.{s}':f'clavicle.{s}',f'lowerarm01.{s}':f'upperarm01.{s}',f'wrist.{s}':f'lowerarm01.{s}',f'upperleg01.{s}':'root',f'lowerleg01.{s}':f'upperleg01.{s}',f'foot.{s}':f'lowerleg01.{s}'})
def a_hueso(b):
    while b not in KEEP: b=SK['bones'][b]['parent'] or 'root'
    return KEEP.index(b)
W=np.zeros((len(V),len(KEEP)))
for b,l in WT.items():
    k=a_hueso(b)
    for v,w in l: W[int(v),k]+=w
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def tgt(n,w=1.):
    for l in open(f'{D}/targets/macrodetails/{n}.target'):
        s=l.split()
        if len(s)==4 and s[0]!='#': yield int(s[0]),np.array([float(x) for x in s[1:]])*w
CU=tris(G['body']);OJ=tris(G['helper-l-eye']+G['helper-r-eye']);PE=tris(G['helper-hair'])
ady=[set() for _ in V]
for t in np.concatenate([CU]):
    for i in range(3): ady[t[i]].update((t[(i+1)%3],t[(i+2)%3]))
def suaviza(p,ids,n,k=.5):
    p=p.copy();ids=[i for i in ids if ady[i]]
    N=[np.fromiter(ady[i],int) for i in ids]
    for _ in range(n):
        q=np.array([p[a].mean(0) for a in N]);p[ids]+=k*(q-p[ids])
    return p
# regiones: 0 piel 1 parte de arriba 2 pantalón 3 zapato 4 pelo 5 ojo 6 suela 7 cinturón/detalle 8 barba/cejas
def hacer(nom,ts,manga,pelo,cara,holg=(.017,.014),barba=False,falda=False,ntri=None,alto=None):
    P=V.copy()
    for n,w in ts:
        for i,d in tgt(n,w): P[i]+=d
    P*=.1; P[:,1]-=P[CU].reshape(-1,3)[:,1].min()
    if alto: P*=alto/P[CU].reshape(-1,3)[:,1].max()
    J={k:P[v].mean(0) for k,v in SK['joints'].items()}
    hue=[(b,PAD[b],J[SK['bones'][b]['head']]) for b in KEEP]; HP={h[0]:h[2] for h in hue}
    dom=W.argmax(1);name=np.array(KEEP)[dom]
    nor=normales(P,CU); y=P[:,1];alt=y[CU].max()
    cin=HP['root'][1]+.035
    base=np.array([n.split('.')[0] for n in name])
    arr=np.isin(base,['spine04','spine02','clavicle','upperarm01']) | ((base=='root')&(y>cin)) | ((base=='neck01')&(y<HP['neck01'][1]+.02))
    antebr=base=='lowerarm01'
    def t_brazo():  # fracción a lo largo del antebrazo
        t=np.zeros(len(P))
        for s in 'LR':
            a,b=HP[f'lowerarm01.{s}'],HP[f'wrist.{s}'];d=b-a;m=name==f'lowerarm01.{s}';t[m]=((P[m]-a)@d)/(d@d)
        return t
    if manga=='larga': arr|=antebr&(t_brazo()<.97)
    else:
        for s in 'LR':
            a,b=HP[f'upperarm01.{s}'],HP[f'lowerarm01.{s}'];d=b-a;m=name==f'upperarm01.{s}'
            arr[np.where(m)[0][((P[m]-a)@d)/(d@d)>.62]]=False
    pie=np.zeros(len(P),bool)
    for s in 'LR': pie|=(base=='foot')
    tob=HP['foot.L'][1]
    pie|=(base=='lowerleg01')&(y<tob+.045)
    pan=(np.isin(base,['upperleg01','lowerleg01'])&~pie)|((base=='root')&(y<=cin))
    cab=base=='head';c0=P[cab];cx=c0.mean(0);ojo=P[OJ].reshape(-1,3).mean(0);zf=c0[:,2].max()
    fr=(P[:,2]-ojo[2]);
    pel=cab&((y>ojo[1]+.062-.0*fr)|((P[:,2]<ojo[2]-.075)&(y>ojo[1]-.055))|((P[:,2]<ojo[2]-.055)&(y>ojo[1]+.0)))
    oreja=cab&(abs(P[:,0])>np.percentile(abs(c0[:,0]),97))&(y<ojo[1]+.03);pel&=~oreja
    bar=cab&(y<ojo[1]-.062)&(P[:,2]>ojo[2]-.075)&(y>c0[:,1].min()+.0);boca=(abs(P[:,0])<.024)&(abs(y-(ojo[1]-.068))<.008);bar&=~boca
    ceja=cab&(abs(y-(ojo[1]+.021))<.0045)&(P[:,2]>ojo[2]-.012)&(abs(P[:,0])>.013)&(abs(P[:,0])<.048)
    out=[]
    def capa(sel,p,reg,oculta=None,f=CU):
        m=sel[f].all(1) if oculta is None else (sel[f].any(1))
        out.append((p,f[m],reg))
    # piel: todo lo que no tapa la ropa + un margen por debajo del borde
    ropa=arr|pan|pie;tap=ropa.copy()
    for _ in range(3):
        bd=[i for i in np.where(tap)[0] if any(not tap[j] for j in ady[i])];tap[bd]=False
    piel=~tap[CU].all(1); r=np.zeros(len(CU),int); 
    m=ceja[CU].any(1);r[m]=8
    if barba: r[(bar[CU]).all(1)]=8
    for q in(0,8): out.append((P,CU[piel&(r==q)],q))
    def prenda(sel,h,n,reg):
        ids=np.where(sel)[0];p=suaviza(P,ids,n);nn=normales(p,CU);p[ids]+=nn[ids]*h
        out.append((p,CU[sel[CU].any(1)] if reg!=4 else CU[sel[CU].all(1)],reg))
    def dil(s): 
        s=s.copy();s[[j for i in np.where(s)[0] for j in ady[i]]]=True;return s
    prenda(dil(arr)&(arr|(base=='root')|(base=='neck01')),holg[0],5,1)
    prenda(pan|((base=='root')&(y<cin+.03)),holg[1],7,2)
    ids=np.where(pie)[0];p=suaviza(P,ids,28);nn=normales(p,CU);p[ids]+=nn[ids]*.017;p[ids,1]=np.maximum(p[ids,1],.0)
    f=CU[pie[CU].all(1)];sue=p[f][:,:,1].mean(1)<.028;out.append((p,f[~sue],3));out.append((p,f[sue],6))
    if pelo=='corto': prenda(pel,.013,3,4)
    if pelo=='largo':
        prenda(pel,.02,4,4)
        q=P.copy();hv=np.unique(PE);m=(y[PE].max(1)<cx[1]+.06)&(y[PE].min(1)>HP['neck01'][1]-.12);out.append((q,PE[m],4))
    if pelo=='gorra': prenda(pel|(cab&(y>ojo[1]+.05)),.016,5,7)
    out.append((P,OJ,5))
    pos=[];idx=[];reg=[];nr=[];ww=[];n=0
    for p,f,rg in out:
        if len(f)==0: continue
        u,iv=np.unique(f,return_inverse=True);iv=iv.reshape(-1,3);q=p[u];w=W[u];src=q
        if rg==5: w=np.zeros((len(u),len(KEEP)));w[:,KEEP.index('head')]=1
        if rg==4 and w.sum()<len(u)*.5: w=np.zeros((len(u),len(KEEP)));w[:,KEEP.index('head')]=1
        if ntri:
            k=ntri/ (sum(len(o[1]) for o in out));k=k*(1.6 if rg in(0,8,5) else .8)
            if k<1 and len(iv)>60:
                q2,f2=fast_simplification.simplify(q.astype('f'),iv.astype('i'),target_reduction=max(0,1-k),agg=3)
                d=((q2[:,None]-src[None])**2).sum(2).argmin(1);w=w[d];q,iv=q2,f2
        N=normales(q,iv); c=np.zeros((len(q),4));c[:,0]=(rg+.5)/10;c[:,3]=1
        if rg==5: c[:,1]=np.clip((q[:,2]-q[:,2].max()+.004)/.004,0,1)
        if rg==0: # labios
            c[:,1]=((abs(q[:,0])<.026)&(abs(q[:,1]-(ojo[1]-.069))<.0085)&(q[:,2]>ojo[2]+.0))*1.
        pos.append(q);nr.append(N);ww.append(w);reg.append(c);idx.append(iv+n);n+=len(q)
    pos,nr,ww,reg,idx=[np.concatenate(a) for a in(pos,nr,ww,reg,idx)]
    o=np.argsort(-ww,axis=1)[:,:4];wv=np.take_along_axis(ww,o,1);wv/=np.maximum(wv.sum(1,keepdims=True),1e-9)
    # Godot mira a -Z: giro de 180º
    R=np.array([-1,1,-1]);pos=pos*R;nr=nr*R;hue=[(a.replace('.','_'),b.replace('.','_') if b else None,c*R) for a,b,c in hue]
    uv=np.stack([pos[:,0]*4+pos[:,2]*2,pos[:,1]*4],1)
    escribir(f'{O}/{nom}.glb',[('Cuerpo',dict(pos=pos,nor=nr,uv=uv,col=reg,j=o,w=wv,idx=idx))],hue);print(nom,len(pos),len(idx),'alto',round(pos[:,1].max(),2))
M='universal-male-young-averagemuscle-averageweight';Fm='universal-female-young-averagemuscle-averageweight'
hacer('jugador',[('caucasian-male-young',1),(M,1)],'larga','corto',0,(.024,.017),barba=True,alto=1.8)
hacer('hombre',[('caucasian-male-young',1),(M,1)],'larga','corto',0,(.02,.016),ntri=5200,alto=1.77)
hacer('hombre_verano',[('caucasian-male-young',1),('universal-male-young-averagemuscle-maxweight',.6),(M,.4)],'corta','corto',0,ntri=5200,alto=1.73)
hacer('mujer',[('caucasian-female-young',1),(Fm,1)],'larga','largo',0,(.014,.011),ntri=5200,alto=1.65)
hacer('mujer_verano',[('caucasian-female-young',1),('universal-female-young-averagemuscle-maxweight',.4),(Fm,.6)],'corta','largo',0,(.012,.01),ntri=5200,alto=1.62)
hacer('mayor',[('caucasian-male-old',1),('universal-male-old-averagemuscle-maxweight',.5),('universal-male-old-averagemuscle-averageweight',.5)],'larga','corto',0,(.02,.018),ntri=5200,alto=1.68)
hacer('policia',[('caucasian-male-young',1),(M,1)],'larga','gorra',0,(.024,.018),ntri=6000,alto=1.8)
