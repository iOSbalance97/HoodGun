#!/usr/bin/env python3
"""Coches, árboles y mobiliario urbano, modelados por código. Uso: generar_objetos.py <salida>"""
import sys,math,random,numpy as np
from glb import escribir,normales
O=sys.argv[1]
# ================= COCHES =================  regiones/12: 0 pintura 1 cristal 2 negro 3 cromo 4 faro 5 piloto 6 goma 7 llanta 8 matrícula 9 interior
def coche(nom,L,W,H,cap,mal,suelo=.2,cint=.95,cap_h=.93,mal_h=.98,parab=.75,luneta=.55,rr=.33,eje_d=.86,eje_t=.8,furgo=False,verja=.0,bajo=False):
    """cap: x final del capó desde el morro; mal: x inicio del maletero desde la cola"""
    pos=[];tri=[];reg=[]
    def add(p,r):   # malla (n,m,3)
        n,m=p.shape[:2];o=sum(len(q) for q in pos);pos.append(p.reshape(-1,3))
        for i in range(n-1):
            for j in range(m-1):
                a,b,c,d=o+i*m+j,o+(i+1)*m+j,o+(i+1)*m+j+1,o+i*m+j+1
                q=r(i,j) if callable(r) else r
                if q is None: continue
                tri.extend([(a,b,c),(a,c,d)]);reg.extend([q,q])
    xd=eje_d;xt=L-eje_t;R=rr+.055
    xs=set(np.round(np.concatenate([[0,.03,.09,.2,.32],xd+R*np.cos(np.linspace(0,math.pi,11)),xt+R*np.cos(np.linspace(0,math.pi,11)),[cap,cap+parab*.5,cap+parab,L-mal-luneta,L-mal-luneta*.5,L-mal,L-.3,L-.18,L-.08,L-.03,L],np.linspace(cap+parab,L-mal-luneta,7)]),3));xs=np.array(sorted(xs));xs=xs[(xs>=0)&(xs<=L)]
    def techo(x):
        pts=[(0,cint-.16),(.12,cint-.07),(cap*.5,cap_h),(cap,cap_h+.05),(cap+parab,H-.05),(cap+parab+.35,H),(L-mal-luneta-.3,H-.01),(L-mal-luneta,H-.05),(L-mal,mal_h+.04),(L-.08,mal_h),(L,mal_h-.09)]
        return np.interp(x,[p[0] for p in pts],[p[1] for p in pts])
    def cin(x): return min(np.interp(x,[0,.25,cap,L*.5,L-mal,L],[cint-.2,cint-.1,cint,cint+.02,cint+.05,cint-.02]),techo(x)-.02)
    def sem(x):
        e=min(x,L-x);k=.28;return W/2*(1-.17*(1-min(1,e/k))**2.2)
    def baj(x):
        y=suelo+.05*(1-min(1,min(x,L-x)/.4))
        for c in(xd,xt):
            if abs(x-c)<R-1e-6: y=max(y,rr+math.sqrt(R*R-(x-c)**2))
        return y
    lado=[]
    for x in xs:
        s=sem(x);b=baj(x);c=cin(x);t=techo(x);f=[]
        for k,a in((0,.965),(.12,.985),(.4,1.),(.62,1.),(.66,.985),(.9,.985),(1,.955)): f.append((x,b+(c-b)*k,s*a))
        g=max(0,t-c); ti=.955-.0*g
        for k in(.12,.5,.88): f.append((x,c+g*k*.93,s*(ti-.32*g*k*(.55 if furgo else 1))))
        e=s*(ti-.32*g*(.55 if furgo else 1)); 
        f+= [(x,c+g*.97,e*.93),(x,t,e*.72),(x,t+.012,e*.36),(x,t+.015,0)]
        lado.append(f)
    lado=np.array(lado);nj=lado.shape[1]
    vi0,vi1=cap+parab*.62,L-mal-luneta*.55; pil=(vi0+vi1)/2
    def r(i,j):
        x=(xs[i]+xs[i+1])/2;t=techo(x);y=(lado[i,j,1]+lado[i+1,j,1])/2
        if j<6:
            if j<1: return 2
            if x<.32 and 3<=j<=5: return 4
            if x>L-.2 and (2<=j<=5): return 5
            return 0
        if 6<=j<=9 and vi0-.35<x<(cap+parab+1.15 if furgo else vi1+.2):
            g=t-cin(x)
            if g<.12: return 0
            if j in(6,9): return 2
            if abs(x-pil)<.07: return 2
            return 1
        if j>=10 and cap+.03<x<cap+parab-.02: return 1
        if j>=10 and L-mal-luneta+.03<x<L-mal-.02: return None if False else (0 if furgo else 1)
        return 0
    for s in(1,-1):
        p=lado.copy();p[:,:,2]*=s; add(p if s>0 else p[::-1],(r if s>0 else (lambda i,j:r(len(xs)-2-i,j))))
    # morro y cola
    for x,ii,sg in((0,0,1),(L,-1,-1)):
        f=lado[ii][:,1:3];zz=np.linspace(-1,1,13);g=np.array([[(x,y,w*q) for q in zz] for y,w in f[:11]])
        t0=f[0][0];t1=f[10][0]
        def rf(i,j,ii=ii,f=f):
            y=(f[i][0]+f[i+1][0])/2;k=(y-f[0][0])/(f[6][0]-f[0][0]);z=abs(j-5.5)
            if ii==0:
                if k<.12: return 2
                if .12<=k<.4 and z<4.4: return 2
                if .4<=k<.62 and z<1.6: return 8
                if .62<=k<=1 and z>3.4: return 4
                if .62<=k<.98 and z<3: return 2
            else:
                if k<.12: return 2
                if .62<=k<=1 and z>3.6: return 5
                if .4<=k<.62 and z<1.6: return 8
            return 0
        add(g if sg<0 else g[::-1],(rf if sg<0 else (lambda i,j,rf=rf,n=len(g):rf(n-2-i,j))))
    # bajos y pasos de rueda
    q=np.array([[(x,suelo+.03,z) for z in(-W/2*.93,W/2*.93)] for x in(.1,L-.1)]);add(q[::-1],2)
    for c in(xd,xt):
        for s in(1,-1):
            a=np.linspace(-.35,math.pi+.35,12);m=np.array([[(c+R*math.cos(k),rr+R*math.sin(k),s*z) for z in(W/2*.97,W/2-.3)] for k in a]);add(m,2);add(m[::-1],2)
            m=np.array([[(c+R*u*math.cos(k),rr+R*u*math.sin(k),s*(W/2-.3)) for u in(0,1)] for k in a]);add(m,2);add(m[::-1],2)
    # retrovisores y manillas
    def bl(cx,cy,cz,dx,dy,dz,rg):
        for a in range(3):
            for sg in(1,-1):
                b_,c_=[(1,2),(2,0),(0,1)][a];h=[dx/2,dy/2,dz/2];g=np.zeros((2,2,3))
                for i in(0,1):
                    for j in(0,1):
                        v=[0,0,0];v[a]=sg*h[a];v[b_]=(2*i-1)*h[b_];v[c_]=(2*j-1)*h[c_];g[i,j]=(cx+v[0],cy+v[1],cz+v[2])
                add(g if sg>0 else g[::-1],rg)
    for s in(1,-1):
        bl(vi0-.12,cint+.1,s*(W/2+.07),.12,.14,.2,0);bl(pil+.12,cint-.08,s*(W/2+.0),.16,.025,.03,3);
        if not furgo: bl(vi1-.35,cint-.08,s*W/2,.16,.025,.03,3)
    P=np.concatenate(pos);T=np.array(tri);Rg=np.array(reg)
    def fin(P,T,Rg,nomb,ruta):
        # vértices compartidos solo dentro de cada región
        v=np.round(P[T].reshape(-1,3),4);k=np.concatenate([v,np.repeat(Rg,3)[:,None]],1);u,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.reshape(-1,3)
        n=normales(u[:,:3],iv);p=u[:,:3]; pp=p-np.array([L/2,0,0]) if nomb!='Rueda' else p
        q=np.stack([-pp[:,2]*-1,pp[:,1],pp[:,0]],1)*np.array([1,1,1]);nn=np.stack([n[:,2],n[:,1],n[:,0]],1)   # morro hacia -Z
        c=np.zeros((len(p),4));c[:,0]=(u[:,3]+.5)/12;c[:,3]=1
        # el cambio de ejes invierte el giro de los triángulos
        g=iv[:,[0,2,1]];fn=np.cross(q[g[:,1]]-q[g[:,0]],q[g[:,2]]-q[g[:,0]]);
        if (fn*nn[g].sum(1)).sum()<0: g=iv
        return (nomb,dict(pos=q,nor=nn,uv=np.stack([pp[:,0],pp[:,1]],1),col=c,idx=g))
    car=fin(P,T,Rg,'Carroceria',0)
    # rueda
    pos.clear();tri.clear();reg.clear();a=np.linspace(0,2*math.pi,21);an=.11
    pf=[(rr*.60,an*.62,7),(rr*.66,an*.95,6),(rr*.93,an,6),(rr,an*.7,6),(rr,-an*.7,6),(rr*.93,-an,6),(rr*.3,-an,2)]
    for (r1,z1,g1),(r2,z2,g2) in zip(pf[:-1],pf[1:]): add(np.array([[(r_*math.cos(k),r_*math.sin(k),z_) for r_,z_ in((r1,z1),(r2,z2))] for k in a]),g2)
    for i in range(5):
        k=i*2*math.pi/5;m=np.array([[(u*math.cos(k+d),u*math.sin(k+d),z) for d in(-.2/max(.35,u/rr),.2/max(.35,u/rr))] for u,z in((.02,an*.8),(rr*.3,an*.82),(rr*.62,an*.62))]);add(m[::-1],7)
    add(np.array([[(u*math.cos(k),u*math.sin(k),an*.35) for u in(0,rr*.62)] for k in a]),2)
    add(np.array([[(u*math.cos(k),u*math.sin(k),an*.84) for u in(0,rr*.17)] for k in a]),7)
    rue=fin(np.concatenate(pos),np.array(tri),np.array(reg),'Rueda',0)
    # versión con ruedas para aparcados
    vp=[car[1]];
    for x in(xd-L/2,xt-L/2):
        for s in(1,-1):
            m={k:v.copy() for k,v in rue[1].items()};p=m['pos'];nn=m['nor']
            if s<0: p[:,0]*=-1;p[:,2]*=-1;nn[:,0]*=-1;nn[:,2]*=-1
            m['pos']=p+np.array([s*(W/2-.13),rr,x]);vp.append(m)
    o=0;al={k:[] for k in('pos','nor','uv','col','idx')}
    for m in vp:
        for k in('pos','nor','uv','col'): al[k].append(m[k])
        al['idx'].append(m['idx']+o);o+=len(m['pos'])
    al={k:np.concatenate(v) for k,v in al.items()}
    escribir(f'{O}/{nom}.glb',[car,rue,('Completo',al)]);print(nom,len(car[1]['idx']),'completo',len(al['idx']))
coche('compacto',4.05,1.76,1.47,.98,.12,parab=.78,luneta=.42,mal_h=1.02)
coche('berlina',4.65,1.82,1.45,1.18,.72,parab=.85,luneta=.68)
coche('todocamino',4.45,1.86,1.66,1.05,.12,parab=.72,luneta=.42,suelo=.26,cint=1.05,cap_h=1.06,mal_h=1.15,rr=.36,eje_d=.88)
coche('furgoneta',4.95,1.92,1.93,.78,.05,parab=.8,luneta=.1,suelo=.24,cint=1.1,cap_h=1.08,mal_h=1.2,rr=.34,furgo=True)
coche('familiar',4.62,1.81,1.49,1.12,.1,parab=.82,luneta=.5,mal_h=1.0)
# ================= OBJETOS ================= color de vértice; uv=(rugosidad,metal); alfa .5 = luz nocturna
class M:
    def __init__(s): s.p=[];s.f=[];s.c=[];s.u=[]
    def tri(s,v,f,c,r=.7,m=0.,luz=False):
        o=len(s.p);s.p+=[tuple(x) for x in v];s.f+=[tuple(o+i for i in t) for t in f];s.c+=[(*c,.5 if luz else 1)]*len(v);s.u+=[(r,m)]*len(v)
    def caja(s,x,y,z,a,b,c_,col,**k):
        for ax in range(3):
            for sg in(1,-1):
                b1,c1=[(1,2),(2,0),(0,1)][ax];h=[a/2,b/2,c_/2];q=[]
                for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):
                    v=[0,0,0];v[ax]=sg*h[ax];v[b1]=i*h[b1];v[c1]=j*h[c1];q.append((x+v[0],y+v[1],z+v[2]))
                s.tri(q,[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],col,**k)
    def tubo(s,pts,rs,col,n=8,**k):
        P=np.array(pts,float);v=[];f=[]
        for i,p in enumerate(P):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);a=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(d,a)
            for j in range(n): t=j*2*math.pi/n;v.append(p+rs[i]*(a*math.cos(t)+b*math.sin(t)))
        for i in range(len(P)-1):
            for j in range(n): q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];f+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
        c0=len(v);v.append(P[-1]);f+=[(c0-n+j,c0-n+(j+1)%n,c0) for j in range(n)]
        s.tri(v,f,col,**k)
    def dic(s):
        p=np.array(s.p,float);f=np.array(s.f);k=np.round(np.concatenate([p,np.array(s.c)],1),4)
        n=normales(p,f); return dict(pos=p,nor=n,uv=np.array(s.u,float),col=np.array(s.c,float),idx=f)
def sal(n,*ms): escribir(f'{O}/{n}.glb',[(a,m.dic()) for a,m in ms])
GR=(.33,.35,.36);VM=(.10,.22,.17);NE=(.05,.05,.055)
# el frente de cada objeto (hacia la calzada) es +Z
m=M();m.tubo([(0,0,0),(0,.9,0),(0,.95,0),(0,8.2,0),(0,8.7,.35),(0,8.85,1.1)],[.11,.11,.075,.055,.045,.04],GR,r=.45,m=.8);m.caja(0,8.85,1.45,.26,.09,.75,GR,r=.4,m=.7);m.caja(0,8.795,1.5,.2,.03,.55,(1,.86,.62),luz=True);sal('farola',('Farola',m))
m=M();m.tubo([(0,0,0),(0,3.1,0)],[.065,.055],GR,r=.5,m=.7)
m.caja(0,2.75,.1,.3,.86,.2,NE,r=.4);m.caja(0,2.75,.0,.46,1.02,.02,NE,r=.5)
for i in range(3): m.caja(0,3.03-i*.28,.27,.24,.02,.16,NE,r=.5)
sal('semaforo',('Semaforo',m))
m=M()
for i in range(4): m.caja(0,.44,-.18+i*.12,1.8,.035,.1,(.36,.22,.12),r=.6)
for i in range(3): m.caja(0,.58+i*.13,-.27-i*.03,1.8,.1,.03,(.36,.22,.12),r=.6)
for x in(-.75,.75): m.caja(x,.21,0,.06,.42,.42,NE,r=.5,m=.6);m.caja(x,.65,-.3,.06,.5,.04,NE,r=.5,m=.6)
sal('banco',('Banco',m))
m=M();m.tubo([(0,0,0),(0,.85,0),(0,.86,0)],[.2,.23,.24],VM,n=12,r=.5);m.tubo([(0,.86,0),(0,.95,0)],[.24,.2],NE,n=12,r=.5);sal('papelera',('Papelera',m))
m=M();m.caja(0,.75,0,1.7,1.25,1.05,(1,1,1),r=.6);m.caja(0,1.42,0,1.76,.12,1.12,(.6,.6,.6),r=.6);m.caja(0,.07,0,1.5,.14,.9,NE)
m.caja(0,1.2,.535,.9,.14,.02,NE);sal('contenedor',('Contenedor',m))
m=M();m.caja(0,.5,0,.28,1.0,.28,VM,r=.5,m=.5);m.caja(0,.95,.2,.06,.05,.2,GR,r=.3,m=1);m.caja(0,.05,.3,.5,.06,.4,GR);sal('fuente',('Fuente',m))
m=M()
for i in range(4): m.tubo([(-.9+i*.6,0,-.3),(-.9+i*.6,.75,-.3),(-.9+i*.6,.8,0),(-.9+i*.6,.75,.3),(-.9+i*.6,0,.3)],[.025]*5,GR,n=6,r=.3,m=1)
sal('aparcabicis',('Aparcabicis',m))
m=M()
for x in(-1.9,1.9): m.caja(x,1.2,-.6,.08,2.4,.08,GR,r=.4,m=.8)
m.caja(0,2.45,-.05,4.1,.1,1.5,GR,r=.4,m=.5);m.caja(0,2.38,-.05,3.6,.02,.3,(1,.95,.85),luz=True);m.caja(0,.45,-.4,2.6,.05,.35,(.36,.22,.12));m.caja(-1.9,1.3,.1,.1,1.9,1.1,(.7,.8,.95),luz=True)
m.caja(0,1.3,-.63,3.7,1.8,.015,(.16,.2,.22),r=.08,m=.4);sal('parada',('Parada',m))
m=M()
for x in(-1.7,1.7): m.caja(x,.55,-1.5,.1,1.1,4.2,GR,r=.35,m=.8)
m.caja(0,.55,-3.6,3.5,1.1,.1,GR,r=.35,m=.8);m.caja(0,.02,-1.5,3.2,.04,4.1,NE);m.tubo([(-1.7,0,.7),(-1.7,3.4,.7)],[.06,.06],GR,r=.4,m=.8);m.caja(-1.7,3.35,.7,1.5,.5,.12,(.05,.16,.5),luz=True)
for i in range(8): m.caja(0,.05-.0*i,.45-i*.4,3.2,.02,.05,(.5,.45,.1))
sal('metro',('Metro',m))
m=M();a=.95;m.tri([(-1.25,0,0),(1.25,0,0),(1.25,-.75,a),(-1.25,-.75,a),(1.25,-.95,a),(-1.25,-.95,a)],[(0,2,1),(0,3,2),(3,4,2),(3,5,4),(0,1,2),(0,2,3),(3,2,4),(3,4,5)],(1,1,1),r=.9);sal('toldo',('Toldo',m))
m=M();m.caja(0,.3,.2,.8,.58,.32,(.8,.8,.77),r=.6);m.tubo([(.12,.3,.36),(.12,.3,.368)],[.22,.22],NE,n=14);sal('aire',('Aire',m))
# árboles: tronco + tarjetas de hojas (malla aparte)
def arbol(nom,alt,rc,tr,seed,conf='redondo'):
    random.seed(seed);t=M();h=M();hc=alt-rc*(1 if conf=='redondo' else .4)
    t.tubo([(0,-.05,0),(.03,tr*.5,.02),(0,tr,0),(.05,hc,0)],[.19,.14,.12,.05],(1,1,1),n=8,r=.95)
    for i in range(6):
        a=i*1.05+random.random();r_=rc*.6;t.tubo([(0,tr+i*.12,0),(math.cos(a)*r_*.5,tr+.8+i*.15,math.sin(a)*r_*.5),(math.cos(a)*r_,tr+1.5+i*.2,math.sin(a)*r_)],[.065,.045,.02],(1,1,1),n=5,r=.95)
    n=dict(redondo=78,cipres=34,pino=46)[conf]
    for i in range(n):
        u=random.random()*2-1;a=i*2.39996;s=math.sqrt(1-u*u);k=random.uniform(.55,1)
        if conf=='redondo': c=np.array([s*math.cos(a)*rc*k,hc+u*rc*.86*k,s*math.sin(a)*rc*k]);w=rc*.82
        elif conf=='cipres': y=(i+.5)/n;q=rc*math.sin(math.pi*min(1,y*.82+.16))**.7*.7;c=np.array([math.cos(a)*q,.5+y*(alt-1),math.sin(a)*q]);w=1.25
        else: c=np.array([s*math.cos(a)*rc*k,hc+u*rc*.42*k,s*math.sin(a)*rc*k]);w=rc*.75
        d=c-np.array([0,hc if conf!='cipres' else c[1],0]);d/=np.linalg.norm(d)+1e-6
        d2=d+np.random.default_rng(i).normal(0,.45,3);d2/=np.linalg.norm(d2);x=np.cross(d2,(0,1,0));x/=np.linalg.norm(x)+1e-6;y=np.cross(x,d2);b=random.random()*6.28;x,y=x*math.cos(b)+y*math.sin(b),y*math.cos(b)-x*math.sin(b)
        o=len(h.p);q=[c-x*w/2-y*w/2,c+x*w/2-y*w/2,c+x*w/2+y*w/2,c-x*w/2+y*w/2]
        h.p+=[tuple(v) for v in q];h.f+=[(o,o+1,o+2),(o,o+2,o+3)];br=.62+.38*min(1,(c[1]-hc+rc)/(2*rc)) if conf!='cipres' else .85;h.c+=[(br,br,br,1)]*4;h.u+=[(0,1),(1,1),(1,0),(0,0)]
    D=h.dic();cc=np.array([0,hc-.5,0]);v=D['pos']-cc if conf!='cipres' else D['pos']*np.array([1,.1,1]);D['nor']=v/np.linalg.norm(v,axis=1,keepdims=True)   # normales esféricas: luz suave de copa
    escribir(f'{O}/{nom}.glb',[('Tronco',t.dic()),('Hojas',D)])
arbol('arbol',7.6,2.35,2.6,1);arbol('pino',9.5,2.6,5.5,2,'pino');arbol('cipres',8.5,.85,1,3,'cipres')
# arma
m=M();m.caja(0,.05,-.07,.028,.032,.19,(.06,.06,.065),r=.3,m=.9);m.caja(0,.022,-.06,.024,.028,.16,(.09,.09,.095),r=.5,m=.6);m.caja(0,-.035,.005,.026,.11,.045,(.05,.05,.05),r=.8);sal('pistola',('Pistola',m))
