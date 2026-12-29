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
#coche('compacto',4.05,1.76,1.47,.98,.12,parab=.78,luneta=.42,mal_h=1.02)
#coche('berlina',4.65,1.82,1.45,1.18,.72,parab=.85,luneta=.68)
#coche('todocamino',4.45,1.86,1.66,1.05,.12,parab=.72,luneta=.42,suelo=.26,cint=1.05,cap_h=1.06,mal_h=1.15,rr=.36,eje_d=.88)
#coche('furgoneta',4.95,1.92,1.93,.78,.05,parab=.8,luneta=.1,suelo=.24,cint=1.1,cap_h=1.08,mal_h=1.2,rr=.34,furgo=True)
#coche('familiar',4.62,1.81,1.49,1.12,.1,parab=.82,luneta=.5,mal_h=1.0)
# ================= OBJETOS ================= color de vértice; uv=(rugosidad,metal); alfa .5 = luz nocturna
class M:
    def __init__(s): s.p=[];s.f=[];s.c=[];s.u=[]
    def tri(s,v,f,c,r=.7,m=0.,luz=False):
        o=len(s.p);s.p+=[tuple(x) for x in v];s.f+=[tuple(o+i for i in t) for t in f];s.c+=[(*c,(luz if luz is not True else .5) if luz else 1)]*len(v);s.u+=[(r,m)]*len(v)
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
m=M()          # boca de metro: murete de granito, barandilla de forja y peldaños
for x in(-1.7,1.7):
    m.caja(x,.24,-1.5,.2,.48,4.3,(.50,.48,.45),r=.85)
    for i in range(15): m.caja(x,.82,-3.5+i*.286,.022,.72,.022,NE,r=.4,m=.6)
    m.caja(x,1.17,-1.5,.06,.05,4.2,NE,r=.4,m=.6);m.caja(x,.56,-1.5,.04,.03,4.2,NE,r=.4,m=.6)
m.caja(0,.24,-3.6,3.5,.48,.2,(.50,.48,.45),r=.85);m.caja(0,1.17,-3.6,3.5,.05,.06,NE,r=.4,m=.6)
for i in range(13): m.caja(-1.6+i*.267,.82,-3.6,.022,.72,.022,NE,r=.4,m=.6)
m.caja(0,.03,-1.5,3.2,.02,4.1,(.012,.012,.014),r=.95)
for i in range(7): c=max(.02,.30-i*.045);m.caja(0,.045,.42-i*.42,3.2,.012,.30,(c,c,c*.95),r=.8)
m.tubo([(-1.7,0,.75),(-1.7,3.3,.75)],[.05,.05],NE,r=.4,m=.8);m.caja(-1.7,3.35,.75,1.15,.42,.1,(.05,.16,.5),luz=True);m.caja(-1.7,3.35,.81,.5,.3,.02,(.75,.04,.05),luz=True)
sal('metro',('Metro',m))
m=M();a=.95;m.tri([(-1.25,0,0),(1.25,0,0),(1.25,-.75,a),(-1.25,-.75,a),(1.25,-.95,a),(-1.25,-.95,a)],[(0,2,1),(0,3,2),(3,4,2),(3,5,4),(0,1,2),(0,2,3),(3,2,4),(3,4,5)],(1,1,1),r=.9);sal('toldo',('Toldo',m))
m=M();m.caja(0,.3,.2,.8,.58,.32,(.8,.8,.77),r=.6);m.tubo([(.12,.3,.36),(.12,.3,.368)],[.22,.22],NE,n=14);sal('aire',('Aire',m))
# --- plaza y paseo: diseños propios
FE=(.035,.036,.04);GRN=(.62,.60,.57);BL=(.85,.85,.83);VC=(.30,.46,.22)
def prisma(ob,x,z,y0,y1,r0,r1,n,col,g=0.,tapa=True,**k):
    """tronco de pirámide de n lados (radio al vértice), con caras planas"""
    A=[(x+r0*math.sin(g+i*2*math.pi/n),y0,z+r0*math.cos(g+i*2*math.pi/n)) for i in range(n)];Bb=[(x+r1*math.sin(g+i*2*math.pi/n),y1,z+r1*math.cos(g+i*2*math.pi/n)) for i in range(n)]
    for i in range(n):
        j=(i+1)%n;ob.tri([A[i],A[j],Bb[j],Bb[i]],[(0,1,2),(0,2,3)],col,**k)
    if tapa and r1>1e-3: ob.tri(Bb,[(0,i,i+1) for i in range(1,n-1)],col,**k)
def barra(ob,a,b,gr,col=FE,n=5,**k): ob.tubo([a,b],[gr,gr],col,n=n,**dict(dict(r=.45,m=.6),**k))
m=M();m.tubo([(0,0,0),(0,.12,0),(0,.16,0),(0,.5,0),(0,.58,0),(0,.95,0),(0,1.05,0),(0,1.12,0),(0,2.95,0),(0,3.02,0),(0,3.1,0)],[.21,.21,.17,.15,.17,.10,.13,.065,.05,.09,.05],FE,n=10,r=.4,m=.7)
barra(m,(-.32,2.75,0),(.32,2.75,0),.018);prisma(m,0,0,3.1,3.16,.13,.17,4,FE,math.pi/4,r=.4,m=.7);prisma(m,0,0,3.17,3.68,.155,.27,4,(1.,.80,.52),math.pi/4,luz=True)
for i in range(4): t=math.pi/4+i*math.pi/2;barra(m,(.165*math.sin(t),3.16,.165*math.cos(t)),(.285*math.sin(t),3.69,.285*math.cos(t)),.014,n=4)
prisma(m,0,0,3.68,3.73,.31,.31,4,FE,math.pi/4,r=.4,m=.7);prisma(m,0,0,3.73,3.95,.30,.09,4,FE,math.pi/4,r=.4,m=.7);m.tubo([(0,3.95,0),(0,4.02,0),(0,4.05,0),(0,4.16,0)],[.07,.075,.02,.008],FE,n=6,r=.4,m=.7);sal('fernandina',('Farola',m))
m=M();m.tubo([(0,0,0),(0,.72,0)],[.062,.062],FE,n=10,r=.4,m=.5);m.tubo([(0,.72,0),(0,.82,0)],[.064,.064],(.9,.9,.88),n=10,r=.3);m.tubo([(0,.82,0),(0,.93,0),(0,.97,0)],[.062,.062,.035],FE,n=10,r=.4,m=.5);sal('bolardo',('Bolardo',m))
m=M()          # módulo de valla de 2 m con aspa
barra(m,(-1,0,0),(-1,.92,0),.03);barra(m,(-1,.86,0),(1,.86,0),.024);barra(m,(-1,.14,0),(1,.14,0),.018)
for a,b in((-1,0),(0,1)): barra(m,(a,.14,0),(b,.86,0),.012,n=4);barra(m,(a,.86,0),(b,.14,0),.012,n=4)
barra(m,(0,.05,0),(0,.86,0),.016);sal('vallita',('Vallita',m))
m=M()          # vallita baja de alcorque, tramo de 1 m
for i in range(5): barra(m,(-.5+i*.2,0,0),(-.5+i*.2,.36,0),.008,n=4)
barra(m,(-.5,.34,0),(.5,.34,0),.012,n=4);barra(m,(-.5,.1,0),(.5,.1,0),.010,n=4);sal('alcorque',('Alcorque',m))
m=M()          # templete de música: 10 m de lado
prisma(m,0,0,0,.42,5.0,5.0,8,GRN,math.pi/8,r=.8);prisma(m,0,0,.42,.47,5.12,5.12,8,(.42,.30,.24),math.pi/8,r=.8)
for i in range(8):
    t=math.pi/8+i*math.pi/4;t2=t+math.pi/4;P=lambda r,y,t=t:(r*math.sin(t),y,r*math.cos(t));Q=lambda r,y,t=t2:(r*math.sin(t),y,r*math.cos(t))
    m.tubo([P(4.75,.45),P(4.75,.9),P(4.75,.95),P(4.75,3.5)],[.11,.10,.065,.06],FE,n=8,r=.4,m=.7)
    for s in(.0,): barra(m,P(4.75,2.9),tuple(np.array(P(4.75,3.45))*.8+np.array(Q(4.75,3.45))*.2),.02,n=4);barra(m,Q(4.75,2.9),tuple(np.array(P(4.75,3.45))*.2+np.array(Q(4.75,3.45))*.8),.02,n=4)
    barra(m,P(4.75,3.5),Q(4.75,3.5),.07,n=4);barra(m,P(4.75,3.5),P(2.9,4.35),.05,n=4);barra(m,P(2.9,4.35),P(.35,6.0),.04,n=4)
    if i!=0:
        barra(m,P(4.75,1.35),Q(4.75,1.35),.028,n=4);barra(m,P(4.75,.6),Q(4.75,.6),.02,n=4)
        for k in range(1,14): a=np.array(P(4.75,.6))*(1-k/14)+np.array(Q(4.75,.6))*k/14;barra(m,tuple(a),tuple(a+np.array([0,.75,0])),.010,n=3)
for y0,y1,r0,r1,c,ru in((3.52,4.38,5.6,2.95,VC,.35),(4.42,6.05,2.95,.35,(.26,.42,.40),.12)):
    prisma(m,0,0,y0,y1,r0,r1,8,c,math.pi/8,r=ru,m=.15);prisma(m,0,0,y1-.03,y0-.03,r1,r0,8,tuple(.55*q for q in c),math.pi/8,tapa=False,r=.6)
prisma(m,0,0,3.40,3.54,5.62,5.62,8,(.2,.32,.15),math.pi/8,tapa=False,r=.5)
m.tubo([(0,6.05,0),(0,6.35,0),(0,6.4,0),(0,6.7,0)],[.34,.34,.12,.05],FE,n=8,r=.4,m=.7);m.tubo([(0,6.68,0),(0,6.74,0),(0,6.86,0),(0,6.98,0),(0,7.04,0)],[.02,.12,.18,.12,.02],(.5,.42,.2),n=10,r=.3,m=.9);sal('templete',('Templete',m))
m=M()          # quiosco de prensa
m.caja(0,.1,0,4.2,.2,3.0,(.3,.3,.3));m.caja(0,1.35,0,4.0,2.3,2.8,(.60,.62,.64),r=.45,m=.4)
for x in(-1.98,-1.0,0,1.0,1.98):
    for z in(-1.42,1.42): m.caja(x,1.35,z,.07,2.3,.06,(.36,.38,.40),r=.4,m=.6)
m.caja(0,1.45,1.43,1.7,1.7,.05,(.05,.05,.06),r=.12);m.caja(-1.5,1.45,1.43,.75,1.6,.05,(.55,.24,.10),r=.4);m.caja(1.5,1.45,1.43,.75,1.6,.05,(.10,.26,.42),r=.4)
m.caja(0,2.68,0,4.5,.42,3.3,(.27,.13,.09),r=.6)
for y0,y1,r0,r1 in((2.89,2.99,3.3,3.3),(2.99,3.75,3.25,1.1)):
    A=[(-r0*.76,y0,-r0*.55),(r0*.76,y0,-r0*.55),(r0*.76,y0,r0*.55),(-r0*.76,y0,r0*.55)];Bb=[(-r1*.9,y1,-r1*.35),(r1*.9,y1,-r1*.35),(r1*.9,y1,r1*.35),(-r1*.9,y1,r1*.35)] if r1!=r0 else [(a,y1,c) for a,_,c in A]
    for i in range(4): j=(i+1)%4;m.tri([A[j],A[i],Bb[i],Bb[j]],[(0,1,2),(0,2,3)],(.13,.12,.13),r=.7)
    m.tri(Bb[::-1],[(0,1,2),(0,2,3)],(.13,.12,.13),r=.7)
sal('prensa',('Prensa',m))
m=M()          # quiosco verde con toldo y carteles inventados
m.caja(0,1.4,0,3.6,2.6,2.6,(.40,.43,.41),r=.6);m.caja(0,2.82,0,4.3,.12,3.4,(.30,.27,.24),r=.8);m.caja(0,2.62,1.0,4.2,.26,1.5,(.02,.20,.11),r=.7)
for i,c in enumerate(((.05,.13,.30),(.45,.06,.10),(.08,.30,.30))): m.caja(-1.15+i*1.15,1.45,1.31,1.0,1.75,.04,(.16,.16,.17),r=.3);m.caja(-1.15+i*1.15,1.45,1.335,.88,1.6,.02,c,r=.2);m.caja(-1.15+i*1.15,1.9,1.348,.6,.1,.01,BL);m.caja(-1.15+i*1.15,1.2,1.348,.4,.5,.01,tuple(min(1,q*3+.1) for q in c))
sal('quiosco',('Quiosco',m))
m=M()          # mesa de terraza con cuatro sillas
m.tubo([(0,0,0),(0,.03,0),(0,.05,0),(0,.7,0)],[.24,.24,.03,.03],FE,n=8,r=.4,m=.6);m.tubo([(0,.70,0),(0,.735,0)],[.36,.36],(.72,.73,.74),n=14,r=.25,m=.8)
for i in range(4):
    t=i*math.pi/2+.4;c,s_=math.cos(t),math.sin(t);W=lambda x,y,z:(x*c+z*s_,y,-x*s_+z*c)
    for x,z in((-.2,.55),(.2,.55),(-.2,.95),(.2,.95)): barra(m,W(x,0,z),W(x,.45 if z<.9 else .86,z+(0 if z<.9 else .06)),.012,n=4)
    m.tri([W(-.22,.45,.53),W(.22,.45,.53),W(.22,.45,.97),W(-.22,.45,.97)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],(.10,.10,.11),r=.6);m.tri([W(-.21,.58,.985),W(.21,.58,.985),W(.21,.86,1.01),W(-.21,.86,1.01)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],(.10,.10,.11),r=.6)
sal('mesa',('Mesa',m))
m=M();m.tubo([(0,0,0),(0,.07,0),(0,.08,0),(0,2.5,0)],[.27,.27,.025,.022],(.5,.5,.5),n=8,r=.5,m=.4);prisma(m,0,0,2.15,2.62,1.7,.05,8,(1,1,1),r=.9);prisma(m,0,0,2.60,2.14,.05,1.69,8,(.55,.55,.55),tapa=False,r=.9);sal('sombrilla',('Sombrilla',m))
m=M()          # jardinera de granito con arbusto
m.caja(0,.27,0,1.5,.54,.62,(.55,.53,.49),r=.85);m.caja(0,.52,0,1.36,.06,.48,(.12,.08,.05),r=.95)
random.seed(4)
for i in range(9): x=random.uniform(-.55,.55);h_=random.uniform(.3,.62);prisma(m,x,random.uniform(-.1,.1),.5,.5+h_*.6,.12,.24,6,(.06,.14,.035),random.random(),r=.95);prisma(m,x,0,.5+h_*.6,.5+h_*1.15,.24,.05,6,(.08,.18,.045),random.random(),r=.95)
sal('jardinera',('Jardinera',m))
m=M()          # anclaje con bici pública (diseño propio)
m.caja(0,.45,-.75,.24,.9,.3,(.25,.27,.29),r=.4,m=.5);m.caja(0,.8,-.59,.14,.1,.02,(.1,.8,.5),luz=True);AZ=(.05,.28,.55)
for z in(-.42,.62):
    for i in range(14): t=i*2*math.pi/14;t2=(i+1)*2*math.pi/14;barra(m,(0,.34+.32*math.sin(t),z+.32*math.cos(t)),(0,.34+.32*math.sin(t2),z+.32*math.cos(t2)),.02,(.03,.03,.03),n=4,m=0.,r=.9)
for a,b in(((0,.34,-.42),(0,.95,-.28)),((0,.34,.62),(0,.42,.12)),((0,.42,.12),(0,.88,.42)),((0,.42,.12),(0,.62,-.36)),((0,.88,.42),(0,.98,.46))): barra(m,a,b,.032,AZ,n=5,m=.2,r=.35)
barra(m,(-.26,1.02,-.24),(.26,1.02,-.24),.016);m.caja(0,1.0,.46,.14,.06,.26,(.03,.03,.03),r=.7);barra(m,(0,.95,-.28),(0,1.02,-.24),.02);m.caja(0,.9,-.46,.34,.22,.24,(.2,.22,.24),r=.6);sal('bici',('Bici',m))
m=M();m.caja(0,.2,0,.5,.4,.2,GR,r=.4,m=.6);m.caja(0,1.45,0,1.3,2.0,.2,(.22,.24,.25),r=.35,m=.6)
for z in(-.106,.106): m.caja(0,1.45,z,1.12,1.75,.012,(.10,.22,.42) if z>0 else (.50,.14,.08),luz=.65);m.caja(0,1.9,z*1.1,.8,.16,.01,(.9,.9,.85),luz=.65);m.caja(0,1.2,z*1.1,.6,.6,.01,(.9,.62,.2) if z>0 else (.95,.85,.6),luz=.65)
sal('mupi',('Mupi',m))
m=M();m.caja(0,.55,0,1.15,1.05,.75,(.055,.06,.065),r=.6);m.caja(0,1.12,.02,1.22,.1,.84,(1,1,1),r=.5)
for x in(-.5,.5): m.tubo([(x-.03,.1,.3),(x+.03,.1,.3)],[.1,.1],NE,n=8)
sal('cubo',('Cubo',m))
m=M();barra(m,(0,0,0),(0,2.85,0),.03,(.5,.5,.5));m.tubo([(0,2.5,.03),(0,2.5,.05)],[.32,.32],(.70,.03,.04),n=20,r=.4);m.caja(0,2.5,.055,.46,.11,.01,(.92,.92,.92),r=.4);m.tubo([(0,2.5,.005),(0,2.5,.0)],[.32,.32],(.4,.4,.4),n=20);sal('prohibido',('Senal',m))
m=M();barra(m,(0,0,0),(0,2.7,0),.03,(.5,.5,.5));m.tubo([(0,2.35,.03),(0,2.35,.045)],[.3,.3],(.70,.03,.04),n=20,r=.4);m.tubo([(0,2.35,.04),(0,2.35,.052)],[.24,.24],(.04,.09,.42),n=20,r=.4)
for s_ in(1,): m.tri([(-.17,2.15,.056),(-.13,2.11,.056),(.17,2.55,.056),(.13,2.59,.056)],[(0,1,2),(0,2,3)],(.70,.03,.04))
m.tubo([(0,2.35,.005),(0,2.35,.0)],[.3,.3],(.4,.4,.4),n=20);sal('noaparcar',('Senal',m))
m=M()          # ascensor del metro
m.caja(0,.05,0,2.4,.1,2.4,(.3,.3,.32));m.caja(0,2.75,0,2.6,.2,2.6,(.42,.44,.46),r=.4,m=.6);m.caja(0,1.35,0,1.95,2.5,1.95,(.10,.15,.17),r=.06,m=.3)
for x in(-1.02,1.02):
    for z in(-1.02,1.02): m.caja(x,1.4,z,.12,2.7,.12,(.5,.52,.54),r=.3,m=.8)
m.caja(0,1.2,1.0,.05,2.2,.04,(.5,.52,.54),r=.3,m=.8);m.caja(0,2.45,1.04,1.7,.22,.03,(.05,.16,.5),luz=True);sal('ascensor',('Ascensor',m))
m=M()          # carpa de terraza: estructura con lona cruda y laterales de cristal
for x in(-3.6,0,3.6):
    for z in(-2.8,2.8): m.caja(x,1.35,z,.1,2.7,.1,(.22,.2,.19),r=.5,m=.4)
for i in range(6): x0,x1=-3.8+i*1.2667,-3.8+(i+1)*1.2667;xm=(x0+x1)/2;m.tri([(x0,2.7,3),(xm,2.95,3),(xm,2.95,-3),(x0,2.7,-3)],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],(.66,.60,.50),r=.95);m.tri([(xm,2.95,3),(x1,2.7,3),(x1,2.7,-3),(xm,2.95,-3)],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],(.66,.60,.50),r=.95)
for z in(-2.8,2.8): m.caja(0,2.6,z,7.4,.3,.06,(.36,.10,.08),r=.9);m.caja(0,.5,z,7.2,.95,.04,(.30,.33,.33),r=.1,m=.3)
sal('carpa',('Carpa',m))
m=M();barra(m,(0,.0,0),(0,-.55,0),.008,n=4);prisma(m,0,0,-1.0,-.62,.09,.17,4,(1.,.8,.5),math.pi/4,luz=True);prisma(m,0,0,-.62,-.5,.2,.05,4,FE,math.pi/4,r=.4,m=.7);prisma(m,0,0,-1.04,-1.0,.06,.1,4,FE,math.pi/4);sal('farolillo',('Farolillo',m))
# --- azoteas, calle y sitios de interés
BLN=(.62,.62,.60)
m=M();m.caja(0,.42,0,1.0,.75,.42,(.55,.56,.56),r=.5,m=.3);m.tubo([(-.2,.42,.215),(-.2,.42,.225)],[.28,.28],(.07,.07,.075),n=16);m.caja(0,.03,0,.9,.06,.5,FE);sal('ac',('Ac',m))
m=M();barra(m,(0,0,0),(0,3.0,0),.022,(.4,.4,.42))
for y,w in((2.9,.5),(2.7,.62),(2.5,.75),(2.3,.9)): barra(m,(-w/2,y,0),(w/2,y,0),.010,(.45,.45,.47),n=4)
barra(m,(0,2.5,-.5),(0,2.5,.5),.012,(.45,.45,.47),n=4);prisma(m,.5,.0,.6,.62,.36,.36,12,(.7,.7,.68));barra(m,(.5,0,0),(.5,.6,0),.025,(.4,.4,.42));sal('antena',('Antena',m))
m=M();m.caja(0,.6,0,.7,1.4,.55,(.42,.24,.17),r=.9);m.caja(0,1.34,0,.86,.1,.7,(.5,.48,.44))
for x in(-.17,.17): m.tubo([(x,1.38,0),(x,1.75,0)],[.09,.09],(.40,.20,.13),n=8,r=.9)
sal('chimenea',('Chimenea',m))
m=M()
for x in(-.8,.8):
    for z in(-.8,.8): barra(m,(x,0,z),(x*.85,1.5,z*.85),.05)
m.tubo([(0,1.5,0),(0,1.55,0),(0,3.3,0)],[1.05,1.12,1.12],(.36,.22,.14),n=14,r=.9);m.tubo([(0,3.3,0),(0,3.95,0)],[1.2,.06],(.16,.16,.17),n=14,r=.7);[m.tubo([(0,y,0),(0,y+.05,0)],[1.14,1.14],(.08,.08,.085),n=14) for y in(1.8,2.4,3.0)];sal('deposito',('Deposito',m))
m=M()
for i in range(3):
    m.tri([(-1+i*1.05-.5,.15,.55),(-1+i*1.05+.5,.15,.55),(-1+i*1.05+.5,.95,-.55),(-1+i*1.05-.5,.95,-.55)],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],(.015,.03,.09),r=.12,m=.4);barra(m,(-1+i*1.05,0,-.5),(-1+i*1.05,.92,-.5),.02)
sal('placas',('Placas',m))
m=M()          # valla publicitaria
for x in(-3,-1,1,3): barra(m,(x,0,0),(x,1.7,0),.07);barra(m,(x,0,-1.3),(x,1.6,0),.04)
m.caja(0,3.3,0,8.2,3.2,.16,(.13,.13,.14),r=.5);m.caja(0,3.3,.09,7.9,2.9,.03,(1,1,1),r=.5)
for x in(-3,0,3): barra(m,(x,1.6,.1),(x,1.5,.9),.02);m.caja(x,1.52,.95,.5,.1,.14,(.9,.88,.8),luz=True)
sal('vallap',('Vallap',m))
m=M();m.caja(0,.95,0,.78,1.9,.42,(.06,.20,.42),r=.4,m=.3);m.caja(0,1.35,.215,.46,.34,.02,(.10,.32,.45),luz=.65);m.caja(0,1.06,.24,.40,.05,.12,(.5,.5,.52));m.caja(0,1.76,.22,.70,.2,.03,(.9,.9,.88),luz=.65);m.caja(.2,1.02,.22,.12,.1,.02,(.1,.8,.4),luz=True);sal('cajero',('Cajero',m))
m=M();RO_=(.42,.035,.03);m.tubo([(0,0,0),(0,.06,0),(0,.08,0),(0,.55,0),(0,.58,0),(0,.62,0),(0,.70,0),(0,.76,0),(0,.80,0)],[.17,.17,.12,.12,.155,.155,.12,.07,.03],RO_,n=12,r=.5)
for a,b,g in(((-.22,.42,0),(.22,.42,0),.055),((0,.40,0),(0,.40,.20),.075)): m.tubo([a,b],[g,g],RO_,n=10,r=.5);[m.tubo([q,tuple(np.array(q)+(np.array(q)-np.array([0,.41,0]))*.12)],[g+.015,g+.015],(.5,.42,.12),n=10) for q in((a,b) if g<.06 else (b,))]
sal('hidrante',('Hidrante',m))
m=M()
for x in(-.75,.75): m.caja(x,.7,0,.09,1.3,.09,FE)
m.caja(0,3.6,0,1.9,5.2,.42,(.10,.11,.13),r=.3,m=.4);m.caja(0,3.6,.215,1.75,5.0,.02,(1,1,1),r=.3);m.caja(0,3.6,-.215,1.75,5.0,.02,(1,1,1),r=.3);m.caja(0,.12,0,2.3,.24,.8,(.35,.34,.33));sal('totem',('Totem',m))
m=M();m.caja(0,.05,0,1.16,.10,.26,(.05,.06,.07));m.caja(-.36,.06,0,.40,.11,.24,(.05,.22,.95),luz=True);m.caja(.36,.06,0,.40,.11,.24,(.05,.22,.95),luz=True);sal('puenteluz',('Puenteluz',m))
m=M()
for i,(x,cs) in enumerate(((-1.6,((.62,.02,.03),(.85,.55,.02),(.62,.02,.03))),(0,((.55,.02,.05),)*3),(1.6,((.02,.09,.42),)*3))):
    m.tubo([(x,0,0),(x,7.2,0),(x,7.3,0)],[.055,.035,.05],(.6,.6,.62),n=8,r=.3,m=.8)
    for k,c in enumerate(cs):
        for j in range(4):
            y=lambda t:7.05-t;x0,x1=x+.04+j*.36,x+.04+(j+1)*.36;z0,z1=math.sin(j*1.3+i)*.10*(j>0),math.sin((j+1)*1.3+i)*.10;h0,h1=((0,.27),(.27,.80),(.80,1.07))[k];d0,d1=j*.03,(j+1)*.03;m.tri([(x0,y(h1)-d0,z0),(x1,y(h1)-d1,z1),(x1,y(h0)-d1,z1),(x0,y(h0)-d0,z0)],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],c,r=.9)
sal('banderas',('Banderas',m))
m=M()          # gasolinera: marquesina, surtidores y monolito de precios
for x in(-5,5): m.caja(x,2.5,0,.42,5.0,.42,(.62,.62,.62),r=.4)
m.caja(0,5.3,0,15.5,.95,9.6,(1,1,1),r=.4);m.caja(0,4.8,0,15.3,.06,9.4,(.72,.72,.70),r=.6);m.caja(0,5.02,0,15.62,.12,9.72,(.9,.9,.88),luz=.65)
for x in(-5,-1.7,1.7,5):
    m.caja(x,.1,0,1.3,.2,2.6,(.42,.41,.40),r=.9)
    for z in(-.55,.55): m.caja(x,1.05,z,.62,1.7,.5,(.78,.78,.76),r=.35);m.caja(x,1.45,z+.26*(1 if z>0 else -1),.46,.32,.02,(.12,.4,.3),luz=.65);m.caja(x,1.82,z,.64,.16,.52,(1,1,1),r=.4);barra(m,(x+.33,1.3,z),(x+.36,.6,z),.022,NE)
for x in(-3.4,0,3.4): m.caja(x,4.74,-2,.9,.04,.5,(1.,.97,.9),luz=True);m.caja(x,4.74,2,.9,.04,.5,(1.,.97,.9),luz=True)
sal('gasolinera',('Gasolinera',m))
# árboles: tronco + tarjetas de hojas (malla aparte)
def arbol(nom,alt,rc,tr,seed,conf='redondo'):
    random.seed(seed);t=M();h=M();hc=alt-rc*(1 if conf=='redondo' or nom=='carrasco' else .4)
    t.tubo([(0,-.05,0),(.03,tr*.5,.02),(0,tr,0),(.05,hc,0)],[.19,.14,.12,.05],(1,1,1),n=8,r=.95)
    for i in range(6):
        a=i*1.05+random.random();r_=rc*.6;t.tubo([(0,tr+i*.12,0),(math.cos(a)*r_*.5,tr+.8+i*.15,math.sin(a)*r_*.5),(math.cos(a)*r_,tr+1.5+i*.2,math.sin(a)*r_)],[.065,.045,.02],(1,1,1),n=5,r=.95)
    n=dict(redondo=78,cipres=34,pino=46,cono=60)[conf] if nom!='platano' else 120;L_=M();n0=n
    for i in range(n+max(14,n//4)):
        lej=i>=n;u=random.random()*2-1;a=i*2.39996;s=math.sqrt(1-u*u);k=random.uniform(.55,1)
        if conf=='redondo': c=np.array([s*math.cos(a)*rc*k,hc+u*rc*.86*k,s*math.sin(a)*rc*k]);w=rc*.82
        elif conf=='cono': y=((i%n)+.5)/n if not lej else (i-n+.5)/max(14,n//4);q=rc*(1-y)**.8*random.uniform(.6,1);c=np.array([math.cos(a)*q,1.2+y*(alt-1.6),math.sin(a)*q]);w=rc*.35+1.3*(1-y)+.3
        elif conf=='cipres': y=((i%n)+.5)/n if not lej else (i-n+.5)/max(14,n//4);q=rc*math.sin(math.pi*min(1,y*.82+.16))**.7*.7;c=np.array([math.cos(a)*q,.5+y*(alt-1),math.sin(a)*q]);w=1.25
        else: c=np.array([s*math.cos(a)*rc*k,hc+u*rc*(.8 if nom=='carrasco' else .42)*k,s*math.sin(a)*rc*k]);w=rc*.75
        if lej: w*=1.75
        H_=L_ if lej else h
        d=c-np.array([0,hc if conf!='cipres' else c[1],0]);d/=np.linalg.norm(d)+1e-6
        d2=d+np.random.default_rng(i).normal(0,.45,3);d2/=np.linalg.norm(d2);x=np.cross(d2,(0,1,0));x/=np.linalg.norm(x)+1e-6;y=np.cross(x,d2);b=random.random()*6.28;x,y=x*math.cos(b)+y*math.sin(b),y*math.cos(b)-x*math.sin(b)
        o=len(H_.p);q=[c-x*w/2-y*w/2,c+x*w/2-y*w/2,c+x*w/2+y*w/2,c-x*w/2+y*w/2]
        H_.p+=[tuple(v) for v in q];H_.f+=[(o,o+1,o+2),(o,o+2,o+3)];br=.62+.38*min(1,(c[1]-hc+rc)/(2*rc)) if conf!='cipres' else .85;H_.c+=[(br,br,br,1)]*4;H_.u+=[(0,1),(1,1),(1,0),(0,0)]
    D,DL=h.dic(),L_.dic();cc=np.array([0,hc-.5,0])
    for D_ in(D,DL): v=D_['pos']-cc if conf not in('cipres','cono') else D_['pos']*np.array([1,.1,1])+np.array([0,.4*rc,0])*(conf=='cono');D_['nor']=v/np.linalg.norm(v,axis=1,keepdims=True)   # normales esféricas: luz suave de copa
    escribir(f'{O}/{nom}.glb',[('Tronco',t.dic()),('Hojas',D),('Lejos',DL)])
arbol('arbol',7.6,2.35,2.6,1);arbol('pino',9.5,2.6,5.5,2,'pino');arbol('cipres',8.5,.85,1,3,'cipres')
arbol('platano',13.5,4.3,3.4,4);arbol('arbolito',4.4,1.35,1.7,5);arbol('carrasco',10.5,2.9,4.2,6,'pino');arbol('cedro',11.5,3.4,1.2,7,'cono');arbol('chopo',14.,1.5,1.4,8,'cipres')
# arma
m=M();m.caja(0,.05,-.07,.028,.032,.19,(.06,.06,.065),r=.3,m=.9);m.caja(0,.022,-.06,.024,.028,.16,(.09,.09,.095),r=.5,m=.6);m.caja(0,-.035,.005,.026,.11,.045,(.05,.05,.05),r=.8);sal('pistola',('Pistola',m))
m=M();m.tubo([(0,0,.12),(0,0,.10),(0,0,-.10),(0,0,-.42),(0,0,-.70),(0,0,-.74)],[.021,.017,.015,.026,.034,.022],(.42,.27,.13),n=12,r=.45);m.tubo([(0,0,.10),(0,0,-.10)],[.0185,.0165],(.05,.05,.055),n=10,r=.8);sal('bate',('Bate',m))
m=M();m.caja(0,.045,-.10,.045,.075,.34,(.05,.05,.055),r=.35,m=.8);m.tubo([(0,.05,-.27),(0,.05,-.40)],[.012,.012],(.03,.03,.03),n=8,r=.3,m=.9);m.caja(0,-.045,.0,.032,.12,.045,(.045,.045,.05),r=.8);m.caja(0,-.09,-.10,.028,.20,.045,(.08,.08,.085),r=.5,m=.6);m.caja(0,.035,.16,.022,.05,.20,(.05,.05,.055),r=.6);m.caja(0,.095,-.05,.014,.02,.12,(.03,.03,.03),r=.5);sal('subfusil',('Subfusil',m))
m=M();m.tubo([(0,.05,-.10),(0,.05,-.68)],[.014,.014],(.05,.05,.055),n=10,r=.3,m=.9);m.tubo([(0,.018,-.12),(0,.018,-.58)],[.013,.013],(.07,.07,.075),n=8,r=.35,m=.8);m.caja(0,.018,-.36,.045,.045,.18,(.30,.17,.08),r=.55);m.caja(0,.035,-.02,.04,.07,.24,(.06,.06,.065),r=.35,m=.8);m.caja(0,-.02,.20,.036,.09,.28,(.32,.18,.08),r=.55);m.caja(0,-.035,.06,.03,.07,.06,(.30,.17,.08),r=.55);sal('escopeta',('Escopeta',m))
