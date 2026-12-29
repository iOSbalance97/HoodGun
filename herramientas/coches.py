"""Coches de diseño propio: carrocería curva por secciones y un atlas pintado (faros, lunas, juntas, matrículas, rotulación). Uso: coches.py <modelos> <texturas>"""
import sys,math,numpy as np,cv2
from scipy.interpolate import PchipInterpolator as Pc
from PIL import Image,ImageDraw,ImageFont
from glb import escribir,normales
OM,OT=sys.argv[1],sys.argv[2];S=2;PX=2048;FT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def suave(l): a=np.array(l,float);return Pc(a[:,0],a[:,1])
class Coche:
    def __init__(s,**k):
        s.__dict__.update(dict(suelo=.20,rr=.335,at=.23,mat_="",tech=False,aleron=False,barras=False,negro=False,furgo=False,anc_t=1.05),**k);L,W=s.L,s.W;s.kf=s.__dict__.get('kf',.30);s.kt=s.__dict__.get('kt',.24)
        s.T=suave(s.techo);s.C=suave(s.cint);s.b=lambda x:s.suelo+.07*(max(0,1-x/.55)**2+max(0,1-(L-x)/.6)**2)
    def an(s,x):
        L,W=s.L,s.W;a=max(0,1-x/1.15);b=max(0,1-(L-x)/1.0);w=W/2*(1-.105*a**2.1-.075*b**2.1)
        for c in(s.xd,s.xt): w+=.022*math.exp(-((x-c)/.42)**4)
        return w-.022
    def g(s,x): return max(.012,float(s.T(x))-float(s.C(x))-s.corona(x))
    def corona(s,x): q=float(s.T(x))-float(s.C(x));return min(.085,max(.02,q*.75)) if q<.2 else .085+.0*q
    def zr(s,x): return s.an(x)*.945-max(0,s.g(x)-.05)*s.__dict__.get('tumba',.36)
    def fin(s,x):
        L=s.L;e=1.
        def se(u,k,p): return (1-max(0,1-u/k)**p)**(1/p) if u<k else 1.
        return se(x,s.kf,2.5),se(L-x,s.kt,2.7)
    def punto(s,x,k,parte):           # parte: 0 costado 1 cristalera 2 techo; devuelve (x,y,z)
        L=s.L;C=float(s.C(x));T=float(s.T(x));w=s.an(x);gg=s.g(x);b=s.b(x)
        if parte==0:
            y=b+(C-b)*k;z=w*float(PF(k))
            for c in(s.xd,s.xt):
                d=abs(x-c);R=s.rr+.062
                if d<R: ya=s.rr+math.sqrt(R*R-d*d);y=max(y,ya+(C-ya)*k) if y<ya+(C-ya)*k else y
                q=math.hypot(x-c,y-s.rr);z+=.020*math.exp(-((q-R)/.05)**2)
        elif parte==1: zr=s.zr(x);y=C+gg*(k**.96);z=w*.945+(zr-w*.945)*k**1.15
        else: zr=s.zr(x);a=k*math.pi/2;z=zr*math.cos(a)**.8 if k<1 else 0.;y=C+gg+(T-C-gg)*(1-(z/zr)**2.6)
        e,f=s.fin(x);yc=.56;q=min(e,f);y=yc+(y-yc)*(.60+.40*q);z*=(.80+.20*q) if e<1 else (.86+.14*q)
        v=0.
        if parte: 
            u=1-(z/max(.3,s.an(x)))**2
            if s.x0<x<s.x1+.05: v=-.13*u*math.sin(min(1,max(0,(x-s.x0+.25)/(s.x1-s.x0+.25)))*math.pi)**.6
            if s.x2<x<s.x3+.05: v=.07*u*math.sin(min(1,max(0,(x-s.x2)/(s.x3-s.x2+.2)))*math.pi)**.6
        if e<1: v+=.16*(z/(s.W/2))**2*(1-x/s.kf)
        if f<1: v-=.09*(z/(s.W/2))**2*(1-(L-x)/s.kt)
        return (x+v,y,z)
PF=suave([(0,.915),(.08,.955),(.22,.985),(.45,1.),(.66,.998),(.76,.985),(.80,.978),(.90,.965),(1,.945)])
N0,N1,N2=11,7,8
def malla(s):
    L=s.L;xs={0,.006,.02,.045,.085,.14,.21,.3,.42,.56,L,L-.006,L-.02,L-.05,L-.095,L-.16,L-.25,L-.36,L-.5}
    for c in(s.xd,s.xt):
        R=s.rr+.062;xs|={c+R*math.cos(a) for a in np.linspace(0,math.pi,11)}|{c+R+.05,c-R-.05}
    xs|=set(np.linspace(s.x0-.03,s.x1+.03,7))|set(np.linspace(s.x2-.03,s.x3+.03,6))|set(np.linspace(s.x1,s.x2,6))|set(np.linspace(.56,s.x0,4))
    xs=sorted(x for x in xs if 0<=x<=L);o=[xs[0]]
    for x in xs[1:]:
        if x-o[-1]>.005: o.append(x)
    xs=o;G=[]
    for x in xs:
        m=[s.punto(x,k,0) for k in np.linspace(0,1,N0)]+[s.punto(x,k,1) for k in np.linspace(0,1,N1)[1:]]+[s.punto(x,k,2) for k in np.linspace(0,1,N2)[1:]];G.append([(a,b,c) for a,b,c in m]+[(a,b,-c) for a,b,c in m[:-1][::-1]])
    G=np.array(G);n,m=G.shape[:2];P=[G.reshape(-1,3)];F=[]
    for i in range(n-1):
        for j in range(m-1): a,b,c,d=i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1;F+=[(a,b,c),(a,c,d)]
    nv=n*m
    for i,sg in((0,1),(n-1,-1)):         # tapas delantera y trasera
        q=G[i];c=q.mean(0);r1=c+(q-c)*.5;P+=[r1,c[None]];o=nv;nv+=m+1
        for j in range(m):
            k=(j+1)%m;a,b=i*m+j,i*m+k;t=[(a,b,o+k),(a,o+k,o+j),(o+j,o+k,o+m)];F+=t if sg>0 else [x[::-1] for x in t]
    return np.concatenate(P),np.array(F),G
# ---------------------------------------------------------------- atlas: costado arriba, planta en medio, frente y trasera abajo
class Lienzo:
    """tres capas: color, pintura (máscara) y material (rugosidad, metal, luz)"""
    def __init__(s,c):
        s.c=c;s.k=PX/ (c.L+.06);s.kf=min(PX*.5/(c.W+.1),PX*.29/(c.H+.02));s.h=int((c.H+.02)*s.k);s.h2=int((c.W+.06)*s.k)
        tot=s.h+s.h2+(c.H+.02)*s.kf;e=min(1.,PX/tot);s.k*=e;s.kf*=e;s.h=int((c.H+.02)*s.k);s.h2=int((c.W+.06)*s.k)
        s.co=np.full((PX,PX,3),255,np.uint8);s.pi=np.full((PX,PX),255,np.uint8);s.ma=np.zeros((PX,PX,3),np.uint8);s.ma[:]=(70,40,0)
    def uv(s,v,x,y,z):       # metros -> píxel
        c=s.c
        if v=='l': return (x+.03)*s.k,(c.H-y+.01)*s.k
        if v=='p': return (x+.03)*s.k,s.h+(c.W/2+.03-z)*s.k
        y0=s.h+s.h2
        if v=='f': return (c.W/2+.04-z)*s.kf,y0+(c.H-y+.01)*s.kf
        return PX*.5+(z+c.W/2+.04)*s.kf,y0+(c.H-y+.01)*s.kf
    def poli(s,v,pts,col,mat=None,pint=0,al=1.):
        """pts en metros: costado (x,y), planta (x,z), frente (z,y)"""
        q=np.array([s.uv(v,*( (a,b,0) if v=='l' else (a,0,b) if v=='p' else (0,b,a))) for a,b in pts]);p=np.int32(np.round(q*16))
        for im,w in((s.co,col),(s.pi,pint),(s.ma,mat)):
            if w is None: continue
            if al<1: t=im.copy();cv2.fillPoly(t,[p],w,cv2.LINE_AA,4);cv2.addWeighted(t,al,im,1-al,0,im)
            else: cv2.fillPoly(im,[p],w,cv2.LINE_AA,4)
    def linea(s,v,pts,col,an=.008,mat=None,pint=None,cer=False):
        q=np.array([s.uv(v,*( (a,b,0) if v=='l' else (a,0,b) if v=='p' else (0,b,a))) for a,b in pts]);p=np.int32(np.round(q*16));t=max(1,int(round(an*(s.k if v in'lp' else s.kf))))
        for im,w in((s.co,col),(s.pi,pint),(s.ma,mat)):
            if w is not None: cv2.polylines(im,[p],cer,w,t,cv2.LINE_AA,4)
    def circ(s,v,a,b,r,col,mat=None,pint=0,ry=None):
        t=np.linspace(0,2*math.pi,28,endpoint=False);s.poli(v,[(a+r*math.cos(q),b+(ry or r)*math.sin(q)) for q in t],col,mat,pint)
    def texto(s,v,a,b,t,alto,col,esp=False,gi=0,mat=None,mask=0):
        k=s.k if v in'lp' else s.kf;f=ImageFont.truetype(FT,max(6,int(alto*k*1.35)));w,h=f.getbbox(t)[2:];im=Image.new('L',(w+8,h+8),0);ImageDraw.Draw(im).text((4,2),t,font=f,fill=255);m=np.array(im)
        if esp: m=m[:,::-1]
        if gi: m=np.rot90(m,gi)
        x,y=s.uv(v,*((a,b,0) if v=='l' else (a,0,b) if v=='p' else (0,b,a)));x=int(x-m.shape[1]/2);y=int(y-m.shape[0]/2);z=(slice(max(0,y),y+m.shape[0]),slice(max(0,x),x+m.shape[1]));m=m[:s.co[z].shape[0],:s.co[z].shape[1]];q=m[...,None]/255.
        s.co[z]=(s.co[z]*(1-q)+np.array(col)*q).astype(np.uint8);s.pi[z]=(s.pi[z]*(1-m/255.)+mask*(m/255.)).astype(np.uint8)
# materiales (rugosidad, metal, luz)   luz: 85 faro, 170 piloto, 255 intermitente
VID=(8,0,0);NEG=(150,0,0);BRI=(45,60,0);CRO=(35,250,0);FAR=(20,120,85);PIL=(25,0,170);INT=(30,0,255);MAT=(190,0,0)
JU=(26,26,28)
def pinta(s,liv=''):
    z=Lienzo(s);L,W,H=s.L,s.W,s.H;C=lambda x:float(s.C(x));T=lambda x:float(s.T(x));esp=lambda l:[(-a,b) for a,b in l];X=lambda a,b,n:np.linspace(a,b,n)
    # sombreado suave: bajos más oscuros
    y0=z.uv('l',0,.62,0)[1];y1=z.uv('l',0,.18,0)[1];g=np.clip((np.arange(PX)-y0)/(y1-y0),0,1)[:z.h];z.co[:z.h]=(z.co[:z.h]*(1-.38*g[:,None,None]**1.5)).astype(np.uint8)
    # rotulación
    if liv=='taxi':
        z.poli('l',[(1.75,s.b(2)+.05),(1.98,s.b(2)+.05),(2.75,C(2.7)-.02),(2.52,C(2.5)-.02)],(190,22,26),(60,30,0));z.texto('l',L*.36,C(L*.4)-.16,'TAXI',.10,(30,30,34));z.texto('l',L*.60,C(L*.6)-.16,'28031',.075,(30,30,34))
    if liv=='policia':
        a=.36;AZ=(22,58,150);z.poli('l',[(.0,.50),(L,.50),(L,.83),(.0,.74)],AZ,(60,30,0))
        for i in range(int(L/.2)+1):
            x=i*.2
            if i%2==0: z.poli('l',[(x,.745+.09*x/L),(x+.2,.745+.09*x/L),(x+.2,.80+.09*x/L),(x,.80+.09*x/L)],(240,214,30),(60,0,0))
        z.texto('l',(s.x1+s.x2)/2-.05,.655,'POLICÍA',.15,(250,250,250));z.texto('p',s.x0*.55,0,'POLICÍA',.16,(22,58,150),gi=3);z.texto('p',(s.x1+s.x2)/2+.2,0,'V-31',.26,(22,58,150),gi=3)
    # taloneras y paragolpes bajos
    ta=.10 if not s.tech else .17
    z.poli('l',[(0,s.b(0))]+[(x,s.b(x)-.02) for x in X(0,L,12)]+[(x,s.b(x)+ta-.0) for x in X(L,0,12)],(24,24,26),NEG)
    if s.barras or s.tech:                                        # aletas de plástico del todocamino
        for c in(s.xd,s.xt): R=s.rr+.062;t=X(-.1,math.pi+.1,24);z.poli('l',[(c+(R+.075)*math.cos(q),s.rr+(R+.075)*math.sin(q)) for q in t]+[(c+(R-.05)*math.cos(q),s.rr+(R-.05)*math.sin(q)) for q in t[::-1]],(30,30,32),MAT)
    # lunas laterales
    xs=[x for x in X(s.x0,s.x3,90) if s.g(x)>.12];lo=[(x,C(x)+.028) for x in xs];up=[(x,C(x)+s.g(x)*.90) for x in xs];xa,xb=xs[0]+.13,xs[-1]-(.17 if s.x3-s.x2>.5 else .10)
    lo=[p for p in lo if xa<p[0]<xb];up=[p for p in up if xa+.10<p[0]<xb-.04];cont=lo+up[::-1]
    if s.furgo: cor=s.x1+.72;cont=[p for p in cont if p[0]<cor]
    z.linea('l',cont,(16,16,18) if s.negro or s.tech else (200,202,205),.026,NEG if s.negro or s.tech else CRO,0,True);z.poli('l',cont,(15,19,23),VID)
    # siluetas de asientos tras el cristal
    for x in((s.x1+.35),(s.x1+1.18)):
        if x<cont[0][0]+ (2.4 if not s.furgo else 1.0) and x+.3<xb: b=C(x)+.03;z.poli('l',[(x,b),(x+.42,b),(x+.40,b+.17),(x+.34,b+.20),(x+.33,b+.31),(x+.16,b+.31),(x+.14,b+.19),(x+.05,b+.15)],(30,33,37),VID)
    pil=s.x1+s.__dict__.get('pil',.86)
    if not s.furgo: z.poli('l',[(pil-.045,C(pil)+.02),(pil+.045,C(pil)+.02),(pil+.02,C(pil)+s.g(pil)*.93),(pil-.055,C(pil)+s.g(pil)*.93)],(14,14,16),BRI)
    z.linea('l',[(xa+.30,C(xa+.3)+.03),(xa+.30,C(xa+.3)+s.g(xa+.3)*.9)],(20,20,22),.014,NEG,0) if not s.furgo else None
    # juntas de puertas, aletas, capó
    J=lambda v,p,a=.007:z.linea(v,p,JU,a)
    pf=s.xd+s.rr+.16;bj=s.b(2)+ta+.03;J('l',[(pf+.10,C(pf)+.03),(pf+.02,C(pf)-.20),(pf,.45),(pf+.03,bj),(pil-.02,bj),(pil,.5),(pil+.01,C(pil)+.02)])
    if s.__dict__.get('puertas',5)>3:
        pt=s.xt-s.rr-.02;J('l',[(pil+.01,bj),(pt-.16,bj),(pt-.10,.52),(pt+.13,s.rr*2+.18),(pt+.30,C(pt)-.02),(pt+.34,C(pt)+.03)])
    J('l',[(.0,C(.3)-.05),(.34,C(.3)-.045),(pf-.02,C(pf)-.015)],.006);J('l',[(s.xd-s.rr-.1,.42),(s.xd-s.rr-.16,C(.3)-.06)],.006);J('l',[(s.xt+s.rr+.1,.44),(s.xt+s.rr+.2,C(L-.4)-.10)],.006)
    z.linea('l',[(.75,C(.75)-.115),(pil,C(pil)-.125),(L-.35,C(L-.35)-.10)],(205,205,208),.012);z.linea('l',[(.75,C(.75)-.128),(pil,C(pil)-.140),(L-.35,C(L-.35)-.115)],(168,168,172),.012)
    z.linea('l',[(pf+.12,.40),(s.xt-s.rr-.25,.43)],(188,188,192),.018)
    for x in([pil-.20]+([min(s.xt-.02,pil+.78)] if s.__dict__.get('puertas',5)>3 else [])): y=C(x)-.075;z.poli('l',[(x-.09,y-.018),(x+.09,y-.014),(x+.09,y+.012),(x-.09,y+.010)],(70,70,74),BRI);z.linea('l',[(x-.085,y+.004),(x+.085,y+.006)],(225,225,228),.012,CRO,0 if s.negro else 255)
    z.linea('l',[(s.xt+.02+.075*math.cos(q),C(s.xt)-.17+.075*math.sin(q)) for q in X(0,2*math.pi,24)],(60,60,63),.006)       # tapa de combustible
    z.poli('l',[(s.xd-.02+.35,C(1)-.23),(s.xd+.45,C(1)-.225),(s.xd+.45,C(1)-.205),(s.xd+.33,C(1)-.21)],(235,120,20),INT)
    # planta: capó, parabrisas, techo, luneta
    lun=lambda xa_,xb_,m,n=24:[(s.punto(x,0.,2)[0],-(s.zr(x)-m)) for x in X(xa_,xb_,n)]+[(s.punto(x,k,2)[0],0) for x,k in((xb_,1.),)][:0]
    def cristal(xa_,xb_,m):
        a=[(s.punto(x,.0,2)[0],s.zr(x)*(s.fin(x)[0])-m) for x in X(xa_,xb_,16)];t=X(0,1,14);fin_=[(s.punto(xb_,k,2)[0],s.punto(xb_,k,2)[2]*(1-m/s.zr(xb_))) for k in t];ini=[(s.punto(xa_,k,2)[0],s.punto(xa_,k,2)[2]*(1-m/s.zr(xa_))) for k in t]
        med=ini[::-1]+a+fin_;return med+[(x,-q) for x,q in med[::-1]]
    if s.negro or s.tech: q=cristal(s.x1+.02,s.x2-.02,.03);z.poli('p',q,(13,13,15),(25,0,0))
    if s.x0>.6:
        z.poli('p',cristal(s.x0-.02,s.x0+.10,.03),(20,20,22),NEG);q=cristal(s.x0+.05,s.x1-.035,.045);z.poli('p',q,(15,19,23),VID);z.linea('p',q,(8,8,9),.022,NEG,0,True)
        z.linea('p',[(s.x0-.02,.42),(s.x0+.10,-.10)],(14,14,15),.014,NEG,0);z.linea('p',[(s.x0-.02,-.12),(s.x0+.11,-.55)],(14,14,15),.014,NEG,0)
        J('p',[(.20,-W*.36),(.55,-W*.41),(s.x0-.06,-W*.445),(s.x0-.02,-W*.40)]);J('p',[(.20,W*.36),(.55,W*.41),(s.x0-.06,W*.445),(s.x0-.02,W*.40)])
        for sg in(1,-1): z.linea('p',[(.3,sg*W*.16),(.8,sg*W*.22),(s.x0-.1,sg*W*.27)],(196,196,200),.02)
    if not s.furgo: q=cristal(s.x2+.04,s.x3-.05,.06);z.poli('p',q,(15,18,21),VID);z.linea('p',q,(8,8,9),.02,NEG,0,True)
    if L-s.x3>.35: J('p',[(s.x3+.02,-W*.38),(L-.10,-W*.40)]);J('p',[(s.x3+.02,W*.38),(L-.10,W*.40)])
    for v,b_ in(('f',s.b(0)),('t',s.b(L))): z.poli(v,[(-W/2,b_-.05),(W/2,b_-.05),(W/2,b_+.075),(-W/2,b_+.075)],(24,24,26),NEG)
    # frente
    e=s.fr;yh=e['y'];f=lambda l,*a,**k:(z.poli('f',l,*a,**k),z.poli('f',esp(l),*a,**k));fl=lambda l,*a,**k:(z.linea('f',l,*a,**k),z.linea('f',esp(l),*a,**k));w=W/2
    q=e['toma'];z.poli('f',[(-w*q[0],s.b(0)+.03),(w*q[0],s.b(0)+.03),(w*(q[0]+.05),q[1]),(-w*(q[0]+.05),q[1])],(17,17,19),NEG)
    for y in np.arange(s.b(0)+.06,q[1]-.01,.045): z.linea('f',[(-w*q[0],y),(w*q[0],y)],(38,38,41),.010,NEG)
    a,y_0,y_1=e['parr'];P_=[(-w*a,y_1),(-w*a*.86,y_0),(w*a*.86,y_0),(w*a,y_1)];z.poli('f',P_,(13,13,15),BRI)
    for i,y in enumerate(np.arange(y_0+.018,y_1-.005,.032)): z.linea('f',[(-w*a*.92,y),(w*a*.92,y)],(62,62,66) if not s.negro else (30,30,33),.011,CRO if not s.negro else BRI)
    if not s.negro: z.linea('f',P_,(205,207,210),.014,CRO,0,True)
    z.circ('f',0,(y_0+y_1)/2,.048,(200,202,206),CRO);z.circ('f',0,(y_0+y_1)/2,.034,(150,28,20),BRI)
    fa=e['faro'];f(fa,(22,24,27),VID);fl(fa,(12,12,13),.012,NEG,0,True)
    cx=sum(p[0] for p in fa)/len(fa);cy=sum(p[1] for p in fa)/len(fa);r=e.get('r',.045)
    for d in((-.07,0),(.055,.004)): 
        for sg in(1,-1): z.circ('f',sg*(cx+d[0]),cy+d[1],r,(120,126,132),CRO);z.circ('f',sg*(cx+d[0]),cy+d[1],r*.72,(238,242,246),FAR)
    fl(e['led'],(248,250,252),.018,FAR,0);nie=e.get('nie')
    if nie: f([(w*nie-.075,s.b(0)+.10),(w*nie+.075,s.b(0)+.12),(w*nie+.06,s.b(0)+.20),(w*nie-.075,s.b(0)+.18)],(16,16,18),NEG);[z.circ('f',sg*w*nie,s.b(0)+.15,.034,(225,228,232),FAR) for sg in(1,-1)]
    J('f',[(-w*.86,yh),(-w*.4,yh+.03),(0,yh+.036),(w*.4,yh+.03),(w*.86,yh)]);yp=e['mat'];M_=lambda v,y:(z.poli(v,[(-.262,y-.058),(.262,y-.058),(.262,y+.058),(-.262,y+.058)],(236,238,238),(90,0,0)),z.poli(v,[(-.262,y-.058),(-.222,y-.058),(-.222,y+.058),(-.262,y+.058)],(24,60,160),(90,0,0)),z.texto(v,.02,y,s.matri,.062,(18,18,20)))
    M_('f',yp)
    # faro que dobla al costado y piloto trasero
    ys=[p[1] for p in fa];z.poli('l',[(0,min(ys)+.005),(.20,min(ys)+.03),(.36,max(ys)-.03),(.30,max(ys)+.004),(0,max(ys)-.012)],(30,33,37),VID);z.linea('l',[(.02,cy),(.25,cy+.03)],(245,248,250),.016,FAR,0)
    e=s.tr;pi=e['pil'];f=lambda l,*a,**k:(z.poli('t',l,*a,**k),z.poli('t',esp(l),*a,**k));fl=lambda l,*a,**k:(z.linea('t',l,*a,**k),z.linea('t',esp(l),*a,**k))
    J('t',[(-w*.74,e['b0']),(-w*.72,e['b1']),(w*.72,e['b1']),(w*.74,e['b0'])],.008);J('t',[(-w,e['b0']-.02),(w,e['b0']-.02)],.007)
    if e.get('banda'): z.poli('t',[(-w*.98,e['banda'][0]),(w*.98,e['banda'][0]),(w*.98,e['banda'][1]),(-w*.98,e['banda'][1])],(18,18,20),BRI)
    f(pi,(120,8,12),PIL);fl(pi,(14,14,15),.012,NEG,0,True);cx=sum(p[0] for p in pi)/len(pi);cy=sum(p[1] for p in pi)/len(pi);xm=min(p[0] for p in pi);xM=max(p[0] for p in pi);ym=min(p[1] for p in pi);yM=max(p[1] for p in pi)
    fl([(xm+.04,ym+.03),(xM-.03,ym+.035),(xM-.03,yM-.035),(xm+.05,yM-.03)],(255,46,40),.020,PIL,0);f([(cx-.03,ym+.045),(cx+.05,ym+.045),(cx+.05,ym+.045+(yM-ym)*.22),(cx-.03,ym+.045+(yM-ym)*.22)],(240,240,240),VID);f([(xM-.075,cy-.0),(xM-.042,cy),(xM-.042,yM-.05),(xM-.075,yM-.05)],(240,130,20),INT)
    z.poli('l',[(L,ym+.004),(L-.16,ym+.03),(L-.27,yM-.03),(L-.22,yM),(L,yM-.004)],(120,8,12),PIL);M_('t',e['mat']);z.circ('t',0,e['mat']+.15,.04,(200,202,206),CRO)
    d=e['dif'];z.poli('t',[(-w*.80,s.b(L)-.01),(w*.80,s.b(L)-.01),(w*.72,d),(-w*.72,d)],(20,20,22),NEG)
    for x in X(-w*.4,w*.4,5): z.linea('t',[(x,s.b(L)),(x*.94,d-.01)],(44,44,47),.014,NEG)
    f([(w*.70,d+.03),(w*.93,d+.035),(w*.93,d+.06),(w*.70,d+.055)],(170,14,14),(60,0,0))
    if e.get('luna'): q=e['luna'];z.poli('t',q,(15,18,21),VID);z.linea('t',q,(8,8,9),.02,NEG,0,True)
    if liv=='policia': z.texto('t',0,e['b0']-.10,'POLICÍA',.085,(22,58,150))
    if s.furgo: J('t',[(0,s.b(L)+.1),(0,H-.12)],.012);J('l',[(s.x1+.80,.45),(s.x1+.80,H-.2),(L-.9,H-.2),(L-.9,.75)],.008)
    return z
# ---------------------------------------------------------------- piezas sueltas con código de región (como antes): 1 vidrio 2 negro 3 cromo 6 goma 7 llanta 0 pintura
class Piezas:
    def __init__(s): s.p=[];s.f=[];s.r=[]
    def reja(s,g,rg,cer=False):
        g=np.asarray(g,float);n,m=g.shape[:2];o=sum(len(q) for q in s.p);s.p.append(g.reshape(-1,3))
        for i in range(n-1):
            for j in range(m-1): a,b,c,d=o+i*m+j,o+(i+1)*m+j,o+(i+1)*m+j+1,o+i*m+j+1;s.f+=[(a,b,c),(a,c,d)];s.r+=[rg,rg]
    def elip(s,c,r,rg,n=8,m=10):
        s.reja([[(c[0]+r[0]*math.cos(a)*math.sin(b),c[1]+r[1]*math.cos(b),c[2]+r[2]*math.sin(a)*math.sin(b)) for a in np.linspace(0,2*math.pi,m)] for b in np.linspace(0,math.pi,n)],rg)
    def tubo(s,a,b,r,rg,n=10):
        a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0));u/=np.linalg.norm(u);v=np.cross(d,u);t=np.linspace(0,2*math.pi,n);s.reja([[tuple(q+r*(u*math.cos(k)+v*math.sin(k))) for k in t] for q in(a,b)],rg);s.reja([[tuple(b+r*f*(u*math.cos(k)+v*math.sin(k))) for k in t] for f in(1,.02)],2)
    def caja(s,c,d,rg,inc=0.):
        x,y,z=np.array(d)/2;V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];V=[(a*math.cos(inc)-b*math.sin(inc)+c[0],a*math.sin(inc)+b*math.cos(inc)+c[1],e+c[2]) for a,b,e in V]
        for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)): s.reja([[V[q[0]],V[q[3]]],[V[q[1]],V[q[2]]]],rg)
def rueda(rr,an,sty,fino):
    P=Piezas();n=26 if fino else 16;a=np.linspace(0,2*math.pi,n+1);llr=rr*.70
    pf=[(llr*.97,an*.55,3),(llr*1.02,an*.93,6),(rr*.90,an*1.0,6),(rr*.985,an*.80,6),(rr,an*.3,6),(rr,-an*.3,6),(rr*.985,-an*.8,6),(rr*.86,-an,6),(rr*.3,-an,2)]
    for (r1,z1,g),(r2,z2,_) in zip(pf[:-1],pf[1:]): P.reja([[(r_*math.cos(k),r_*math.sin(k),z_) for r_,z_ in((r1,z1),(r2,z2))] for k in a],g)
    P.reja([[(u*math.cos(k),u*math.sin(k),an*.05) for u in(.02,llr*.97)] for k in a],2);P.reja([[(u*math.cos(k),u*math.sin(k),z_) for u,z_ in((llr*.97,an*.05),(llr*.97,an*.55))] for k in a],7)
    P.reja([[(u*math.cos(k),u*math.sin(k),an*.18) for u in(.05,llr*.70)] for k in a],3)           # disco
    q={'multi':10,'cinco':5,'doble':14,'chapa':8}[sty]
    for i in range(q):
        k=i*2*math.pi/q+((i%2)*.14 if sty=='doble' else 0);d=.13 if sty=='cinco' else (.05 if sty!='chapa' else .11);S_=[]
        for u,z_,g in((.035,an*.62,1.),(llr*.45,an*.70,1.),(llr*.97,an*.60,.95 if sty!='cinco' else .8)):
            S_.append([(u*math.cos(k)-v*math.sin(k),u*math.sin(k)+v*math.cos(k),z_-e) for v,e in((-d*.5*g*1.25,an*.35),(-d*.5*g,0),(d*.5*g,0),(d*.5*g*1.25,an*.35))])
        P.reja(np.array(S_)[::-1],7)
    P.reja([[(u*math.cos(k),u*math.sin(k),z_) for u,z_ in((.001,an*.80),(rr*.13,an*.78),(rr*.16,an*.55))] for k in a[::2]],3);return P
def extras(s):
    P=Piezas();L,W=s.L,s.W;w=W/2
    for c in(s.xd,s.xt):
        R=s.rr+.055;t=np.linspace(-.25,math.pi+.25,14)
        for sg in(1,-1):
            P.reja([[(c+R*math.cos(k),s.rr+R*math.sin(k),sg*q) for q in(w-.03,w-.32)] for k in t],2);P.reja([[(c+R*u*math.cos(k),s.rr+R*u*math.sin(k),sg*(w-.32)) for u in(1,.0)] for k in t],2)
    P.reja([[(x,s.b(x)+.025,z) for z in(-w*.93,w*.93)] for x in(.12,L-.12)],2)
    for sg in(1,-1):
        x=s.x0+(s.x1-s.x0)*.50+.05;y=float(s.C(x))+.085;P.elip((x,y,sg*(w+.075)),(.075,.062,.105),2 if s.negro else 0);P.reja([[(x+.068,y+b,sg*(w+.075)+a) for a in(-.085,.085)] for b in(-.045,.045)],1);P.caja((x,y-.05,sg*(w-.03)),(.05,.03,.16),2)
        for z in s.esc: P.tubo((L-.30,s.b(L)+.045,sg*w*z),(L+.012-.02*abs(z),s.b(L)+.05,sg*w*z),.040,3,12)
    if s.barras:
        for sg in(1,-1): x0,x1=s.x1+.15,s.x2-.1;zz=sg*(s.zr((x0+x1)/2)-.06);P.tubo((x0,s.H-.012,zz),(x1,s.H-.022,zz),.018,3,6);[P.caja((x,s.H-.04,zz),(.06,.06,.03),2) for x in(x0+.05,x1-.05)]
    if s.aleron:
        y=float(s.C(L-.2))+.26;P.caja((L-.17,y,0),(.26,.022,W*.86),2,-.10);[P.caja((L-.17,y-.0,sg*W*.43),(.30,.13,.018),0) for sg in(1,-1)];[P.caja((L-.22,y-.13,sg*W*.28),(.10,.25,.022),2,.25) for sg in(1,-1)]
        for sg in(1,-1): P.caja((L*.5,s.suelo-.0,sg*(w-.035)),(1.75,.035,.10),2);P.caja((s.xd+.62,.62,sg*(w-.012)),(.16,.05,.02),2)
        P.caja((.10,s.b(0)-.015,0),(.30,.022,W*.80),2)
    elif not s.furgo: P.elip((s.x2-.05,s.H+.03,0),(.09,.045,.022),2,5,6)
    return P
def une(nom,s,z,liv):
    Pb,Fb,G=malla(s);nb=normales(Pb,Fb);fn=np.cross(Pb[Fb[:,1]]-Pb[Fb[:,0]],Pb[Fb[:,2]]-Pb[Fb[:,0]]);c=Pb[Fb].mean(1)
    if (fn*(c-np.array([s.L/2,.6,0]))).sum()<0: Fb=Fb[:,::-1];fn=-fn
    if (nb*(Pb-np.array([s.L/2,.6,0]))).sum()<0: nb=-nb
    fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9;v=np.where((fn[:,0]<-.62)&(c[:,0]<.5)&(c[:,1]<s.C(.3)+.06),2,np.where((fn[:,0]>.60)&(c[:,0]>s.L-.55)&(s.furgo|(c[:,1]<s.C(s.L)+.02)),3,np.where(fn[:,1]>.56,1,0)))
    # bajos hacia abajo: costado
    pos,nor,uv,col,idx=[],[],[],[],[]
    for k,vi in enumerate('lpft'):
        F=Fb[v==k]
        if not len(F): continue
        u,iv=np.unique(F,return_inverse=True);p=Pb[u];q=np.array([z.uv(vi,*a) for a in p])/PX;idx.append(iv.reshape(-1,3)+sum(map(len,pos)));pos.append(p);nor.append(nb[u]);uv.append(q);cc=np.zeros((len(p),4));cc[:,0]=(11.5)/12;cc[:,3]=1;col.append(cc)
    def suma(P,desp=(0,0,0),esp=False):
        p=np.concatenate(P.p);f=np.array(P.f);r=np.array(P.r);k=np.concatenate([np.round(p[f].reshape(-1,3),4),np.repeat(r,3)[:,None]],1);u,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.reshape(-1,3);q=u[:,:3].copy();n=normales(q,iv)
        if esp: q[:,2]*=-1;n[:,2]*=-1;iv=iv[:,::-1]
        cc=np.zeros((len(q),4));cc[:,0]=(u[:,3]+.5)/12;cc[:,3]=1;idx.append(iv+sum(map(len,pos)));pos.append(q+np.array(desp));nor.append(n);uv.append(np.zeros((len(q),2)));col.append(cc)
    def cierra():
        p,n,u,c_,i=[np.concatenate(q) for q in(pos,nor,uv,col,idx)];q=np.stack([p[:,2],p[:,1],p[:,0]-(s.L/2 if cierra.cen else 0)],1);nn=np.stack([n[:,2],n[:,1],n[:,0]],1);i=i[:,[0,2,1]];fn=np.cross(q[i[:,1]]-q[i[:,0]],q[i[:,2]]-q[i[:,0]])
        mal=(fn*nn[i].sum(1)).sum(1)<0;i[mal]=i[mal][:,[0,2,1]];return dict(pos=q,nor=nn,uv=u,col=c_,idx=i)
    cierra.cen=True;ex=extras(s);suma(ex);car=cierra();an=.115 if not s.aleron else .135
    for x in(s.xd,s.xt):
        for sg in(1,-1): suma(rueda(s.rr,an,s.lla,False),(x,s.rr,sg*(s.W/2-an-.012)),sg<0)
    com=cierra();pos.clear();nor.clear();uv.clear();col.clear();idx.clear();cierra.cen=False;suma(rueda(s.rr,an,s.lla,True));rue=cierra()
    # la rueda suelta mira hacia +X del coche
    escribir(f'{OM}/{nom}.glb',[('Carroceria',car),('Rueda',rue),('Completo',com)]);print(nom,'carrocería',len(car['idx']),'rueda',len(rue['idx']),'completo',len(com['idx']),'eje',round(s.W/2-an-.012,3))
def guarda(nom,z):
    a=np.dstack([z.co[...,::-1],z.pi]);a=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_AREA);b=cv2.resize(z.ma[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(f'{OT}/{nom}_c.png',a);cv2.imwrite(f'{OT}/{nom}_m.png',b)
M={}
M['berlina']=Coche(L=4.72,W=1.84,H=1.45,xd=.90,xt=3.76,x0=1.25,x1=2.08,x2=3.05,x3=3.86,rr=.335,lla='multi',matri='4731 MKD',esc=[.62],
  techo=[(0,.72),(.25,.80),(.7,.90),(1.25,1.0),(1.66,1.23),(2.08,1.415),(2.6,1.45),(3.05,1.425),(3.45,1.27),(3.86,1.09),(4.3,1.055),(4.62,1.03),(4.72,1.0)],cint=[(0,.68),(.4,.76),(1.25,.905),(2.2,.935),(3.4,.965),(4.2,.975),(4.72,.94)],
  fr=dict(y=.735,toma=(.70,.36),parr=(.46,.50,.665),faro=[(.40,.60),(.62,.575),(.80,.61),(.80,.69),(.60,.70),(.42,.665)],led=[(.42,.61),(.62,.59),(.79,.625)],mat=.44,nie=.76),
  tr=dict(b0=.60,b1=.95,pil=[(.42,.76),(.86,.74),(.87,.90),(.70,.915),(.44,.87)],mat=.70,dif=.38))
M['compacto']=Coche(L=4.18,W=1.78,H=1.46,xd=.84,xt=3.42,x0=1.08,x1=1.82,x2=3.42,x3=4.0,rr=.325,lla='cinco',matri='8206 LTB',esc=[.60],kt=.20,
  techo=[(0,.72),(.22,.82),(.65,.93),(1.08,1.01),(1.45,1.24),(1.82,1.42),(2.4,1.46),(3.0,1.445),(3.42,1.40),(3.75,1.21),(4.0,1.03),(4.18,.98)],cint=[(0,.69),(.4,.78),(1.08,.915),(2.0,.945),(3.2,.985),(4.18,.96)],
  fr=dict(y=.745,toma=(.68,.38),parr=(.40,.565,.655),faro=[(.40,.59),(.60,.565),(.78,.61),(.77,.71),(.58,.715),(.42,.665)],led=[(.42,.60),(.60,.58),(.765,.62),(.765,.70)],mat=.46,nie=.74),
  tr=dict(b0=.56,b1=.955,pil=[(.52,.74),(.83,.72),(.84,.95),(.66,.96),(.54,.88)],mat=.66,dif=.37,luna=None))
M['familiar']=Coche(L=4.68,W=1.82,H=1.48,xd=.89,xt=3.70,x0=1.22,x1=2.02,x2=4.02,x3=4.52,rr=.33,lla='multi',matri='1159 KZN',esc=[.62],barras=True,kt=.20,
  techo=[(0,.72),(.25,.80),(.7,.90),(1.22,.995),(1.6,1.22),(2.02,1.42),(2.7,1.465),(3.4,1.455),(4.02,1.40),(4.3,1.22),(4.52,1.03),(4.68,.98)],cint=[(0,.68),(.4,.76),(1.22,.905),(2.2,.935),(3.6,.965),(4.68,.955)],
  fr=dict(y=.735,toma=(.72,.36),parr=(.42,.48,.665),faro=[(.38,.61),(.62,.585),(.80,.62),(.79,.70),(.58,.71),(.40,.67)],led=[(.40,.655),(.60,.695),(.78,.685)],mat=.43,nie=.75),
  tr=dict(b0=.56,b1=.95,pil=[(.60,.70),(.86,.69),(.87,.95),(.72,.96),(.62,.90)],mat=.67,dif=.36))
M['todocamino']=Coche(L=4.48,W=1.88,H=1.67,xd=.88,xt=3.56,x0=1.10,x1=1.80,x2=3.72,x3=4.28,rr=.37,suelo=.27,lla='cinco',matri='6640 LRS',esc=[],barras=True,tech=True,kt=.20,kf=.26,
  techo=[(0,.84),(.22,.97),(.65,1.07),(1.10,1.13),(1.42,1.38),(1.80,1.60),(2.4,1.67),(3.1,1.655),(3.72,1.60),(4.05,1.38),(4.28,1.16),(4.48,1.10)],cint=[(0,.80),(.4,.91),(1.10,1.04),(2.0,1.065),(3.4,1.10),(4.48,1.07)],
  fr=dict(y=.885,toma=(.62,.47),parr=(.50,.60,.80),faro=[(.46,.745),(.66,.72),(.84,.75),(.84,.825),(.64,.835),(.47,.80)],led=[(.47,.815),(.66,.825),(.83,.815)],mat=.53,nie=.74,r=.034),
  tr=dict(b0=.66,b1=1.07,pil=[(.55,.90),(.88,.88),(.89,1.07),(.76,1.08),(.57,1.0)],mat=.80,dif=.47))
M['furgoneta']=Coche(L=4.98,W=1.94,H=1.94,xd=.88,xt=3.98,x0=.92,x1=1.55,x2=4.72,x3=4.93,rr=.335,suelo=.23,lla='chapa',matri='3380 KBF',esc=[],furgo=True,kt=.12,kf=.24,tumba=.16,pil=.9,puertas=3,
  techo=[(0,.86),(.22,1.0),(.6,1.10),(.92,1.17),(1.25,1.53),(1.55,1.82),(2.0,1.925),(3.2,1.94),(4.4,1.925),(4.72,1.90),(4.93,1.84),(4.98,1.80)],cint=[(0,.80),(.4,.93),(.92,1.05),(1.8,1.08),(3.4,1.09),(4.98,1.08)],
  fr=dict(y=.90,toma=(.70,.46),parr=(.44,.62,.76),faro=[(.48,.70),(.66,.68),(.84,.72),(.84,.86),(.70,.87),(.50,.80)],led=[(.50,.71),(.66,.695),(.83,.73)],mat=.52,nie=None),
  tr=dict(b0=.50,b1=1.78,pil=[(.80,.78),(.92,.78),(.92,1.22),(.80,1.22)],mat=.68,dif=.33,luna=[(-.74,1.25),(.74,1.25),(.70,1.68),(-.70,1.68)]))
M['deportivo']=Coche(L=4.46,W=1.88,H=1.29,xd=.90,xt=3.44,x0=1.36,x1=2.12,x2=2.72,x3=3.60,rr=.335,suelo=.135,lla='cinco',matri='0031 VKS',esc=[.52,.70],negro=True,aleron=True,puertas=3,pil=.98,kf=.34,
  techo=[(0,.58),(.25,.665),(.7,.765),(1.36,.865),(1.72,1.06),(2.12,1.245),(2.45,1.29),(2.72,1.275),(3.2,1.14),(3.60,.985),(4.1,.945),(4.40,.95),(4.46,.93)],cint=[(0,.545),(.4,.63),(1.36,.79),(2.2,.825),(3.2,.865),(4.0,.87),(4.46,.845)],
  fr=dict(y=.61,toma=(.80,.36),parr=(.30,.385,.44),faro=[(.40,.52),(.62,.485),(.84,.53),(.84,.585),(.66,.60),(.44,.565)],led=[(.42,.525),(.62,.495),(.83,.54)],mat=.325,nie=None,r=.034),
  tr=dict(b0=.47,b1=.845,pil=[(.40,.68),(.84,.665),(.85,.80),(.42,.795)],mat=.555,dif=.33,banda=(.665,.805)))
if __name__=='__main__':
    for n,s in M.items():
        if len(sys.argv)>3 and n not in sys.argv[3].split(','): continue
        z=pinta(s);une(n,s,z,'');guarda(n,z)
    for n,b,l in(('taxi','familiar','taxi'),('policia','todocamino','policia')): s_=M[b];z=pinta(s_,l);guarda(n,z);print(n,'espejo',[round(v/PX,4) for v in (*z.uv('l',((s_.x1+s_.x2)/2-.05-.55) if l=='policia' else s_.L*.36-.3,.76 if l=='policia' else 1.2,0),*z.uv('l',((s_.x1+s_.x2)/2-.05+.55) if l=='policia' else s_.L*.60+.3,.56 if l=='policia' else .70,0))])
