"""Convierte las piezas reconocidas en geometría 3D nítida."""
import math,numpy as np,cv2,os
import reconstruye as RC
_T=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../texturas/muro_color.jpg'));S=1024
def lin(c): c=np.clip(np.asarray(c,float)/255,0,1);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
MED=np.array([lin(_T[(i//4)*S:(i//4+1)*S,(i%4)*S:(i%4+1)*S].reshape(-1,3)[::97]).mean(0)[::-1] for i in range(8)])
def capa(bgr):
    """material y tinte (lineal RGB) para un color real"""
    b,g,r=[float(x) for x in bgr];hsv=cv2.cvtColor(np.uint8([[[b,g,r]]]),cv2.COLOR_BGR2HSV)[0,0];rgb=lin([r,g,b])
    if hsv[1]>58 and (hsv[0]<20 or hsv[0]>172): l=min((0,5,7,1),key=lambda i:np.abs(np.log(MED[i]/MED[i].sum())-np.log((rgb+.004)/(rgb+.004).sum())).sum())
    else: l=2 if (r+g+b)/3>105 else 3
    return l,tuple(np.clip(rgb/MED[l],.12,1.98))
def mezcla(l):
    """color de obra creíble a partir de varias paredes (peso = superficie al sol)"""
    w=np.array([max(1e-3,e[1]) for e in l]);A=cv2.cvtColor(np.uint8([[np.clip(e[0],0,255) for e in l]]),cv2.COLOR_BGR2LAB)[0].astype(float)
    def cu(v,q): o=np.argsort(v);k=np.cumsum(w[o])/w.sum();return v[o][min(len(o)-1,np.searchsorted(k,q))]
    L,a,b=cu(A[:,0],.7),cu(A[:,1],.5)-128,cu(A[:,2],.5)-128
    a=max(a,-1.+.12*max(b,0));b=max(b,a*.85-1,-3)          # ni paredes verdes ni moradas: es luz de sombra
    r=np.hypot(a,b);f=min(1,42/max(r,1));return cv2.cvtColor(np.uint8([[[np.clip(L,30,245),128+a*f,128+b*f]]]),cv2.COLOR_LAB2BGR)[0,0].astype(float)
def rgbl(bgr): return tuple(np.clip(lin(np.asarray(bgr)[::-1]),.01,.95))
class Muro:
    def __init__(s,z,a,q,n,lay,tint,seed):
        s.z=z;s.a=np.asarray(a,float);s.L=math.dist(a,q);s.d=(np.asarray(q)-a)/s.L;s.n=np.asarray(n,float);s.lay=lay;s.tint=tint;s.seed=seed
    def p(s,x,y,o): e=s.a+s.d*x+s.n*o;return (e[0],y,-e[1])
    def cara(s,k,P,N,uv,uv2,col): o=(0,1,2,0,2,3);s.z.add(k,[P[i] for i in o],[N]*6,[uv[i] for i in o],[uv2]*6,[col]*6)
    def frente(s,k,x0,x1,y0,y1,o,uv2,col,uv=None,ya=None,yb=None):
        ya=y1 if ya is None else ya;yb=y1 if yb is None else yb
        s.cara(k,[s.p(x0,y0,o),s.p(x0,ya,o),s.p(x1,yb,o),s.p(x1,y0,o)],(s.n[0],0,-s.n[1]),uv or [(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def pieza(s,t,x0,x1,y0,y1,o,col,sd=0.): s.frente('pieza',x0,x1,y0,y1,o,(t+.05+.9*(sd%1.),math.floor((x1-x0)*100)+min(.99,(y1-y0)/10)),col)
    def lado(s,k,x,y0,y1,o0,o1,sg,uv2,col):          # canto vertical; sg=+1 mira hacia +x
        N=(s.d[0]*sg,0,-s.d[1]*sg);A,B=(o1,o0) if sg>0 else (o0,o1)
        s.cara(k,[s.p(x,y0,A),s.p(x,y1,A),s.p(x,y1,B),s.p(x,y0,B)],N,[(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def plano(s,k,x0,x1,y,o0,o1,sg,uv2,col):         # tapa; sg=+1 mira arriba
        P=[s.p(x0,y,o1),s.p(x0,y,o0),s.p(x1,y,o0),s.p(x1,y,o1)];P=P if sg>0 else P[::-1];s.cara(k,P,(0,sg,0),[(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def caja(s,x0,x1,y0,y1,o0,o1,col,k='pieza',uv2=(.5,100.),bajo=True):
        s.frente(k,x0,x1,y0,y1,o1,uv2,col);s.lado(k,x0,y0,y1,o0,o1,-1,uv2,col);s.lado(k,x1,y0,y1,o0,o1,1,uv2,col);s.plano(k,x0,x1,y1,o0,o1,1,uv2,col)
        if bajo: s.plano(k,x0,x1,y0,o0,o1,-1,uv2,col)
    def pared(s,x0,x1,y0,y1): s.frente('muro',x0,x1,y0,y1,0,(s.lay,s.seed),s.tint)
def levanta(z,a,q,n,lo,hh,r,lay,tint,seed,rng,calle,estilo):
    """r: resultado de reconstruye.analiza (o None). hh: cotas de coronación por tramos"""
    m=Muro(z,a,q,n,lay,tint,seed);L=m.L;ns=len(hh)-1;hm=float(min(hh));cla=(.62,.60,.56);hu=[]
    V=[];Pu=[];Te=[];To=[]
    if r is not None and r['cob']>=.3 and r['color'] is not None: V,Pu,Te,To=[list(r[k]) for k in('ventanas','puertas','terrazas','toldos')]
    elif calle and L>2.4:            # sin foto útil: ritmo de ventanas del propio edificio
        k=max(1,int(L/estilo['paso']));pl=max(1,int(round(hm/estilo['fh'])))
        for f in range(pl):
            y=estilo['f0']+(f+0)*estilo['fh'] if f else 0
            for c in range(k):
                x=(c+.5)*L/k;w=estilo['w']/2;yb=y+(estilo['y0'] if f else 1.0);yt=min(yb+estilo['h'],hm-.35)
                if yb>=lo+.1 and yt-yb>.6: V.append(dict(x0=x-w,x1=x+w,y0=yb,y1=yt,per=rng.choice([0,.3,.6,1.]),col=estilo['per'],q=f+1))
    if lo<.1 and calle and L>5 and r is not None:
        lib=lambda x0,x1:all(min(x1,p['x1'])-max(x0,p['x0'])<-.2 for p in Pu)
        gran=[p for p in Pu if p['y0']<.55]
        if not gran:
            for t in range(12):
                x=rng.uniform(.8,L-2.2)
                if lib(x,x+1.4): Pu.append(dict(x0=x,x1=x+1.4,y0=0.,y1=2.35,col=np.array([40,36,34.])));break
    for p in Pu:
        w=p['x1']-p['x0']
        if p['y0']<.55 and p['y1']>1.9 and w>.75: hu.append((p['x0'],0.,p['x1'],min(p['y1'],3.2),'puerta',p))
        elif p['y1']-p['y0']>.5: y0=max(p['y0'],.75);hu.append((p['x0'],y0,p['x1'],max(p['y1'],y0+.7),'vent',dict(p,per=rng.choice([0,.5,1.]),q=1)))
    for v in V: hu.append((v['x0'],v['y0'],v['x1'],v['y1'],'vent',v))
    H=[]
    for h in hu:
        x0,y0,x1,y1=max(.12,h[0]),max(lo+(.0 if h[4]=='puerta' else .12),h[1]),min(L-.12,h[2]),min(hm-.15,h[3])
        if x1-x0<.35 or y1-y0<.4 or any(min(x1,g[2])-max(x0,g[0])>-.06 and min(y1,g[3])-max(y0,g[1])>-.06 for g in H): continue
        H.append((x0,y0,x1,y1,h[4],h[5]))
    # pared con huecos, por franjas
    ys=sorted({lo,hm,*[h[1] for h in H],*[h[3] for h in H]})
    for y0,y1 in zip(ys[:-1],ys[1:]):
        if y1-y0<1e-3: continue
        ym=(y0+y1)/2;x=0.
        for h in sorted(h for h in ((g[0],g[2]) for g in H if g[1]<ym<g[3])):
            if h[0]-x>1e-3: m.pared(x,h[0],y0,y1)
            x=h[1]
        if L-x>1e-3: m.pared(x,L,y0,y1)
    for t in range(ns):
        if max(hh[t],hh[t+1])>hm+.02: m.frente('muro',L*t/ns,L*(t+1)/ns,hm,hm,0,(lay,seed),tint,ya=hh[t],yb=hh[t+1])
    osc=tuple(c*.8 for c in tint);R=.17
    for x0,y0,x1,y1,tp,v in H:
        rd=.32 if tp=='puerta' else R
        m.lado('jamba',x0,y0,y1,-rd,0,1,(lay,seed),osc);m.lado('jamba',x1,y0,y1,-rd,0,-1,(lay,seed),osc);m.plano('jamba',x0,x1,y1,-rd,0,-1,(lay,seed),osc)
        sd=rng.random()
        if tp=='puerta':
            w=x1-x0;m.pieza(5 if w<2.0 else (6 if rng.random()<.45 else 7),x0,x1,y0,y1,-rd,(.10,.09,.085) if w<2 else (.42,.43,.44),sd);continue
        m.plano('detalle',x0,x1,y0,-rd,0,1,(.5,100.),cla);m.pieza(1,x0,x1,y0,y1,-rd,estilo['marco'],sd)
        per=v['per'] if v['per']>=0 else rng.choice([0,.3,.6,1.])
        if per>.12: m.pieza(2,x0+.03,x1-.03,y1-(y1-y0)*(1. if per>.85 else per),y1,-rd+.05,rgbl(np.clip(np.asarray(v['col'],float)*1.0,70,225)),sd)
        m.frente('detalle',x0-.05,x1+.05,y0-.07,y0,.07,(.5,100.),cla);m.plano('detalle',x0-.05,x1+.05,y0,0,.07,1,(.5,100.),cla);m.plano('detalle',x0-.05,x1+.05,y0-.07,0,.07,-1,(.5,100.),cla)
        if tp=='vent' and x1-x0>1.75 and y1-y0>1.6 and v.get('q',1)>1:      # hueco grande: terraza metida, con su barandilla
            m.pieza(3,x0,x1,y0,y0+1.0,-.02,(.05,.05,.055));continue
        if v['y1']-v['y0']>1.95 and v.get('q',1)>1 and not any(T['x0']-.1<(x0+x1)/2<T['x1']+.1 and T['y0']-.3<y0<T['y1'] for T in Te):
            m.caja(x0-.1,x1+.1,y0-.12,y0-.02,0,.32,cla);m.pieza(3,x0-.1,x1+.1,y0,y0+1.0,.3,(.03,.03,.035));m.lado('pieza',x0-.1,y0,y0+1.0,0,.3,-1,(3.05,30.1),(.03,.03,.035));m.lado('pieza',x1+.1,y0,y0+1.0,0,.3,1,(3.05,30.1),(.03,.03,.035))
    for T in Te:
        x0,x1,y0,dep=max(0,T['x0']),min(L,T['x1']),max(lo+.3,T['y0']),T['dep'];y1=min(hm-.05,T['y1'])
        if x1-x0<1. or y1-y0<1.6: continue
        m.caja(x0,x1,y0-.17,y0,0,dep,cla);cp=rgbl(np.clip(T['col'],25,235));sol=T['var']<30 or T['cer']
        m.pieza(1,x0+.35,x1-.35,y0+.03,min(y0+2.15,y1-.2),.012,estilo['marco'],rng.random())
        if T['cer']:
            m.caja(x0,x1,y0,y0+.95,dep-.08,dep,cp);k=max(1,round((x1-x0)/1.3))
            for c in range(k): m.pieza(1,x0+(x1-x0)*c/k,x0+(x1-x0)*(c+1)/k,y0+.95,y1-.17,dep-.02,(.7,.7,.68),rng.random())
            for x,sg in((x0,-1),(x1,1)): m.lado('pieza',x,y0,y0+.95,0,dep,sg,(.5,100.),cp);m.lado('pieza',x,y0+.95,y1-.17,0,dep,sg,(1.05+.9*rng.random(),math.floor(dep*100)+min(.99,(y1-y0-1.1)/10)),(.7,.7,.68))
            m.plano('pieza',x0,x1,y1-.15,0,dep,1,(.5,100.),cla)
        elif sol: m.caja(x0,x1,y0,y0+.98,dep-.1,dep,cp);m.lado('pieza',x0,y0,y0+.98,0,dep,-1,(.5,100.),cp);m.lado('pieza',x1,y0,y0+.98,0,dep,1,(.5,100.),cp)
        else:
            m.pieza(3,x0,x1,y0,y0+1.02,dep-.03,(.05,.05,.055));u=(3.05,math.floor(dep*100)+.102);m.lado('pieza',x0,y0,y0+1.02,0,dep-.03,-1,u,(.05,.05,.055));m.lado('pieza',x1,y0,y0+1.02,0,dep-.03,1,u,(.05,.05,.055))
    for x0,y0,x1,y1,c in To:
        x0,x1=max(0,x0),min(L,x1);b=0.
        if x1-x0<.8 or y1>hm+.2: continue
        for T in Te:
            if T['x0']-.4<(x0+x1)/2<T['x1']+.4 and T['y0']<(y0+y1)/2<T['y1']+.4: b=T['dep']
        sal=b+min(.95,.35+.45*(y1-y0));N=np.array([m.n[0]*.5,.85,-m.n[1]*.5]);N=tuple(N/np.linalg.norm(N));col=rgbl(np.clip(np.asarray(c,float)*1.12,12,240));w=math.floor((x1-x0)*100)
        m.cara('pieza',[m.p(x0,y0,sal),m.p(x0,y1,b+.03),m.p(x1,y1,b+.03),m.p(x1,y0,sal)],N,[(0,0),(0,1),(1,1),(1,0)],(4.05+.9*rng.random(),w+.2),col)
        m.frente('pieza',x0,x1,y0-.2,y0,sal,(4.05+.9*rng.random(),w+.02),col)
    # cornisa y zócalo
    al=max(.16,min(.6,(r or {}).get('alero',0) or .2))
    for t in range(ns):
        A,B=L*t/ns,L*(t+1)/ns;ha,hb=hh[t],hh[t+1];P=[m.p(A,ha-.16,al),m.p(A,ha+.03,al),m.p(B,hb+.03,al),m.p(B,hb-.16,al)];N=(m.n[0],0,-m.n[1]);uv=[(0,0),(0,1),(1,1),(1,0)];cc=estilo['cornisa']
        m.cara('pieza',P,N,uv,(.5,100.),cc);m.cara('pieza',[m.p(A,ha+.03,al),m.p(A,ha+.03,-.25),m.p(B,hb+.03,-.25),m.p(B,hb+.03,al)],(0,1,0),uv,(.5,100.),cc);m.cara('pieza',[m.p(A,ha-.16,0),m.p(A,ha-.16,al),m.p(B,hb-.16,al),m.p(B,hb-.16,0)],(0,-1,0),uv,(.5,100.),cc)
    if lo<.1 and calle:
        x=0.
        for g in sorted([(h[0],h[2]) for h in H if h[1]<.8]): 
            if g[0]-x>.05: m.caja(x,g[0],0,.75,0,.035,(.30,.29,.28),bajo=False)
            x=g[1]
        if L-x>.05: m.caja(x,L,0,.75,0,.035,(.30,.29,.28),bajo=False)
def bajos(C,h,x0,z0,T,libre):
    """jardineras, muretes y setos: volúmenes bajos de la malla -> [(contorno, alto, verde, color)]"""
    n=h.shape[0];e=T/n;m=((h>.3)&(h<1.75)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);out=[]
    for c in cs:
        ar=cv2.contourArea(c)*e*e
        if ar<1.3 or ar>900: continue
        p=cv2.approxPolyDP(c,2.2,True)[:,0]
        if len(p)<3: continue
        k=np.zeros_like(m);cv2.drawContours(k,[c],-1,1,-1);k=k>0;px=C[k][:,:3].astype(float);col=np.median(px,0);al=float(np.percentile(np.clip(h[k],0,3),60));P=[((x+.5)*e+x0,(y+.5)*e+z0) for x,y in p]
        if not libre(P): continue
        out.append((P,max(.35,min(1.6,al)),2*col[1]-col[0]-col[2]>12,col))
    return out
