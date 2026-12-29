"""Convierte las piezas reconocidas en geometría 3D nítida."""
import math,numpy as np,cv2,os
import reconstruye as RC
_T=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../texturas/muro_color.jpg'));S=1024
def lin(c): c=np.clip(np.asarray(c,float)/255,0,1);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
MED=np.array([lin(_T[(i//4)*S:(i//4+1)*S,(i%4)*S:(i%4+1)*S].reshape(-1,3)[::97]).mean(0)[::-1] for i in range(12)])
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
def sanea(c,ok,col,obj,so=0.,P=14):
    """quita copas, manchas oscuras grandes y sombras de la foto; devuelve foto igualada y validez"""
    h,w=ok.shape;hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);H,S_,V_=[hsv[...,i].astype(int) for i in range(3)];lw=float(np.mean(col));L=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype('f4');K=lambda m:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,int(m*P)|1),)*2);v=ok.astype(np.uint8)
    ver=((H>28)&(H<82)&(S_>38)&(V_<150)).astype(np.uint8);ver=cv2.dilate(cv2.morphologyEx(ver,cv2.MORPH_OPEN,K(.45)),K(.7))
    osc=((L<.42*lw)|(v==0)).astype(np.uint8);pd=int(2*P);osc=cv2.copyMakeBorder(osc,pd,pd,pd,pd,cv2.BORDER_REPLICATE);osc=cv2.dilate(cv2.morphologyEx(osc,cv2.MORPH_OPEN,K(1.9)),K(.5))[pd:-pd,pd:-pd]
    v[(ver>0)|(osc>0)]=0;v=cv2.morphologyEx(cv2.copyMakeBorder(v,pd,pd,pd,pd,cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,K(1.3))[pd:-pd,pd:-pd]
    # luz pareja: se divide por la luz media de la pared alrededor (sin contar huecos ni carpinterías)
    m=((v>0)&(L>.5*lw)&(S_>.0)).astype('f4');e=max(1,min(h,w)//160);sm=lambda q:cv2.resize(cv2.GaussianBlur(cv2.resize(q,(max(2,w//4),max(2,h//4)),interpolation=cv2.INTER_AREA),(0,0),1.5*P/4),(w,h));mm=sm(m);f=c.astype('f4')
    B=np.dstack([sm(f[...,i]*m)/np.maximum(mm,1e-3) for i in range(3)]);B=np.where(mm[...,None]>.04,B,np.asarray(col,'f4'));g=np.clip(np.asarray(obj,'f4')/np.maximum(B,8),.55,2.6);g=g*.8+.2*g.mean(2,keepdims=True)
    r=np.clip(f*g,0,255).astype(np.uint8);l1=cv2.cvtColor(r,cv2.COLOR_BGR2LAB).astype('f4');l0=cv2.cvtColor(np.uint8([[np.clip(obj,0,255)]]),cv2.COLOR_BGR2LAB)[0,0].astype('f4');de=np.sqrt((((l1-l0)*np.array([.7,1.2,1.2],'f4'))**2).sum(2))
    # manchas sin forma de hueco (sombras de árbol, coches, churretes): fuera. Lo rectangular se queda.
    lo_=float(np.mean(obj));o2=((cv2.cvtColor(r,cv2.COLOR_BGR2GRAY)<.46*lo_)|(v==0)).astype(np.uint8);o2=cv2.copyMakeBorder(o2,pd,pd,pd,pd,cv2.BORDER_REPLICATE);o2=cv2.dilate(cv2.morphologyEx(o2,cv2.MORPH_OPEN,K(1.5)),K(.7))[pd:-pd,pd:-pd];v[o2>0]=0
    b=cv2.morphologyEx(((cv2.GaussianBlur(de,(0,0),2.5)>17)&(v>0)).astype(np.uint8),cv2.MORPH_OPEN,K(.3));N,la,st,_=cv2.connectedComponentsWithStats(b,8);q=np.zeros_like(v)
    for i in range(1,N):
        x,y,bw,bh,ar=st[i];ex=ar/(bw*bh);am=ar/P/P;pie=(h-y-bh)<.5*P
        if so>.5 and (am>1.6 and ex<.60 or pie and am>1.2 and ex<.75 or am>5 and ex<.7) or so<=.5 and pie and am>2.5 and ex<.5: q[la==i]=1
    if q.any(): v[cv2.dilate(q,K(.45))>0]=0
    # la pared lisa la pone el material nítido; la foto aporta huecos, balcones, zócalos y colores
    dist=cv2.GaussianBlur(de,(0,0),2.);a=np.clip((dist-7)/12,0,1);return r,v,(np.zeros_like(a) if so>.38 else .30+.70*a),de
class Atlas:
    """fotos reales de todas las fachadas de una zona, igualadas de luz, en una sola imagen"""
    def __init__(s,L,W=1536,e=6.5/14):
        P=[]
        for k,q in enumerate(L):
            if q is None: continue
            c,ok,col,obj,so,rr=q;v0=ok;c,ok,fz,rr['de']=sanea(c,ok,col,obj,so);col=obj;rr['val']=v0 if so>.38 else ok
            if so>.38: continue
            if rr['lo']<.1:       # a pie de calle la foto trae coches y gente: manda el relieve
                yy=(np.arange(c.shape[0])[::-1]+.5)/14;fz=fz*np.clip((yy-2.7)/.7,0,1)[:,None]
            if ok.mean()<.08: continue
            w,h=min(W-6,max(4,int(c.shape[1]*e))),max(4,int(c.shape[0]*e));v=cv2.erode(np.pad(ok.astype(np.uint8),1,constant_values=1),np.ones((3,3)))[1:-1,1:-1]
            c=c.copy();c[v==0]=np.clip(col,0,255);c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(c,(0,0),1.1);c=cv2.addWeighted(c,1.7,bl,-.7,0);a=cv2.resize((cv2.GaussianBlur(v*255,(0,0),2.)*fz).astype(np.uint8),(w,h));P.append((h,w,k,np.dstack([c,np.maximum(a,8)])))
        P.sort(key=lambda p:-p[0]);x=y=2;fh=0;pos=[];s.R=[None]*len(L)
        for h,w,k,im in P:
            if x+w+2>W: x=2;y+=fh+3;fh=0
            pos.append((x,y));x+=w+3;fh=max(fh,h)
        H=int(math.ceil((y+fh+4)/64)*64);A=np.zeros((H,W,4),np.uint8);A[...,3]=8
        for (h,w,k,im),(x,y) in zip(P,pos):
            A[y-1:y+h+1,x-1:x+w+1]=cv2.copyMakeBorder(im,1,1,1,1,cv2.BORDER_REPLICATE);s.R[k]=((x+.5)/W,(y+.5)/H,(x+w-.5)/W,(y+h-.5)/H)
        s.A=A
class Muro:
    at=None
    def __init__(s,z,a,q,n,lay,tint,seed):
        s.z=z;s.a=np.asarray(a,float);s.L=math.dist(a,q);s.d=(np.asarray(q)-a)/s.L;s.n=np.asarray(n,float);s.lay=lay;s.tint=tint;s.seed=seed
    def p(s,x,y,o): e=s.a+s.d*x+s.n*o;return (e[0],y,-e[1])
    def cara(s,k,P,N,uv,uv2,col): o=(0,1,2,0,2,3);s.z.add(k,[P[i] for i in o],[N]*6,[uv[i] for i in o],[uv2]*6,[col]*6)
    def frente(s,k,x0,x1,y0,y1,o,uv2,col,uv=None,ya=None,yb=None):
        ya=y1 if ya is None else ya;yb=y1 if yb is None else yb
        s.cara(k,[s.p(x0,y0,o),s.p(x0,ya,o),s.p(x1,yb,o),s.p(x1,y0,o)],(s.n[0],0,-s.n[1]),uv or [(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def pieza(s,t,x0,x1,y0,y1,o,col,sd=0.): s.frente('balcon' if t==3 else 'pieza',x0,x1,y0,y1,o,(t+.05+.9*(sd%1.),math.floor((x1-x0)*100)+min(.99,(y1-y0)/10)),col)
    def lado(s,k,x,y0,y1,o0,o1,sg,uv2,col):          # canto vertical; sg=+1 mira hacia +x
        N=(s.d[0]*sg,0,-s.d[1]*sg);A,B=(o1,o0) if sg>0 else (o0,o1)
        s.cara(k,[s.p(x,y0,A),s.p(x,y1,A),s.p(x,y1,B),s.p(x,y0,B)],N,[(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def plano(s,k,x0,x1,y,o0,o1,sg,uv2,col):         # tapa; sg=+1 mira arriba
        P=[s.p(x0,y,o1),s.p(x0,y,o0),s.p(x1,y,o0),s.p(x1,y,o1)];P=P if sg>0 else P[::-1];s.cara(k,P,(0,sg,0),[(0,0),(0,1),(1,1),(1,0)],uv2,col)
    def caja(s,x0,x1,y0,y1,o0,o1,col,k='balcon',uv2=(.5,100.),bajo=True):
        s.frente(k,x0,x1,y0,y1,o1,uv2,col);s.lado(k,x0,y0,y1,o0,o1,-1,uv2,col);s.lado(k,x1,y0,y1,o0,o1,1,uv2,col);s.plano(k,x0,x1,y1,o0,o1,1,uv2,col)
        if bajo: s.plano(k,x0,x1,y0,o0,o1,-1,uv2,col)
    def pared(s,x0,x1,y0,y1,ya=None,yb=None):
        k='foto' if s.at and y1>s.lo+1e-3 or s.at and ya is not None else 'muro';s.frente(k,x0,x1,y0,y1,0,(s.lay,s.seed),s.tint,ya=ya,yb=yb)
        if k=='foto':
            u0,v0,u1,v1=s.at;ya=y1 if ya is None else ya;yb=y1 if yb is None else yb;f=lambda x,y:(u0+(u1-u0)*x/s.L,v0+(v1-v0)*min(1.,max(0.,(s.hi-y)/(s.hi-s.lo))));P=[f(x0,y0),f(x0,ya),f(x1,yb),f(x1,y0)]
            if not hasattr(s.z,'at'): s.z.at=[]
            s.z.at.extend(P[i] for i in(0,1,2,0,2,3))
def completa(m,L,lo,hm,r,V,Pu,Te,To,es,rng,clase,plantas,prueba=False):
    """termina lo que la foto no enseña (árboles, coches, sombra) siguiendo las filas y columnas que sí se ven"""
    v=r.get('val') if r is not None else None;P=14;fh=(r or {}).get('fh') or es['fh'];f0=(r or {}).get('f0');f0=es['f0'] if f0 is None else f0;pl=int((r or {}).get('pl') or max(1,round(hm/fh)))
    def visto(x0,x1,y0,y1):
        if v is None: return 0.
        a,b=int(max(0,(m.hi-y1)*P)),int((m.hi-y0)*P)+1;c=v[a:b,int(max(0,x0)*P):int(x1*P)+1];return float(c.mean()) if c.size else 1.
    D=r.get('de') if r is not None else None
    def raro(x0,x1,y0,y1):       # cuánto se aparta la foto del color de la pared, y dónde cae el centro del hueco
        if D is None: return 99.,0.
        a,b=int(max(0,(m.hi-y1)*P)),int((m.hi-y0)*P)+1;i=int(max(0,x0-.5)*P);c=D[a:b,i:int((x1+.5)*P)+1]
        if not c.size: return 0.,0.
        w=np.maximum(np.minimum(c,40).mean(0)-8,0);k=int((x1-x0)*P);n=max(1,len(w)-k);s=np.convolve(w,np.ones(max(1,min(k,len(w)))),'valid');j=int(s.argmax());return float(np.minimum(c[:,j:j+k],40).mean()),i/P+j/P-x0
    lib=lambda x0,x1,y0,y1:not any(min(x1,e['x1'])-max(x0,e['x0'])>-.35 and min(y1,e['y1'])-max(y0,e['y0'])>-.2 for l in(V,Pu,Te) for e in l)
    lin=lambda q:f0+fh*q
    so=(r or {}).get('sombra',0.) or 0.;um=13*(1-.45*min(1,so))
    if clase!=1 or plantas>2:
        if pl>=5:      # bloque alto: una ventana suelta que no se repite en otras plantas es un error de lectura
            for e in list(V):
                if e.get('q',1)<2: continue
                c=(e['x0']+e['x1'])/2;n_=len({g['q'] for g in V+Te if g.get('q',1)>1 and g['x0']-.45<c<g['x1']+.45})
                if n_<(max(3,.45*(pl-1)) if so>.38 else 2): V.remove(e)
        al=[e for e in V if e.get('q',1)>1 and e['x1']-e['x0']>.6];cx=[]
        for x in sorted((e['x0']+e['x1'])/2 for e in al):
            if not cx or x-cx[-1][-1]>.7: cx.append([x])
            else: cx[-1].append(x)
        cx=[float(np.mean(c)) for c in cx];df=[b-a for a,b in zip(cx[:-1],cx[1:]) if b-a>1.9];sp=float(np.clip(np.median(df),2.3,4.2)) if df else 3.1;pu=[0.]+cx+[L];nx=list(cx)
        for i,(a,b) in enumerate(zip(pu[:-1],pu[1:])):
            pa=a if i else a-sp*.5;pb=b if i<len(pu)-2 else b+sp*.5;n=int(round((pb-pa)/sp))
            nx+=[pa+(pb-pa)*k/n for k in range(1,n)]
        w=float(np.median([e['x1']-e['x0'] for e in al])) if len(al)>2 else es['w'];ya=float(np.median([e['y0']-lin(e['q']-1) for e in al])) if len(al)>2 else .95;yh=float(np.median([e['y1']-e['y0'] for e in al])) if len(al)>2 else 1.3
        w=min(max(w,.8),1.8);ya=min(max(ya,.1),1.2);yh=min(max(yh,1.),2.2)
        fil=[(q,lin(q-1)+ya,min(lin(q-1)+ya+yh,hm-.35)) for q in range(2,pl+1)];fil=[f for f in fil if f[2]-f[1]>=.8 and f[1]>=lo+.2];toda={}
        for x in nx:           # si la columna existe en buena parte de las plantas, existe en todas
            a,b=x-w/2,x+w/2;s_=[(not lib(a,b,y0,y1)) or visto(a-.2,b+.2,y0-.1,y1+.1)<=.4 or raro(a,b,y0,y1)[0]>=um for q,y0,y1 in fil];toda[x]=len(fil)>2 and np.mean(s_)>(.42 if so>.38 else .55)
        for q,y0,y1 in fil:
            for x in nx:
                a,b=x-w/2,x+w/2
                if a<.35 or b>L-.35 or not lib(a,b,y0,y1): continue
                vi=visto(a-.2,b+.2,y0-.1,y1+.1)>.4
                if prueba and not vi: continue
                if vi:
                    e_,dx=raro(a,b,y0,y1)
                    if e_<um and not toda[x]: continue             # la foto enseña pared lisa: se respeta
                    if abs(dx)<=.5 and a+dx>.35 and b+dx<L-.35 and lib(a+dx,b+dx,y0,y1): a+=dx;b+=dx
                V.append(dict(x0=a,x1=b,y0=y0,y1=y1,per=rng.choice([0,.3,.3,.6,1.]),col=es['per'],q=q))
    if lo<.1 and L>3.2 and not prueba:                # bajos: portales y locales donde la foto no llega
        nv=clase==1;an=5.2 if nv else 3.9;n=max(1,int(L/an));port=any(p['x1']-p['x0']<2 and p['y0']<.55 for p in Pu);qp=rng.randrange(n)
        for k in range(n):
            x=(k+.5)*L/n
            if visto(x-1.2,x+1.2,.3,2.6)>.5 and raro(x-1.,x+1.,.3,2.4)[0]<10: continue
            if plantas<=2 and not nv:
                if k==qp and not port and lib(x-.55,x+.55,0,2.2): Pu.append(dict(x0=x-.55,x1=x+.55,y0=0.,y1=2.2,col=np.array([40,36,34.])))
                elif lib(x-.55,x+.55,1.,2.2): V.append(dict(x0=x-.55,x1=x+.55,y0=1.,y1=2.2,per=rng.choice([0,.5,1.]),col=es['per'],q=1))
                continue
            w=1.5 if k==qp and not port else (3.6 if nv else rng.choice([2.3,2.7,3.0]));h=2.5 if w<2 else (3.6 if nv else 2.75)
            if w>L/n-.35: w=max(1.,L/n-.4)
            if lib(x-w/2,x+w/2,.0,h): Pu.append(dict(x0=x-w/2,x1=x+w/2,y0=0.,y1=min(h,hm-.4),col=np.array([60,60,60.])))
            elif lib(x-.5,x+.5,1.,2.1): V.append(dict(x0=x-.5,x1=x+.5,y0=1.,y1=2.1,per=1.,col=es['per'],q=1))
def levanta(z,a,q,n,lo,hh,r,lay,tint,seed,rng,calle,estilo,gr=(0.,0.),at=None,clase=0,plantas=3):
    """r: resultado de reconstruye.analiza (o None). hh: cotas de coronación por tramos"""
    m=Muro(z,a,q,n,lay,tint,seed);L=m.L;ns=len(hh)-1;hm=float(min(hh));m.at=at;m.lo=lo;m.hi=float(max(hh));suelo=(lambda x:float(np.interp(x/L,np.linspace(0,1,len(gr)),gr))) if lo<.1 else (lambda x:-99.);cla=(.62,.60,.56);hu=[]
    V=[];Pu=[];Te=[];To=[]
    if r is not None and r['cob']>=.3 and r['color'] is not None: V,Pu,Te,To=[list(r[k]) for k in('ventanas','puertas','terrazas','toldos')]
    elif calle and L>2.4:            # sin foto útil: ritmo de ventanas del propio edificio
        k=max(1,int(L/estilo['paso']));pl=max(1,int(round(hm/estilo['fh'])))
        for f in range(pl):
            if f==0 and lo<.1: continue
            y=estilo['f0']+(f+0)*estilo['fh'] if f else 0
            for c in range(k):
                x=(c+.5)*L/k;w=estilo['w']/2;yb=y+(estilo['y0'] if f else 1.0);yt=min(yb+estilo['h'],hm-.35)
                if yb>=lo+.1 and yt-yb>.6: V.append(dict(x0=x-w,x1=x+w,y0=yb,y1=yt,per=rng.choice([0,.3,.6,1.]),col=estilo['per'],q=f+1))
    if L>2.4 and (calle or r is not None and r['cob']>=.4 and hm-lo>2.6): completa(m,L,lo,hm,r,V,Pu,Te,To,estilo,rng,clase,plantas,not calle)
    if lo<.1 and calle and L>5 and r is not None and r['cob']<.45 and not any(p['y0']<.55 for p in Pu):
        lib=lambda x0,x1:all(min(x1,p['x1'])-max(x0,p['x0'])<-.2 for p in Pu)
        gran=[p for p in Pu if p['y0']<.55]
        if not gran:
            for t in range(12):
                x=rng.uniform(.8,L-2.2)
                if lib(x,x+1.4): Pu.append(dict(x0=x,x1=x+1.4,y0=0.,y1=2.35,col=np.array([40,36,34.])));break
    for p in Pu:
        w=p['x1']-p['x0'];sg=max(-2.,min(1.5,suelo((p['x0']+p['x1'])/2)))
        if p['y0']<.55 and p['y1']>1.9 and w>.75: hu.append((p['x0'],sg+.02,p['x1'],sg+max(2.1,min(p['y1'],3.)),'puerta',p))
        elif p['y1']-p['y0']>.5: y0=max(p['y0'],.75);hu.append((p['x0'],y0,p['x1'],max(p['y1'],y0+.7),'vent',dict(p,per=rng.choice([0,.5,1.]),q=1)))
    for v in V: hu.append((v['x0'],v['y0'],v['x1'],v['y1'],'vent',v))
    H=[]
    for h in hu:
        x0,y0,x1,y1=max(.12,h[0]),(h[1] if h[4]=='puerta' else max(lo+.12,h[1],suelo((h[0]+h[2])/2)+.35)),min(L-.12,h[2]),min(hm-.15,h[3])
        if x1-x0<.35 or y1-y0<.4 or any(min(x1,g[2])-max(x0,g[0])>-.06 and min(y1,g[3])-max(y0,g[1])>-.06 for g in H): continue
        H.append((x0,y0,x1,y1,h[4],h[5]))
    # pared con huecos, por franjas
    l0=min(lo,min(gr)-.3) if lo<.1 else lo
    ys=sorted({l0,lo,hm,*[h[1] for h in H],*[h[3] for h in H]})
    for y0,y1 in zip(ys[:-1],ys[1:]):
        if y1-y0<1e-3: continue
        ym=(y0+y1)/2;x=0.
        for h in sorted(h for h in ((g[0],g[2]) for g in H if g[1]<ym<g[3])):
            if h[0]-x>1e-3: m.pared(x,h[0],y0,y1)
            x=h[1]
        if L-x>1e-3: m.pared(x,L,y0,y1)
    for t in range(ns):
        if max(hh[t],hh[t+1])>hm+.02: m.pared(L*t/ns,L*(t+1)/ns,hm,hm,ya=hh[t],yb=hh[t+1])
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
            m.caja(x0-.1,x1+.1,y0-.12,y0-.02,0,.32,cla);m.pieza(3,x0-.1,x1+.1,y0,y0+1.0,.3,(.03,.03,.035));m.lado('balcon',x0-.1,y0,y0+1.0,0,.3,-1,(3.05,30.1),(.03,.03,.035));m.lado('balcon',x1+.1,y0,y0+1.0,0,.3,1,(3.05,30.1),(.03,.03,.035))
    for T in Te:
        x0,x1,y0,dep=max(0,T['x0']),min(L,T['x1']),max(lo+.3,T['y0']),T['dep'];y1=min(hm-.05,T['y1'])
        if x1-x0<1. or y1-y0<1.6: continue
        m.caja(x0,x1,y0-.17,y0,0,dep,cla);cp=rgbl(np.clip(T['col'],25,235));sol=T['var']<30 or T['cer']
        m.pieza(1,x0+.35,x1-.35,y0+.03,min(y0+2.15,y1-.2),.012,estilo['marco'],rng.random())
        if T['cer']:
            m.caja(x0,x1,y0,y0+.95,dep-.08,dep,cp);k=max(1,round((x1-x0)/1.3))
            for c in range(k): m.pieza(1,x0+(x1-x0)*c/k,x0+(x1-x0)*(c+1)/k,y0+.95,y1-.17,dep-.02,(.7,.7,.68),rng.random())
            for x,sg in((x0,-1),(x1,1)): m.lado('balcon',x,y0,y0+.95,0,dep,sg,(.5,100.),cp);m.lado('balcon',x,y0+.95,y1-.17,0,dep,sg,(1.05+.9*rng.random(),math.floor(dep*100)+min(.99,(y1-y0-1.1)/10)),(.7,.7,.68))
            m.plano('balcon',x0,x1,y1-.15,0,dep,1,(.5,100.),cla)
        elif sol: m.caja(x0,x1,y0,y0+.98,dep-.1,dep,cp);m.lado('balcon',x0,y0,y0+.98,0,dep,-1,(.5,100.),cp);m.lado('balcon',x1,y0,y0+.98,0,dep,1,(.5,100.),cp)
        else:
            m.pieza(3,x0,x1,y0,y0+1.02,dep-.03,(.05,.05,.055));u=(3.05,math.floor(dep*100)+.102);m.lado('balcon',x0,y0,y0+1.02,0,dep-.03,-1,u,(.05,.05,.055));m.lado('balcon',x1,y0,y0+1.02,0,dep-.03,1,u,(.05,.05,.055))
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
    for t in range(ns if L>1.4 else 0):
        A,B=L*t/ns,L*(t+1)/ns;ha,hb=hh[t],hh[t+1];al=min(al,.12+L*.05);P=[m.p(A,ha-.16,al),m.p(A,ha+.03,al),m.p(B,hb+.03,al),m.p(B,hb-.16,al)];N=(m.n[0],0,-m.n[1]);uv=[(0,0),(0,1),(1,1),(1,0)];cc=estilo['cornisa']
        m.cara('pieza',P,N,uv,(.5,100.),cc);m.cara('pieza',[m.p(A,ha+.03,al),m.p(A,ha+.03,-.25),m.p(B,hb+.03,-.25),m.p(B,hb+.03,al)],(0,1,0),uv,(.5,100.),cc);m.cara('pieza',[m.p(A,ha-.16,0),m.p(A,ha-.16,al),m.p(B,hb-.16,al),m.p(B,hb-.16,0)],(0,-1,0),uv,(.5,100.),cc)
    if lo<.1 and calle and (r is None or r['cob']<.3):
        x=0.;tr=[]
        for g in sorted([(h[0],h[2]) for h in H if h[1]<suelo((h[0]+h[2])/2)+.8]):
            if g[0]-x>.05: tr.append((x,g[0]))
            x=g[1]
        if L-x>.05: tr.append((x,L))
        for a0,b0 in tr:
            k=max(1,int((b0-a0)/6)+1)
            for c in range(k): x0,x1=a0+(b0-a0)*c/k,a0+(b0-a0)*(c+1)/k;m.caja(x0,x1,l0,suelo((x0+x1)/2)+.75,0,.035,(.30,.29,.28),bajo=False)
def bajos(C,h,x0,z0,T,libre):
    """jardineras, muretes y setos: volúmenes bajos de la malla -> [(contorno, alto, verde, color)]"""
    n=h.shape[0];e=T/n;m=((h>.3)&(h<1.75)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);out=[]
    for c in cs:
        ar=cv2.contourArea(c)*e*e
        if ar<1.3 or ar>900: continue
        p=cv2.approxPolyDP(c,2.2,True)[:,0]
        if len(p)<3: continue
        k=np.zeros_like(m);cv2.drawContours(k,[c],-1,1,-1);k=k>0;px=C[k][:,:3].astype(float);col=np.median(px,0)
        if col.max()-col.min()>58 and not 2*col[1]-col[0]-col[2]>12: continue      # un coche de color, no un murete
        al=float(np.percentile(np.clip(h[k],0,3),60));P=[((x+.5)*e+x0,(y+.5)*e+z0) for x,y in p]
        if not libre(P): continue
        out.append((P,max(.35,min(1.6,al)),2*col[1]-col[0]-col[2]>12,col))
    return out
