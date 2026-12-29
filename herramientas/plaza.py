"""Plaza de Juan de Malasaña y paseo de Federico García Lorca, modelados a mano (diseño propio, posiciones del Ayuntamiento),
y locales de todo el barrio a partir del censo municipal de locales (nombres reales mezclados con inventados)."""
import math,random,json,re,collections,numpy as np,shapely
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from construye import Muro,capa,MED,lin
G=(1,1,1);LI=(.5,100.)
Y=lambda P:Polygon([(x,-z) for x,z in P])
def prep(g):
    global Z2,zk,HT,OFF,B,BP,BT,CB,CBT,HA,calles,fach,h01,areas,Zona,plano,caja,quad,RL
    global Z_;Z_=set(g['Z'])
    for k in 'zk HT OFF B BP BT CB CBT HA calles fach h01 areas Zona plano caja quad RL'.split(): globals()[k]=g[k]
    Z2=collections.defaultdict(Zona)
# ---------------------------------------------------------------- piezas de fachada
def hueco(m,x0,x1,y0,y1,s,t,sd,per=0.,fo=.17):
    osc=tuple(c*.8 for c in s['tint'])
    m.lado('jamba',x0,y0,y1,-fo,0,1,(s['lay'],m.seed),osc);m.lado('jamba',x1,y0,y1,-fo,0,-1,(s['lay'],m.seed),osc);m.plano('jamba',x0,x1,y1,-fo,0,-1,(s['lay'],m.seed),osc);m.plano('jamba',x0,x1,y0,-fo,0,1,(s['lay'],m.seed),osc)
    m.pieza(t,x0,x1,y0,y1,-fo,s['marco'] if t==1 else s.get('cierre',(.38,.39,.40)),sd)
    if per>.1: m.pieza(2,x0+.03,x1-.03,y1-(y1-y0)*per,y1,-fo+.05,s.get('per',(.72,.71,.66)),sd)
def pared(m,x0,x1,y0,y1,H):
    H=[h for h in H if h[2]<y1 and h[3]>y0];ys=sorted({y0,y1,*[h[2] for h in H],*[h[3] for h in H]})
    for a,b in zip(ys[:-1],ys[1:]):
        if b-a<1e-3: continue
        c=(a+b)/2;x=x0
        for h0,h1 in sorted((h[0],h[1]) for h in H if h[2]<c<h[3]):
            if h0-x>1e-3: m.pared(x,h0,a,b)
            x=max(x,h1)
        if x1-x>1e-3: m.pared(x,x1,a,b)
def baranda(m,x0,x1,y,o,col,alt=1.0):
    m.pieza(3,x0,x1,y,y+alt,o,col);u=(3.05,math.floor(o*100)+alt/10+.002)
    m.lado('balcon',x0,y,y+alt,0,o,-1,u,col);m.lado('balcon',x1,y,y+alt,0,o,1,u,col)
def toldo(m,x0,x1,y,o,col,rng):
    N=np.array([m.n[0]*.5,.85,-m.n[1]*.5]);N=tuple(N/np.linalg.norm(N));w=math.floor((x1-x0)*100);s=4.05+.35*rng.random()
    m.cara('pieza',[m.p(x0,y-.75,o),m.p(x0,y,.03),m.p(x1,y,.03),m.p(x1,y-.75,o)],N,[(0,0),(0,1),(1,1),(1,0)],(s,w+.2),col);m.frente('pieza',x0,x1,y-.95,y-.75,o,(s,w+.02),col)
def aplica(z,a,q,n,H,off,s,rng,lst=()):
    if 'rgb' in s: s=dict(s,tint=tuple(np.clip(lin(s['rgb'])/MED[s['lay']],.1,1.98)))
    """fachada completa a partir de una ficha de diseño"""
    m=Muro(z,a,q,n,s['lay'],s['tint'],rng.random()*.9+.05);L=m.L;g=lambda x:HT(*(m.a+m.d*x))-off;gm=min(g(x) for x in np.linspace(0,L,6));g0=max(0.,g(L/2));h0=g0+s['h0'];nf=s['nf'];fh=(H-.35-h0)/nf
    OFF[0]=off;hu=[]
    n_=max(1,round(L/s['paso'])) if L>1.8 else 0;w=L/max(1,n_);pat=s['patron'];P=[pat[i%len(pat)] for i in range(n_)]
    if s.get('sim') and n_>2: P=[pat[min(i,n_-1-i)%len(pat)] for i in range(n_)]
    for f in range(nf):
        y=h0+f*fh
        for i,c in enumerate(P):
            x=(i+.5)*w;sd=rng.random();per=rng.choice([0,0,.35,.6,1.])
            r={'v':(1.25,.95,1.35),'p':(1.0,1.0,1.1),'a':(1.7,.9,1.45),'b':(1.05,.05,2.2),'d':(2.3,.05,2.25),'t':(1.9,.05,2.15)}.get(c)
            if r is None or w<r[0]+.25: 
                if r is None or w<1.3: continue
                r=(w-.35,r[1],r[2])
            x0,x1,y0,y1=x-r[0]/2,x+r[0]/2,y+r[1],min(y+r[1]+r[2],y+fh-.25)
            if c=='d':
                for u in(-1,1): a0,a1=sorted((x+u*.13,x+u*r[0]/2));hu.append((a0,a1,y0,y1));hueco(m,a0,a1,y0,y1,s,1,sd,per if per<1 else 0)
            else: hu.append((x0,x1,y0,y1));hueco(m,x0,x1,y0,y1,s,1,sd,per)
            if c in 'vpa': m.caja(x0-.06,x1+.06,y0-.08,y0,0,.08,s.get('alf',(.60,.58,.54)),'detalle')
            if c in 'bd':
                o=.55 if c=='d' else .38;m.caja(x0-.22,x1+.22,y-.12,y,0,o,s.get('losa',(.5,.48,.45)));baranda(m,x0-.2,x1+.2,y,o-.04,s['bar'])
                if c=='d':       # ménsulas de ladrillo en escalera
                    for k in range(3): m.caja(x0+.02+k*.12,x1-.02-k*.12,y-.12-(k+1)*.16,y-.12-k*.16,0,o-.12-k*.13,s['tint'],'muro',(s['lay'],.4))
            if c=='t':
                o=s.get('vuelo',1.05);b0,b1=i*w+(.0 if s.get('corrida') else .12),(i+1)*w-(.0 if s.get('corrida') else .12);m.caja(b0,b1,y-.18,y,0,o,s.get('losa',(.74,.72,.68)))
                if rng.random()<s.get('cerrada',.12):
                    m.caja(b0,b1,y,y+.95,o-.08,o,s.get('losa',(.74,.72,.68)));k=max(1,round((b1-b0)/1.1))
                    for q_ in range(k): m.pieza(1,b0+(b1-b0)*q_/k,b0+(b1-b0)*(q_+1)/k,y+.95,y+fh-.2,o-.03,(.72,.72,.70),rng.random())
                    for x_,sg in((b0,-1),(b1,1)): m.lado('balcon',x_,y,y+fh-.2,0,o,sg,LI,s.get('losa',(.74,.72,.68)))
                else:
                    baranda(m,b0,b1,y,o-.04,s['bar'])
                    if rng.random()<s.get('ptoldo',.4): toldo(m,b0+.05,b1-.05,y+fh-.22,o+.12,s.get('toldo',(.012,.085,.036)),rng)
            elif c in 'va' and rng.random()<s.get('paire',.10): z.i['aire'].append((m.p(x1+.45,0,.02)[0],off+y+.5,m.p(x1+.45,0,.02)[2],math.atan2(n[0],-n[1]),1.,rng.random()))
        if s.get('forj') is not None: m.caja(0,L,y-.13,y+.13,0,.035,s['forj'],'detalle')
    b=s['bajo']
    if b=='arcos': arcos(m,L,g,gm,h0,off,s,rng)
    else:
        if b=='ventanas' and L>2:
            k=max(1,round(L/3.2));w=L/k
            for i in range(k):
                x=(i+.5)*w;gx=g(x)
                if i==k//2: r=(x-.75,x+.75,gx+.02,gx+2.3);hueco(m,*r,s,5,rng.random(),fo=.3)
                else:
                    r=(x-.6,x+.6,gx+1.1,gx+2.3);hueco(m,*r,s,1,rng.random());m.pieza(3,r[0],r[1],r[2],r[3],.04,(.05,.05,.05))
                hu.append(r)
        elif b=='locales': hu+=locales(m,L,g,s,rng,lst,off)
        zo=s.get('zoc')
        pared(m,0,L,gm-.4,h0,[h for h in hu if h[2]<h0-.01])
        if zo is not None and L>1: 
            x=0.
            for r in sorted([(h[0],h[1]) for h in hu if h[2]<g(h[0])+.8])+[(L,L)]:
                if r[0]-x>.05: m.caja(x,r[0],gm-.3,g((x+r[0])/2)+.7,0,.03,zo,'detalle')
                x=max(x,r[1])
    pared(m,0,L,h0,H,hu)
    al=s.get('alero',.4);cc=s.get('cornisa',(.55,.53,.49))
    if al: m.caja(0,L,H-.18,H+.05,-.2,al,cc)
    else: m.caja(0,L,H,H+.12,-.3,.05,cc)
    OFF[0]=np.nan
def frente_local(m,x0,x1,gx,nom,cl,ab,rng,off,s,sale=0.):
    """escaparate con su rótulo; sale>0: aplacado sobre una pared ya hecha"""
    alt=2.62;c=rng.choice([(.10,.10,.11),(.16,.10,.07),(.30,.31,.32),(.05,.11,.09),(.36,.33,.28),(.10,.12,.18)])
    if sale:
        for a,b in((x0-.14,x0),(x1,x1+.14)): m.caja(a,b,gx-.2,gx+alt,0,sale+.05,c,'pieza',bajo=False)
        m.pieza(7 if ab else 6,x0,x1,gx-.15,gx+alt,sale,(.42,.43,.44) if not ab else c,rng.random())
    else: hueco(m,x0,x1,gx+.0,gx+alt,s,7 if ab else 6,rng.random(),fo=.3)
    m.caja(x0-.14,x1+.14,gx+alt,gx+alt+.62,0,sale+.10,c,'pieza')
    if nom:
        p=m.p((x0+x1)/2,0,sale+.13);Z2[zk(p[0],-p[2])].rot.append((cl,nom,p[0],alt+.31,p[2],math.atan2(m.n[0],-m.n[1])))
    if ab and rng.random()<.22: OFF[0]=off;toldo(m,x0-.1,x1+.1,gx+alt+.02,1.25,rng.choice([(.03,.20,.10),(.45,.06,.05),(.05,.10,.30),(.45,.36,.20)]),rng)
def locales(m,L,g,s,rng,lst,off):
    k=max(1,round(L/4.7));w=L/k;H=[];slot={}
    for l in sorted(lst):
        i=min(k-1,max(0,int(l[0]/w)))
        for j in sorted(range(k),key=lambda j:abs(j-i)):
            if j not in slot: slot[j]=l;break
    lib=[i for i in range(k) if i not in slot];por=set(lib[len(lib)//2::4][:max(1,int(L/22))]) if L>9 else set()
    for i in range(k):
        x0,x1=i*w+.28,(i+1)*w-.28;gx=g((x0+x1)/2)
        if i in por:
            c=(x0+x1)/2;r=(c-.8,c+.8,gx,gx+2.35);hueco(m,*r,s,5,rng.random(),fo=.35);H.append(r);continue
        l=slot.get(i) or ((0,)+(rng.choice(INV)+(True,) if rng.random()<.6 else inventa(rng)))
        if x1-x0>1.2: frente_local(m,x0,x1,gx,l[1],l[2],l[3],rng,off,s);H.append((x0,x1,gx,gx+2.62))
    return H
def arcos(m,L,g,gm,h0,off,s,rng):
    """soportal: arcos rebajados de ladrillo sobre pilares, celosía y ventanales al fondo"""
    if L<4: pared(m,0,L,gm-.4,h0,[]);return
    k=max(1,round(L/5.6));w=L/k;pi=.42;D=3.7;g0=max(0.,g(L/2));y1=h0-.95;fl=.95;mu=(s['lay'],m.seed);t=s['tint'];cl=tuple(c*1.12 for c in t);blanco=(.62,.60,.57)
    for i in range(k):
        a,b=i*w+pi,(i+1)*w-pi;c=(a+b)/2;R=(b-a)/2;N=10;xs=np.linspace(a,b,N+1);ya=[y1-fl+fl*math.sqrt(max(0,1-((x-c)/R)**2)) for x in xs]
        for x0,x1 in((i*w,a),(b,(i+1)*w)): m.frente('muro',x0,x1,gm-.4,h0,0,mu,t)
        for x,sg in((a,1),(b,-1)): m.lado('muro',x,gm-.4,ya[0],-.65,0,sg,mu,t)
        for x0,x1,q0,q1 in zip(xs[:-1],xs[1:],ya[:-1],ya[1:]):
            m.cara('muro',[m.p(x0,q0,0),m.p(x0,h0,0),m.p(x1,h0,0),m.p(x1,q1,0)],(m.n[0],0,-m.n[1]),[(0,0),(0,1),(1,1),(1,0)],mu,t)
            m.cara('pieza',[m.p(x0,q0,.03),m.p(x0,q0+.3,.03),m.p(x1,q1+.3,.03),m.p(x1,q1,.03)],(m.n[0],0,-m.n[1]),[(0,0),(0,1),(1,1),(1,0)],LI,tuple(.34*c for c in(1.05,.62,.46)))   # rosca del arco
            d=np.array([x1-x0,q1-q0]);d/=np.linalg.norm(d);nn=(m.d[0]*d[1],-d[0],-m.d[1]*d[1])
            m.cara('muro',[m.p(x0,q0,-.65),m.p(x0,q0,0),m.p(x1,q1,0),m.p(x1,q1,-.65)],nn,[(0,0),(0,1),(1,1),(1,0)],mu,t)
        for x0,x1 in((i*w,a),(b,(i+1)*w)): m.cara('muro',[m.p(x1,gm-.4,-.65),m.p(x1,h0,-.65),m.p(x0,h0,-.65),m.p(x0,gm-.4,-.65)],(-m.n[0],0,m.n[1]),[(0,0),(0,1),(1,1),(1,0)],mu,t)
        # fondo: zócalo de ladrillo, celosía sobre yeso rosa, banda y ventanal
        gx=g(c);p=rng.random();x0,x1=i*w,(i+1)*w
        for A,Bb,cc,o in((gm-.4,gx+.35,None,-D),(gx+.35,gx+1.45,(.62,.30,.30),-D-.05),(gx+1.45,gx+2.15,None,-D),(gx+2.15,y1-.0,'v',-D),(y1,h0,None,-D)):
            if cc=='v': m.frente('pieza',x0+.5,x1-.5,A,Bb,o,(1.05+.9*rng.random(),math.floor((x1-x0-1)*100)+(Bb-A)/10),(.05,.045,.04));[m.frente('muro',u,v,A,Bb,o,mu,t) for u,v in((x0,x0+.5),(x1-.5,x1))]
            elif cc is None: m.frente('muro',x0,x1,A,Bb,o,mu,t)
            else:
                m.frente('pieza',x0,x1,A,Bb,o,LI,cc)
                if p<.78:
                    for f in range(4):
                        for q in range(int((x1-x0-1.4)/.44)): u=x0+.7+q*.44+(f%2)*.22;m.caja(u,u+.25,Bb-.13-f*.17,Bb-.02-f*.17,-D-.05,-D+.02,(.27,.13,.09),'detalle')
        if p>=.78: m.pieza(5,c-.95,c+.95,gx+.02,gx+2.3,-D+.03,(.10,.11,.11),rng.random())
        q=m.p(c,0,-1.9);z=Z2[zk(q[0],-q[2])];z.i['farolillo'].append((q[0],off+h0-.25-HT(q[0],-q[2]),q[2],0.,1.,rng.random()))
    m.plano('pieza',0,L,h0-.22,-D,-.0,-1,LI,blanco)
    q=[m.p(0,0,0),m.p(L,0,0),m.p(L,0,-D),m.p(0,0,-D)];o=OFF[0];OFF[0]=np.nan;pav(Polygon([(a,-c) for a,_,c in q]),5,.012);OFF[0]=o
# ---------------------------------------------------------------- suelos propios
def pav(pol,tipo,dy=.018,base=None):
    """pavimento sobre el suelo existente; tipo: 0 plaza en rombo 1 adoquín 2 ladrillo rojo 3 granito 4 losas con bandas 5 barro 6 tierra 7 baldosa"""
    y=(HA if base is None else base)+dy
    if pol.is_empty: return
    for kx in(-1,0):
        for ky in(-1,0):
            q=pol.intersection(box(kx*200,ky*200,kx*200+200,ky*200+200))
            if q.is_empty: continue
            z=Z2[(kx,ky)];n0=len(z.m['suelo'][0]);plano(z,'suelo',shapely.set_precision(q,.005),y,0,G);s=z.m['suelo'];d=z.m['pavi']
            for w in range(6): d[w].extend(s[w][n0:]);del s[w][n0:]
            c=len(d[0])-0;k=len(d[0])
            for i in range(len(d[3])):
                if d[3][i]==(0,0): d[3][i]=(tipo+.5,1.)
def calzada(L,W,d0,d1,rojos):
    """calzada adoquinada con cintas de granito y pasos de ladrillo rojo; uv=(distancia,desvío)"""
    ds=np.arange(d0,d1+.01,2.);P=[]
    for d in ds:
        a=L.interpolate(max(0,d-.6));b=L.interpolate(min(L.length,d+.6));p=L.interpolate(d);l=math.dist((a.x,a.y),(b.x,b.y));P.append((p.x,p.y,(b.y-a.y)/l,-(b.x-a.x)/l))
    w=W/2-.02
    for i in range(len(ds)-1):
        (x0,y0,nx0,ny0),(x1,y1,nx1,ny1)=P[i],P[i+1];t=2 if any(a<=ds[i]+1<=b for a,b in rojos) else 1;z=Z2[zk((x0+x1)/2,(y0+y1)/2)]
        q=[(x0-nx0*w,y0-ny0*w),(x0+nx0*w,y0+ny0*w),(x1+nx1*w,y1+ny1*w),(x1-nx1*w,y1-ny1*w)];u=[(ds[i],-w),(ds[i],w),(ds[i+1],w),(ds[i+1],-w)]
        v=[(a,.02,-b) for a,b in q];ar=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]);o=(0,1,2,0,2,3) if ar<0 else (0,2,1,0,3,2)
        z.add('pavi',[v[j] for j in o],[(0,1,0)]*6,[u[j] for j in o],[(10+t+.5,1.)]*6,[G]*6)
def inst(k,x,z,rot=0.,e=1.,y=0.,sd=None): Z2[zk(x,-z)].i[k].append((x,HA+y,z,rot,e,h01((x,z)) if sd is None else sd))
# ---------------------------------------------------------------- locales del censo
CADENAS={'BBVA':'Banco Vallekas','SANTANDER':'Banco Norteño','CAIXA':'Caja Estrella','SABADELL':'Banco del Sábado','BANKINTER':'Interbank','UNICAJA':'Tu Caja','IBERCAJA':'Iberbanco','ABANCA':'Abanco','KUTXA':'Kaja Norte','ALCAMPO':'Alcampillo','MERCADONA':'Merkadoña','LIDL':'Lidelo','ALDI':'Aldea','CARREFOUR':'Carrefús','AHORRAMAS':'Ahorramucho','AHORRA MAS':'Ahorramucho','SUPERMERCADOS DIA':'Cada Día','HIPERCOR':'Hiperbarrio','EL CORTE INGLES':'El Corte Vallekano','EROSKI':'Eroskito','CONDIS':'Condisa','BURGER KING':'Burguer Reina','MCDONALD':'McRonalds','MC DONALD':'McRonalds','KFC':'Pollo Kentaky','TELEPIZZA':'Tele-Pitsa','DOMINO':'Pizza Parchís','FOSTER':'Hollywallekas','100 MONTADITOS':'1000 Bocatitas','MONTADITOS':'1000 Bocatitas','SUBWAY':'Submarino','STARBUCKS':'Estarbúcaros','GRANIER':'Granero Panes','VODAFONE':'Vodafón de Barrio','MOVISTAR':'Movilstar','ORANGE':'Naranja Móvil','YOIGO':'Yoíto','TIEN 21':'Tienda 22','MILAR':'Mirlar','MEDIAMARKT':'Media Marca','MEDIA MARKT':'Media Marca','VITALDENT':'Dentavital','DENTIX':'Dientix','GAES':'Oír Mejor','MULTIOPTICAS':'Multigafas','ALAIN AFFLELOU':'Alain Afilador','OPTICALIA':'Optilandia','TECNOCASA':'Teknokasa','REDPISO':'Rojopiso','CEPSA':'Zepsa','REPSOL':'Repsolera','GALP':'Galpón','SHELL':'Concha','NORAUTO':'Noauto','MIDAS':'Mitas','LEROY':'Leroy Marlén','DECATHLON':'Decatlón de Barrio','ZARA':'Sara','PRIMARK':'Primarca','H&M':'Hache y Eme','MANGO':'Papaya','CORREOS':'Correveidile','MARIONNAUD':'Marionetta Perfumes','DRUNI':'Drunis','PRIMOR':'Primoroso','SQRUPS':'Escrúpulos','WOMEN':'Muévete','BASIC FIT':'Básico Fit','BASIC-FIT':'Básico Fit','CODERE':'Kodera','SPORTIUM':'Esportivo','LUCKIA':'Lukia','MAPFRE':'Mapfredo','MUTUA MADR':'Mutua del Barrio','LINEA DIRECTA':'Línea Recta','ALTAFIT':'Altafín','GINOS':'Yinos','VIPS':'Bips','RODILLA':'La Codera','LA TAGLIATELLA':'La Tallarina','DUNKIN':'Donuqui','PEPE JEANS':'Pepe Vaqueros','KIABI':'Kiabita','DIA %':'Cada Día'}
CLASES=[('FARMACIA','pharmacy'),('BANCOS','bank'),('SUPERMERCADO','supermarket'),('AUTOSERVICIO','supermarket'),('FRUTAS','fruta'),('CARNICERIA','carne'),('CHARCUTERIA','carne'),('AVES','carne'),('PESCADO','pescado'),('PANADERIA','bakery'),('PAN Y','bakery'),('PASTELERIA','bakery'),('CAFETERIA','cafe'),('COMIDA RAPIDA','fast_food'),('PLATOS PREP','fast_food'),('BAR ','bar'),('RESTAURANTE','restaurant'),('PELUQUERIA','hairdresser'),('ESTETICA','hairdresser'),('PRENDAS','ropa'),('CALZADO','ropa'),('TEXTILES','ropa'),('OPTICA','optica'),('ESTOMAT','salud'),('CLINICA','salud'),('PROTESICOS','salud'),('FISIO','salud'),('VETERIN','salud'),('AUTOMOVIL','taller'),('TALLER','taller'),('REPARACION','taller'),('INMOBILIARI','casas'),('LOTERIA','suerte'),('APUESTAS','suerte'),('AZAR','suerte'),('TABACO','tabaco'),('LOCUTORIO','movil'),('TELECOM','movil'),('AUTOESCUELA','school'),('ACADEMIA','school'),('ENSEÑANZA','school'),('INFANTIL','school'),('FERRETERIA','taller'),('ELECTRODOM','movil'),('MUEBLES','casas'),('PERFUM','ropa'),('PERIODICOS','tabaco'),('LIBRO','school'),('DEPORT','taller'),('GIMNASIO','taller'),('PRODUCTOS DE PR','bazar'),('ALIMENTI','fruta'),('ALIMENTA','fruta'),('FRUTOS SECOS','fruta'),('FLORES','fruta'),('TINTORER','movil'),('LAVANDER','movil'),('COMERCIO AL POR','bazar')]
GEN=dict(pharmacy='Farmacia',bank='Banco Vallekas',supermarket='Autoservicio',fruta='Alimentación',carne='Carnicería',pescado='Pescadería',bakery='Panadería',cafe='Cafetería',fast_food='Comidas para llevar',bar='Bar',restaurant='Restaurante',hairdresser='Peluquería',ropa='Moda',optica='Óptica',salud='Clínica',taller='Taller',casas='Inmobiliaria',suerte='Loterías',tabaco='Estanco',movil='Locutorio',school='Academia',bazar='Bazar')
INV=[('Bar El Chotis','bar'),('Bar La Villa','bar'),('Casa Manolo','bar'),('Bodega El Tuerto','bar'),('Kebab El Barrio','fast_food'),('Pizzería La Nave','fast_food'),('Pollos El Crujiente','fast_food'),('Churrería La Porra','cafe'),('Panadería El Mollete','bakery'),('Frutas La Huerta','fruta'),('Alimentación 25 Horas','fruta'),('Ultramarinos Paqui','fruta'),('Bazar El Dragón','bazar'),('Todo a 1 Pavo','bazar'),('Peluquería El Degradado','hairdresser'),('Barbería Fade & Co','hairdresser'),('Uñas Reinas','hairdresser'),('Móviles Fenix','movil'),('Locutorio El Mundo','movil'),('Tatuajes Tinta Brava','taller'),('Gimnasio Hierro','taller'),('Ferretería El Tornillo','taller'),('Moda Tu Prima','ropa'),('Zapas & Gorras','ropa'),('Compro Oro El Quilate','suerte'),('Salón de Juegos El As','suerte'),('Estanco nº 31','tabaco'),('Discos Vallekas','bazar'),('Taberna Los Colegas','bar'),('Asador El Ascua','restaurant'),('Wok Ciudad Dorada','restaurant'),('Pescados El Chipirón','pescado')]
def inventa(rng):
    r=rng.random()
    if r<.42: n,c=rng.choice(INV);return (n,c,True)
    return ((rng.choice(['SE ALQUILA','SE TRASPASA','SE VENDE']),'libre',False) if r<.60 else ('','libre',False))
MIN={'de','del','la','las','los','el','y','e','para','con','al','en','a'}
def limpio(t):
    t=re.sub(r'\([^)]*\)','',t.replace('`',"'")).strip();t=re.sub(r'(?<=[A-ZÑÁÉÍÓÚ])0|0(?=[A-ZÑÁÉÍÓÚ])','O',t);t=re.sub(r'(,? ?S\.?[LA]\.?U?\.?|,? C\.?B\.?)$','',t);t=re.sub(r'\s+',' ',t).strip(' ,.-/')
    return ' '.join(w.lower() if i and w.lower() in MIN else (w if len(w)<3 and not w.isalpha() else w[:1]+w[1:].lower()) for i,w in enumerate(t.split()))[:26].strip()
def censo(E0,N0):
    D=json.load(open('/home/claude/datos/censo.json'));por={};
    for q in D['a']:
        sit=q['desc_situacion_local'].strip()
        if q['desc_tipo_acceso_local'].strip()!='Puerta Calle' or sit in('Uso vivienda','Baja','Baja Reunificacion') or not q['coordenada_x_local']: continue
        e=(q['desc_epigrafe'] or '').strip();r=q['rotulo'].strip().upper();l=por.setdefault(q['id_local'],[q['coordenada_x_local']-E0,q['coordenada_y_local']-N0,r,[],sit]);l[3].append(e)
    out=[];cn=collections.Counter()
    for k,(x,y,r,ep,sit) in sorted(por.items()):
        rng=random.Random(k*31+7);e=' | '.join(ep)
        if re.search('RELIGIOS|POLIC|DEFENSA|JUDICIAL|SINDICA|POLITIC|INFANTIL|ASOCIA|SOCIALES|RESIDENC|CENTRO P',e): cn['aparte']+=1;continue
        if sit!='Abierto' or not e or 'SIN ACTIVIDAD' in r: n,c,a=inventa(rng);cn['cerrado o inventado']+=1
        else:
            c=next((b for a_,b in CLASES if a_ in e+' '),None);a=True
            if c is None: cn['aparte']+=1;continue
            par=next((v for u,v in CADENAS.items() if re.search(r'(^|\W)'+re.escape(u),r)),None)
            if par: n=par;cn['cadena con guiño']+=1
            elif re.search('NO INFORMADO|SIN ROTULO|SIN R0TULO|SIN ESPEC|SIN NOMBRE',r) or len(r)<2: n=GEN[c];cn['genérico']+=1
            elif rng.random()<.12: n,c=rng.choice(INV);cn['inventado']+=1
            else: n=limpio(r) or GEN[c];cn['real']+=1
        out.append((x,y,n,c,a))
    print('censo',len(out),dict(cn))
    return out,[(q['coordenada_x_local']-E0,q['coordenada_y_local']-N0,int(q['mesas_es'] or 0),int(q.get('sillas_es') or 0)) for q in D['t'] if q['coordenada_x_local']]
# ---------------------------------------------------------------- edificios hechos a mano
OSC=dict(marco=(.10,.075,.06),bar=(.03,.03,.035))
FICHAS=[   # punto interior, centro de la manzana (para saber qué cara da a la calle), diseño
 ((-26,-10),(-45,10),dict(OSC,nom='soportal',lay=5,tint=G,rgb=(150, 92, 70),h0=5.1,nf=2,paso=4.1,patron='vdvv',bajo='arcos',cornisa=(.62,.60,.56),alero=.75,ptoldo=0,paire=0)),
 ((-30,25),(-45,5),dict(OSC,nom='soportal',lay=5,tint=G,rgb=(150, 92, 70),h0=5.1,nf=2,paso=4.1,patron='vvdv',bajo='arcos',cornisa=(.62,.60,.56),alero=.75,ptoldo=0,paire=0)),
 ((30,30),(60,40),dict(nom='naranja',lay=0,tint=G,rgb=(205, 122, 86),h0=3.75,nf=3,paso=3.5,patron='vvtt',bajo='locales',marco=(.72,.72,.70),bar=(.70,.70,.68),losa=(.70,.68,.64),toldo=(.012,.085,.036),ptoldo=.55,zoc=(.32,.33,.33),cornisa=(.62,.60,.56),alero=.5)),
 ((30,10),(60,20),dict(nom='gris',lay=0,tint=G,rgb=(172, 112, 88),h0=3.75,nf=3,paso=3.3,patron='vvtv',bajo='locales',marco=(.72,.72,.70),bar=(.05,.05,.05),toldo=(.012,.085,.036),zoc=(.30,.32,.33),alero=.4)),
 ((33,-12),(50,10),dict(nom='esquina arganda',lay=5,tint=G,rgb=(150, 88, 68),h0=3.75,nf=3,paso=3.4,patron='vtvv',bajo='locales',marco=(.75,.75,.73),bar=(.04,.04,.04),toldo=(.012,.085,.036),zoc=(.5,.48,.44),alero=.5)),
 ((40,63),(50,35),dict(nom='redonda',lay=0,tint=G,rgb=(178, 118, 88),h0=3.8,nf=3,paso=3.3,patron='ta',bajo='locales',marco=(.72,.72,.70),bar=(.55,.54,.52),losa=(.60,.42,.32),toldo=(.012,.085,.036),ptoldo=.6,zoc=(.52,.46,.38),forj=(.60,.56,.50),alero=.6)),
 ((-5,100),(-20,115),dict(nom='foto',lay=0,tint=G,rgb=(176, 104, 78),h0=3.7,nf=3,paso=3.4,patron='tta',corrida=1,vuelo=1.25,bajo='locales',marco=(.74,.74,.72),bar=(.68,.68,.66),losa=(.74,.73,.70),toldo=(.012,.085,.036),ptoldo=.3,cerrada=.15,zoc=(.40,.38,.35),alero=.9)),
 ((-3,128),(-20,120),dict(nom='foto2',lay=1,tint=G,rgb=(196, 160, 112),h0=3.7,nf=3,paso=3.3,patron='vtv',bajo='locales',marco=(.74,.74,.72),bar=(.60,.60,.58),losa=(.72,.70,.66),toldo=(.012,.085,.036),ptoldo=.4,zoc=(.40,.38,.35),alero=.4)),
 ((32,95),(50,110),dict(nom='este sur',lay=0,tint=G,rgb=(190, 112, 82),h0=3.75,nf=3,paso=3.4,patron='vtv',bajo='locales',marco=(.72,.72,.70),bar=(.68,.68,.66),losa=(.72,.70,.66),toldo=(.012,.085,.036),ptoldo=.45,zoc=(.36,.35,.33),alero=.5)),
 ((-27,-74),(-50,-92),dict(nom='ladrillo balcones',lay=0,tint=G,rgb=(196, 114, 80),h0=3.9,nf=2,paso=2.9,patron='bb',bajo='locales',marco=(.70,.70,.68),bar=(.02,.02,.022),losa=(.10,.09,.09),ptoldo=0,forj=(.42,.20,.12),zoc=(.45,.42,.38),alero=.65,cornisa=(.40,.22,.14))),
 ((-39,-69),(-50,-92),dict(nom='crema',lay=6,tint=(1.02,.97,.82),h0=3.6,nf=3,paso=3.2,patron='v',bajo='locales',marco=(.45,.30,.20),bar=(.03,.03,.03),zoc=(.10,.42,.16),alero=.15,cornisa=(.62,.60,.52))),
 ((30,-38),(45,-48),dict(nom='norte arganda',lay=6,tint=(1.12,1.0,.80),h0=3.8,nf=2,paso=3.3,patron='bv',bajo='locales',marco=(.70,.70,.68),bar=(.03,.03,.03),losa=(.6,.57,.5),zoc=(.42,.38,.33),alero=.35)),
 ((28,-53),(45,-53),dict(nom='norte blanco',lay=6,tint=(1.1,1.08,1.02),h0=3.7,nf=1,paso=3.0,patron='b',bajo='locales',marco=(.28,.16,.09),bar=(.03,.03,.03),zoc=(.30,.30,.32),alero=.4,cornisa=(.42,.22,.14))),
 ((22,-68),(45,-60),dict(nom='norte albero',lay=2,tint=(1.3,1.0,.62),h0=3.7,nf=1,paso=3.0,patron='bvb',bajo='locales',marco=(.70,.70,.68),bar=(.03,.03,.03),zoc=(.44,.40,.34),alero=.5,cornisa=(.42,.22,.14))),
 ((18,-97),(22,-103),dict(nom='casona',lay=2,tint=(1.2,.86,.66),h0=3.8,nf=1,paso=3.1,patron='b',bajo='locales',marco=(.16,.24,.14),bar=(.03,.03,.03),zoc=(.46,.43,.38),alero=.6,cornisa=(.42,.22,.14))),
 ((-18,-85),(-35,-88),dict(nom='plaza oeste',lay=6,tint=(1.12,.92,.80),h0=3.7,nf=2,paso=3.2,patron='vb',bajo='locales',marco=(.70,.70,.68),bar=(.03,.03,.03),zoc=(.34,.33,.33),alero=.4)),
 ((-59,-38),(-85,-40),dict(nom='ocre',lay=2,tint=(1.15,.88,.62),h0=3.6,nf=2,paso=3.6,patron='a',bajo='ventanas',marco=(.62,.62,.60),bar=(.04,.04,.04),zoc=(.42,.34,.46),alero=.0,cornisa=(.60,.50,.38),paire=.2)),
 ((-55,-30),(-85,-40),dict(nom='ocre',lay=2,tint=(1.15,.88,.62),h0=3.6,nf=1,paso=3.6,patron='a',bajo='ventanas',marco=(.62,.62,.60),bar=(.04,.04,.04),zoc=(.42,.34,.46),alero=.0,cornisa=(.60,.50,.38),paire=.2)),
]
BORRA=[]   # (origen, dirección, normal, largo): franjas de pared antigua que se sustituyen
def libre_de(p): return not len(BT.query(p,predicate='within'))
def caras(pt,cen):
    i=[j for j in BT.query(Point(pt[0],-pt[1]),predicate='within')]
    if not i: print('  sin volumen',pt);return None,[]
    b=B[i[0]];r=np.array(shapely.geometry.polygon.orient(b['p'].simplify(.3),1).exterior.coords);out=[]
    for a,q in zip(r[:-1],r[1:]):
        L=math.dist(a,q)
        if L<1.: continue
        d=(q-a)/L;n=np.array([d[1],-d[0]]);mm=(a+q)/2
        if n@(mm-np.array([cen[0],-cen[1]]))<=0: continue
        t=np.linspace(.04,.96,25);lib=[libre_de(Point(*(a+d*L*w+n*1.3))) for w in t]
        if sum(lib)<8: continue
        w=[t[k] for k in range(25) if lib[k]];t0=0. if w[0]<.05 else w[0];t1=1. if w[-1]>.95 else w[-1]
        out.append((a+d*L*t0,a+d*L*t1,n))
    return b,out
def altura(REAL,a,q,n):
    """cota del tejado junto a la cara (respecto a la base del edificio)"""
    L=math.dist(a,q);d=(q-a)/L;v=[]
    for RE in REAL:
        if 'techo' not in RE: continue
        p=RE['techo'][0];r=np.c_[p[:,0],-p[:,2]]-a;u=r@d;o=r@n;s=(o<.2)&(o>-1.2)&(u>.2)&(u<L-.2);v.append(p[s,1])
    v=np.concatenate(v) if v else np.zeros(0)
    return float(np.median(v)) if len(v)>5 else None
def monta(g,REAL):
    global REAL_
    REAL_=REAL;prep(g);LOC,TER=censo(g['E0'],g['N0']);LT=shapely.STRtree([Point(l[0],l[1]) for l in LOC]);usado=set()
    for pt,cen,s in FICHAS:
        b,C=caras(pt,cen)
        if b is None: continue
        hs=[altura(REAL,*c) for c in C];hv=[(h,math.dist(c[0],c[1])) for h,c in zip(hs,C) if h];H=float(np.median([h for h,l in hv for _ in range(int(l)+1)])) if hv else b['h'];mn=s['h0']+s['nf']*2.75+.3
        print(' ',s['nom'],'caras',[round(math.dist(c[0],c[1]),1) for c in C],'alto',round(H,1),'mín',round(mn,1),'plantas',b['n'])
        if H<mn: s=dict(s,nf=max(1,int((H-.3-s['h0'])/2.75)))
        elif H>s['h0']+s['nf']*3.5+.4: s=dict(s,nf=int(round((H-.35-s['h0'])/3.0)))
        rng=random.Random(h01(s['nom']))
        for a,q,n in C:
            BORRA.append((a,(q-a)/math.dist(a,q),n,math.dist(a,q)));l_=[];S=LineString([a,q])
            for i in LT.query(S.buffer(5)):
                if i not in usado and s['bajo']=='locales': usado.add(i);l_.append((S.project(Point(LOC[i][0],LOC[i][1])),)+LOC[i][2:])
                elif s['bajo']=='arcos': usado.add(i)
            aplica(Z2[zk(*((a+q)/2))],a,q,n,H,b['off'],s,rng,l_)
    municipal();iglesia();suelos();mobiliario(TER);portales(g);escaleras(g);por=asigna(LOC,usado);limpias(por);resto_locales(por);terrazas(TER);arbolado()
def municipal():
    """centro de la Junta: torres ciegas de ladrillo naranja y cuerpo amarillo y rosa con escalera negra"""
    rng=random.Random(5);i=[k for k in BT.query(Point(-25,-60),predicate='dwithin',distance=14) if B[k]['ref'].startswith('7201502VK')]
    if not i: print('  sin junta');return
    b=max((B[k] for k in i),key=lambda b:b['p'].area);r=np.array(shapely.geometry.polygon.orient(Polygon(b['p'].exterior).simplify(.3),1).exterior.coords);LT_=tuple(np.clip(lin((186,108,74))/MED[7],.1,1.98));s=dict(lay=2,tint=(1.25,1.02,.60),marco=(.05,.05,.055),bar=(.03,.03,.03));OFF[0]=b['off'];cb=np.mean(r[:-1],0)
    for a,q in zip(r[:-1],r[1:]):
        L=math.dist(a,q);d=(q-a)/max(L,.01);n=np.array([d[1],-d[0]]);c=(a+q)/2
        if L<.6 or not libre_de(Point(*(c+n*1.2))) or c[0]<-34: continue
        z=Z2[zk(*c)];gm=min(HT(*a),HT(*q))-b['off'];gx=HT(*c)-b['off'];BORRA.append((a,d,n,L))
        if min(math.dist(c,(-12.5,-42)),math.dist(c,(-8,-74)))<7.5:       # torre ciega de ladrillo acanalado
            H=13.5;m=Muro(z,a,q,n,7,LT_,.4);m.pared(0,L,gm-.4,H);m.caja(0,L,gm-.4,gx+.8,0,.05,(.34,.35,.35),'detalle');m.caja(0,L,H,H+.12,-.35,.05,(.55,.30,.19))
            for y in np.arange(gx+1.2,H-.1,.30): m.frente('detalle',0,L,y,y+.045,.012,LI,(.27,.105,.055))
            continue
        H=max(8.0,altura(REAL_,a,q,n) or 8.6);m=Muro(z,a,q,n,2,s['tint'],.3);hu=[]
        for k in range(int(L/1.9)):
            x=1.+k*1.9;hu.append((x,x+.95,gx+5.6,gx+6.6));hueco(m,*hu[-1],s,1,rng.random())
            if k%2==0: hu.append((x,x+1.0,gx+.35,gx+3.6));hueco(m,*hu[-1],s,1,rng.random())
        pared(m,0,L,gx+4.0,H,hu);m.tint=(1.10,.60,.52);pared(m,0,L,gm-.4,gx+4.0,hu);m.caja(0,L,H,H+.12,-.3,.05,(.6,.56,.4));print('  cuerpo municipal',round(L,1),'alto',round(H,1))
        if L>12 and n[0]>.5:
            for k in range(7): m.caja(L-4.2+k*.3,L-1.2,gx,gx+.17*(k+1),0,1.5,(.07,.07,.075),'balcon',bajo=False)
            m.pieza(3,L-4.2,L-1.2,gx+.6,gx+2.0,1.5,(.03,.03,.03))
    OFF[0]=np.nan
TORRE=(58.7,-114.5,math.radians(23.8))
def iglesia():
    """torre de San Pedro ad Vincula: medidas de la malla municipal; huecos, reloj y chapitel de diseño propio"""
    cx,cz,an=TORRE;c0=np.array([cx,-cz]);off=min(HT(cx+u,-cz+v) for u in(-6,6) for v in(-6,6))-.2;OFF[0]=off;z=Z2[zk(*c0)];e=np.array([math.cos(an),math.sin(an)]);f=np.array([-e[1],e[0]])
    PI=(2,(1.02,.90,.72));LA=(0,(1.12,.82,.68));CO=(.50,.44,.36)
    def cuerpo(h,y0,y1,lt,huecos=(),corn=None):
        for k in range(4):
            u=[e,f,-e,-f][k];n=u;d=np.array([-n[1],n[0]]);a=c0+n*h-d*h;q=c0+n*h+d*h;m=Muro(z,a,q,n,lt[0],lt[1],.3);hu=[]
            for (x,w,b,t) in huecos:         # arco de medio punto
                x0,x1=h+x-w/2,h+x+w/2;R=w/2;N=8;ts=np.linspace(0,math.pi,N+1);px=[h+x-R*math.cos(v) for v in ts];py=[t-R+R*math.sin(v) for v in ts];hu.append((x0,x1,b,t))
                for i in range(N): m.cara('muro',[m.p(px[i],py[i],0),m.p(px[i],t,0),m.p(px[i+1],t,0),m.p(px[i+1],py[i+1],0)],(n[0],0,-n[1]),[(0,0),(0,1),(1,1),(1,0)],(lt[0],.3),lt[1]);m.cara('detalle',[m.p(px[i],py[i],.05),m.p(px[i]+(px[i]-h-x)*.25,py[i]+(py[i]-t+R)*.25,.05),m.p(px[i+1]+(px[i+1]-h-x)*.25,py[i+1]+(py[i+1]-t+R)*.25,.05),m.p(px[i+1],py[i+1],.05)],(n[0],0,-n[1]),[(0,0),(0,1),(1,1),(1,0)],LI,CO)
                m.frente('pieza',x0,x1,b,t,-.7,LI,(.035,.03,.03));m.lado('muro',x0,b,t,-.7,0,1,(lt[0],.3),lt[1]);m.lado('muro',x1,b,t,-.7,0,-1,(lt[0],.3),lt[1]);m.plano('detalle',x0-.1,x1+.1,b,-.7,.12,1,LI,CO)
                m.caja(h+x-.28,h+x+.28,t-R-1.0,t-R-.25,-.5,-.1,(.24,.16,.06),'detalle')       # campana
            pared(m,0,2*h,y0,y1,hu)
            for y,al,o in(corn or ()): m.caja(-o,2*h+o,y,y+al,0,o,CO,'pieza')
            yield m,h
    def caraspara(*a): return list(cuerpo(*a))
    caraspara(4.72,-2,19.5,PI,(),((-.2,1.4,.14),(19.1,.5,.28)))
    for m,h in caraspara(4.66,19.5,32.6,LA,((-1.55,1.7,24.2,29.6),(1.55,1.7,24.2,29.6)),((22.4,.3,.18),(31.0,.35,.22),(32.2,.5,.45))):
        for x in(.0,2*h-.7): m.caja(x,x+.7,19.8,32.2,0,.12,PI[1],'muro',(PI[0],.3))
    for m,h in caraspara(3.72,32.6,40.6,LA,(),((33.0,.25,.12),(39.0,.3,.18),(40.2,.45,.42))):
        for x in(.0,2*h-.6): m.caja(x,x+.6,33.2,40.2,0,.1,PI[1],'muro',(PI[0],.3))
        for R,o,c in((1.45,.10,CO),(1.25,.14,(.86,.85,.80))):       # esfera del reloj
            N=20
            for i in range(N):
                t0,t1=i*2*math.pi/N,(i+1)*2*math.pi/N;m.cara('pieza',[m.p(h,36.4,o)]*2+[m.p(h+R*math.sin(t0),36.4+R*math.cos(t0),o),m.p(h+R*math.sin(t1),36.4+R*math.cos(t1),o)],(m.n[0],0,-m.n[1]),[(0,0)]*4,LI,c)
        for t,l,w in((.9,.75,.07),(5.2,1.05,.05)):
            dx,dy=math.sin(t),math.cos(t);m.cara('pieza',[m.p(h-dy*w,36.4+dx*w,.17),m.p(h+dx*l-dy*w*.5,36.4+dy*l+dx*w*.5,.17),m.p(h+dx*l+dy*w*.5,36.4+dy*l-dx*w*.5,.17),m.p(h+dy*w,36.4-dx*w,.17)],(m.n[0],0,-m.n[1]),[(0,0)]*4,LI,(.03,.03,.03))
        for i in range(12): t=i*math.pi/6;x,y=h+1.08*math.sin(t),36.4+1.08*math.cos(t);m.frente('pieza',x-.045,x+.045,y-.07,y+.07,.16,LI,(.03,.03,.03))
    PZ=(.075,.085,.10)            # chapitel de pizarra
    def an_(r,n,g): return [c0+r*(e*math.cos(g+i*2*math.pi/n)+f*math.sin(g+i*2*math.pi/n)) for i in range(n)]
    def tronco(r0,y0,r1,y1,n,g,col):
        A,Bb=an_(r0,n,g),an_(r1,n,g)
        for i in range(n):
            j=(i+1)%n;P=[(A[i][0],y0,-A[i][1]),(Bb[i][0],y1,-Bb[i][1]),(Bb[j][0],y1,-Bb[j][1]),(A[j][0],y0,-A[j][1])];mm=(A[i]+A[j])/2-c0;mm/=np.linalg.norm(mm);s=(r0-r1)/max(.01,y1-y0);v=np.array([mm[0],s,-mm[1]]);v=tuple(v/np.linalg.norm(v))
            o=(0,1,2,0,2,3);z.add('pieza',[P[w] for w in o],[v]*6,[(0,0)]*6,[LI]*6,[col]*6)
    q=math.pi/4
    tronco(3.95*1.414,40.7,2.5*1.414,43.0,4,q,PZ);tronco(2.45,42.6,2.35,45.0,8,q/2,(.14,.13,.13));tronco(2.65,45.0,1.25,46.9,8,q/2,PZ);tronco(1.3,46.9,.09,54.2,8,q/2,PZ);tronco(.09,54.0,.32,54.3,8,0,(.35,.28,.12));tronco(.32,54.3,.05,54.7,8,0,(.35,.28,.12))
    m=Muro(z,c0-e*.5-f*.02,c0+e*.5-f*.02,-f,0,G,.3);m.caja(.46,.54,54.6,56.4,-.04,.04,(.05,.05,.05));m.caja(.1,.9,55.6,55.7,-.04,.04,(.05,.05,.05))
    # hastial curvo junto a la torre
    i=[k for k in BT.query(Point(75,105),predicate='within')]
    if i:
        b=max((B[k] for k in i),key=lambda b:b['p'].area);r=np.array(shapely.geometry.polygon.orient(b['p'].simplify(.3),1).exterior.coords);mej=None
        for a,q_ in zip(r[:-1],r[1:]):
            L=math.dist(a,q_);d=(q_-a)/max(L,.01);n=np.array([d[1],-d[0]]);c=(a+q_)/2
            if L>8 and n[0]<-.2 and math.dist(c,(62,100))<22 and (mej is None or L>mej[0]): mej=(L,a,q_,n,d)
        if mej:
            L,a,q_,n,d=mej;x0=4.8*0;H=11.2;OC=dict(lay=2,tint=(1.2,.92,.58),marco=(.10,.08,.07),bar=(.03,.03,.03));OFF[0]=b['off'];m=Muro(Z2[zk(*((a+q_)/2))],a,q_,n,2,OC['tint'],.3);BORRA.append((a,d,n,L));gm=min(HT(*a),HT(*q_))-b['off'];g=HT(*((a+q_)/2))-b['off'];hu=[]
            print('  hastial',round(L,1),a.round(1),q_.round(1))
            for x in np.linspace(2.4,L-2.4,max(2,int(L/4.5))): hu.append((x-.55,x+.55,g+5.2,g+7.2));hueco(m,*hu[-1],OC,1,.3,fo=.35);m.caja(x-.75,x+.75,g+4.95,g+5.2,0,.1,(.40,.17,.10),'detalle');m.caja(x-.75,x+.75,g+7.2,g+7.45,0,.1,(.40,.17,.10),'detalle')
            x=L*.5;hu.append((x-1.1,x+1.1,g,g+3.3));hueco(m,*hu[-1],OC,5,.4,fo=.5);pared(m,0,L,gm-.4,H,hu)
            for x in(0,L-.7): m.caja(x,x+.7,gm-.4,H,0,.1,(1.1,.78,.62),'muro',(0,.3))
            m.caja(0,L,H-.1,H+.3,-.4,.35,(.42,.19,.11));W=min(L,15)/2;cx_=L/2
            pf=[(1,0),(.96,.9),(.84,1.35),(.72,1.5),(.68,2.3),(.60,3.0),(.48,3.4),(.40,3.5),(.37,4.2),(.28,4.8),(.12,5.15),(0,5.2)];P=[(cx_-W*u,H+.3+v) for u,v in pf]+[(cx_+W*u,H+.3+v) for u,v in pf[::-1][1:]]
            for (p0,v0),(p1,v1) in zip(P[:-1],P[1:]):
                if p1-p0>1e-3:
                    for o,sg in((0,1),(-.45,-1)):
                        Q=[m.p(p0,H+.2,o),m.p(p0,v0,o),m.p(p1,v1,o),m.p(p1,H+.2,o)];Q=Q if sg>0 else Q[::-1];m.cara('muro',Q,(sg*n[0],0,-sg*n[1]),[(0,0)]*4,(2,.3),OC['tint'])
                dd=np.array([p1-p0,v1-v0]);dd/=np.linalg.norm(dd);nn=(-d[0]*dd[1],dd[0],d[1]*dd[1]);m.cara('pieza',[m.p(p0,v0,.12),m.p(p0,v0,-.5),m.p(p1,v1,-.5),m.p(p1,v1,.12)],nn,[(0,0)]*4,LI,(.42,.19,.11));m.cara('pieza',[m.p(p0,v0-.3,.12),m.p(p0,v0,.12),m.p(p1,v1,.12),m.p(p1,v1-.3,.12)],(n[0],0,-n[1]),[(0,0)]*4,LI,(.42,.19,.11))
            N=14
            for i in range(N): t0,t1=i*2*math.pi/N,(i+1)*2*math.pi/N;yc=H+2.6;[m.cara('pieza',[m.p(cx_,yc,o)]*2+[m.p(cx_+R*math.sin(t0),yc+R*math.cos(t0),o),m.p(cx_+R*math.sin(t1),yc+R*math.cos(t1),o)],(n[0],0,-n[1]),[(0,0)]*4,LI,c) for R,o,c in((.95,.05,(.42,.19,.11)),(.68,.08,(.03,.035,.04)))]
    OFF[0]=np.nan
# ---------------------------------------------------------------- suelo, árboles y mobiliario
def paseo():
    l=[c for c in calles if c['nom']=='Paseo de Federico García Lorca' and c['t'].get('surface')=='sett']
    l.sort(key=lambda c:-max(p[1] for p in c['L'].coords));return l[0]
def hacia_sur(L): return L if L.coords[0][1]>L.coords[-1][1] else LineString(L.coords[::-1])
def suelos():
    global PA,REG
    c=paseo();L=hacia_sur(c['L']);PA=(L,c['W']);print('  paseo',round(L.length),'m ancho',c['W'],L.coords[0],L.coords[-1])
    calz=unary_union([CB[i] for i in CBT.query(box(-120,-200,120,200))]);ed=unary_union([BP[i].buffer(.02) for i in BT.query(box(-120,-200,120,200))]);fuera=calz.union(ed)
    ped=[g for g,t in areas if t.get('highway')=='pedestrian' and t.get('area')=='yes' and g.distance(Point(0,20))<75]
    norte=unary_union(ped).difference(fuera);sur=Y([(-14,5),(29,5),(33,140),(1,140),(-6,20)]).difference(fuera).difference(norte)
    camas=[]
    for x,zz,a,b in((12.6,13.5,3.6,6.2),(13.2,24.5,3.0,3.6),(12.4,33.0,3.8,3.0),(14.5,46.5,2.4,2.4)): camas.append(shapely.affinity.scale(Point(x,-zz).buffer(1,16),a,b))
    CA=unary_union(camas).difference(fuera);sur=sur.difference(CA)
    rot=Y([(1,60),(26,58),(26,68),(1,70)]).intersection(sur)
    pav(norte,0);pav(sur,4);pav(CA,6,.05)
    peat=Y([(-16,20),(-9,27),(-14,34),(-58,66),(-66,57)]).difference(fuera);pav(peat,2)
    oeste=Y([(-32,-30),(-20,-30),(-4,24),(0,60),(3,92),(4,140),(-3,140),(-8,24)]).difference(fuera).difference(norte).difference(sur).difference(peat);pav(oeste,7)
    D=lambda z:L.project(LineString([(-300,-z),(300,-z)]).intersection(L).representative_point())
    calzada(L,c['W'],D(-17),D(165),((D(-17),D(-12)),(D(20),D(29)),(D(69),D(79)),(D(100),D(104))))
    for g in(CA.geoms if hasattr(CA,'geoms') else [CA]):
        r=g.exterior;k=max(6,int(r.length));P=[r.interpolate(i/k,normalized=True) for i in range(k)]
        for i,p in enumerate(P): q=P[(i+1)%k];inst('alcorque',(p.x+q.x)/2,-(p.y+q.y)/2,math.atan2(q.y-p.y,q.x-p.x),math.dist((p.x,p.y),(q.x,q.y)))
        zz=Z2[zk(g.centroid.x,g.centroid.y)]
        for i in range(0,k,3):
            p=g.buffer(-.7).exterior.interpolate(i/k,normalized=True);inst('seto_bola',p.x,-p.y,i,.75+.4*h01((p.x,1)))
def lado(d,o):
    L=PA[0];p=L.interpolate(d);a=L.interpolate(max(0,d-.6));b=L.interpolate(min(L.length,d+.6));l=math.dist((a.x,a.y),(b.x,b.y));ux,uy=(b.x-a.x)/l,(b.y-a.y)/l
    return p.x-uy*o,p.y+ux*o,math.atan2(uy,ux)          # o>0: izquierda al ir al sur = este
def mobiliario(TER):
    W=PA[1]/2;L=PA[0];FIN=205.;zd=lambda d:-L.interpolate(d).y
    corte=lambda z:20<z<29.5 or 68<z<80 or 100<z<104          # pasos a pie
    for d in np.arange(3,FIN,2.):
        x,y,t=lado(d,W+.22);z=-y
        if not corte(z) and z>-18:
            inst('vallita',x,z,t);a=lado(d-1,W+.95);b=lado(d+1,W+.95)
            if z<66 or z%24>9: caja(Z2[zk(x,y)],'seto',[a[:2],b[:2]],1.05,HA-.05,HA+.80,0,(.5,.55,.42))
    for d in np.arange(3,FIN,1.75):
        x,y,t=lado(d,-W-.3)
        if -y>20 and len(CBT.query(Point(x,y),predicate='within'))==0: inst('bolardo',x,-y)
        x,y,t=lado(d,W+.3)
        if corte(-y) and len(CBT.query(Point(x,y),predicate='within'))==0: inst('bolardo',x,-y)
    for d in np.arange(24,FIN,17.):
        x,y,t=lado(d,-W-.75);inst('fernandina',x,-y,t)
        x,y,t=lado(d+8.5,W+2.2);inst('fernandina',x,-y,t)
    for x,z in((-3,-26),(8,-24),(20,-24),(-7,-4),(4,-6),(20,-2),(5,12),(6,28),(22,46),(-14,-47),(-6,-37),(7,-35),(13,-50),(-22,-57),(-12,-63),(14,-66),(-41,-50),(-52,-40),(-10,-78),(12,-74),(-2,-96)): inst('fernandina',x,z)
    rP=.79;inst('templete',.9,-46.8,rP);inst('prensa',-10.6,-50.2,-.62);inst('quiosco',17.5,50,-.35);inst('ascensor',4.2,-19,.35);inst('carpa',2.3,-58.3,-.62);inst('carpa',-13.3,-73,1.30,.92)
    Z2[zk(-10.6,50.2)].rot.append(('texto','Prensa El Chotis',-10.6+1.70*math.sin(-.62),2.68,-50.2+1.70*math.cos(-.62),-.62))
    for i in range(12): inst('bici',-9.6+i*.72*math.cos(.31),-10.6+i*.72*math.sin(.31),.0-.31)
    for x,z,r in((-17.5,-62.5,.6),(-15.5,-61.3,.6),(-12.5,-61.5,.3),(-9.5,-60.8,.2),(-5.5,-62.5,-.6),(8.5,-52,1.),(10,-55,1.),(6.8,-62,.2),(-25.5,-6.5,1.27),(-24.4,-2.9,1.27),(-23.3,.7,1.27)):
        if libre_de(Point(x,-z).buffer(.6)): inst('jardinera',x,z,r)
    for x,z,r in((-14.5,-24.5,.45),(22.5,-20.5,0),(-3.,31.2,1.5),(-47,-51.5,.8)): inst('mupi',x,z,r)
    for i in range(3): inst('cubo',.6+i*1.26,29.6-.2*i,-.12,sd=(.4,.9,.1)[i])
    for x,z,r in((23.1,27.7,-1.57),(23.2,10,-1.57),(6.2,8,1.57),(6.4,20,1.57),(4.8,42,1.4),(10,42,-1.4),(-8,38,1.57),(-7,46,1.57),(-6,52,1.57),(16,66.5,3.1),(12,90,1.5),(13.5,106,1.5),(14,118,1.5),(-36,38.5,2.5),(-27,32,2.5),(-14,-57,.6),(-4,-76,.2),(3,-72,.4),(17,-60,-1.6)):
        if libre_de(Point(x,-z).buffer(.5)): inst('banco',x,z,r)
    for x,z in((-1,8),(18,-14),(-8,-56),(21,34),(7,64),(-9,31)): inst('papelera',x,z)
    x,y,t=lado(24,-W-.6);inst('noaparcar',x,-y,3.1);x,y,t=lado(88,-W-.6);inst('noaparcar',x,-y,3.1);x,y,t=lado(142,-W-.7);inst('prohibido',x,-y,0)
    for i,(x,z) in enumerate(((-19.4,-44.7),(-13.2,-40.6),(-7.,-37.2),(-1.6,-34.8),(4.2,-33.6))): Z2[zk(x,-z)].i['taxi'].append((x,0,z,1.05+.09*i+math.pi*0,1.,.5))
    for i in range(7):
        x,z=(12+(i%3)*2.6,51.5+(i//3)*2.7) if i<0 else (18.6+(i%3)*2.3,69.6+(i//3)*2.6)
        if libre_de(Point(x,-z).buffer(1.1)) and not len(CBT.query(Point(x,-z),predicate='dwithin',distance=1.2)): inst('mesa',x,z,i*.7);(i%3==1) and inst('sombrilla',x,z,0,1.,sd=.2)
    for x,z in((6.5,-61),(4,-64),(8.2,-57),(-8.5,-71),(-9.2,-74.5),(-15,-66)): inst('mesa',x,z,x);inst('sombrilla',x,z,0,1.,sd=.8)
def cerca_plaza(x,y): return -32<x<36 and -140<y<100
PORT=collections.defaultdict(list)
HECHAS=set()
LAD=[(178,104,78),(196,122,88),(152,90,70),(206,142,102),(170,98,84),(210,168,126),(188,132,106),(162,112,92)]
REV=[(236,230,214),(228,214,188),(222,198,154),(214,182,150),(230,222,204),(208,207,202),(192,190,184),(226,198,180),(240,238,230),(200,176,150)]
def srgb(v): v=np.clip(np.asarray(v,float),0,1);return 255*np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
def lab_(c): c=np.asarray(c,float);l=c.mean();return np.array([l*.45,(c[0]-c[2])*1.3,(c[1]-(c[0]+c[2])/2)*1.6])
def limpias(por):
    """vuelve a trazar cada fachada del 28031 y el 28051 (sin Santa Eugenia): parte de las ventanas, terrazas y toldos leídos en la malla
    municipal, los ordena por plantas y columnas y los construye limpios"""
    import pickle,os
    D='/home/claude/datos/';cp=json.load(open(D+'codigos_postales_AVM.json'));ba=json.load(open(D+'Barrios_shp.json'));pg=lambda rs:unary_union([Polygon(q).buffer(0) for q in rs])
    zo=unary_union([pg(r_) for a,r_ in cp if a['COD_POSTAL'] in('28031','28051')]).difference(unary_union([pg(r_) for a,r_ in ba if a['COD_BAR']=='182']));shapely.prepare(zo)
    J=[j for j,f in enumerate(fach) if f[4]>2.2 and zo.contains(Point(f[0])) and not en_borra(np.asarray(f[0]))];print('  fachadas en zona',len(J),'de',len(fach))
    A=np.array([fach[j][1] for j in J],float);Q=np.array([fach[j][2] for j in J],float);LL=np.hypot(*(Q-A).T);T_=(Q-A)/LL[:,None];N_=np.array([fach[j][3] for j in J],float)
    S=shapely.STRtree([Polygon([a_-n_*.6,q_-n_*.6,q_+n_*1.9,a_+n_*1.9]) for a_,q_,n_ in zip(A,Q,N_)]);W=collections.defaultdict(list);TE=collections.defaultdict(list);TO=collections.defaultdict(list);TOP=collections.defaultdict(list);COL=collections.defaultdict(lambda:collections.defaultdict(float));CE=collections.Counter()
    pares=lambda k:f"/home/claude/datos/real/{k[0]}_{k[1]}.pkl"
    est={};n=collections.Counter();import shutil;shutil.rmtree('/tmp/fz',ignore_errors=True);os.makedirs('/tmp/fz')
    def estilo(ref,pl):
        if ref in est: return est[ref]
        rng=random.Random(h01(ref));C=COL.get(ref);lad=False;rgb=rng.choice(REV)
        if C:
            t=sum(C.values());rgbm=sum(srgb(np.asarray(c)*MED[l])*w for (l,c),w in C.items())/t;lb=sum(w for (l,c),w in C.items() if l in(0,1,5,7))/t;sat=(rgbm.max()-rgbm.min())/max(1,rgbm.max());lad=lb>.5 or sat>.30
            pal=LAD if lad else REV;rgbm=rgbm if lad else np.clip(rgbm.mean()+(rgbm-rgbm.mean())*1.7,0,255);d=lab_(rgbm);d_=[np.linalg.norm(lab_(c)-d)+rng.random()*4 for c in pal];rgb=pal[int(np.argmin(d_))]
        ll=collections.Counter()
        for (l_,c_),w_ in (C or {}).items(): ll[l_]+=w_
        l=(max((q for q in ll if q in(0,1,5,7)),key=lambda q:ll[q],default=1) if lad else rng.choice([2,6,2]))
        if lad and l in(0,5) and rng.random()<.6: l=1
        os_=rng.random()<.45
        s=dict(lay=l,tint=tuple(np.clip(lin(rgb)/MED[l],.1,1.98)),marco=(.74,.74,.72) if not os_ else rng.choice([(.10,.08,.07),(.16,.17,.18),(.30,.18,.10)]),per=rng.choice([(.74,.73,.69),(.66,.62,.54),(.40,.25,.15),(.78,.78,.76)]),bar=rng.choice([(.035,.035,.04),(.035,.035,.04),(.62,.62,.60),(.05,.12,.09)]),losa=rng.choice([(.66,.64,.60),(.58,.56,.52),(.72,.70,.67)]),alf=(.60,.58,.54),cornisa=rng.choice([(.60,.58,.53),(.50,.47,.43)]),solido=None)
        c2=rng.choice([(168,163,152),(150,146,138),(188,172,148),(134,130,124),(196,190,178)]);s['b_lay'],s['b_tint']=(3,tuple(np.clip(lin(c2)/MED[3],.1,1.98))) if pl>=4 or not lad else (s['lay'],s['tint']);s['forj']=rng.choice([None,(.62,.60,.55),(.56,.54,.50)]) if pl>=4 else None;s['toldo']=rng.choice([(.012,.085,.036)]*3+[(.33,.05,.03),(.45,.33,.16),(.03,.07,.20)]);est[ref]=s;return s
    IX={tuple(np.round(fach[j][0],2)):j for j in J}
    for k in sorted({zk(*fach[j][0]) for j in J}|{(x+u,y+v) for x,y in {zk(*fach[j][0]) for j in J} for u in(-1,0,1) for v in(-1,0,1)}):
        if not os.path.exists(pares(k)): continue
        d_=pickle.load(open(pares(k),'rb'));M=d_['m'];Jk=[IX[w] for w in (tuple(np.round(f[0],2)) for f in d_['f']) if w in IX]
        if not Jk: continue
        for v_ in(W,TE,TO,TOP,COL,CE): v_.clear()
        for q in('pieza','balcon','foto','muro'):
            if q not in M: continue
            v=M[q];P=v[0].reshape(-1,3,3);nn=v[1].reshape(-1,3,3)[:,0];u2=v[3].reshape(-1,3,2)[:,0];co=v[4].reshape(-1,3,3)[:,0];mi_,ma_=P.min(1),P.max(1);c=(mi_+ma_)/2;du=np.zeros(len(P),bool);du[1:]=(abs(mi_[1:]-mi_[:-1])+abs(ma_[1:]-ma_[:-1])).sum(1)<1e-3
            s=(abs(nn[:,1])<.3)|((q=='pieza')&(np.floor(u2[:,0])==4));s&=~du;I=np.nonzero(s)[0];ii,jj=S.query(shapely.points(c[I,0],-c[I,2]),predicate='within');ii=I[ii];ok=(nn[ii,0]*N_[jj,0]-nn[ii,2]*N_[jj,1])>(.92 if q!='pieza' else .3);ii,jj=ii[ok],jj[ok]
            XY=np.stack([P[ii,:,0],-P[ii,:,2]],-1)-A[jj][:,None];x=(XY*T_[jj][:,None]).sum(-1);o=(XY*N_[jj][:,None]).sum(-1);y=P[ii,:,1];x0,x1,y0,y1,om=x.min(1),x.max(1),y.min(1),y.max(1),o.mean(1);t=np.floor(u2[ii,0]).astype(int)
            for w in range(len(ii)):
                e=J[jj[w]];an,al=x1[w]-x0[w],y1[w]-y0[w]
                if q in('foto','muro'):
                    if abs(om[w])<.25: TOP[e].append((float(x0[w]),float(x1[w]),float(y1[w])));l_=int(u2[ii[w],0])%16%8;COL[B[fach[e][5]]['ref'][:14]][(l_,tuple(np.round(co[ii[w]],2)))]+=an*al
                elif q=='pieza':
                    if t[w]==1 and om[w]<.02 and .35<an<3.6 and al>.5: W[e].append((float(x0[w]),float(x1[w]),float(y0[w]),float(y1[w])))
                    elif t[w]==1 and om[w]>.3: TE[e].append((float(x0[w]),float(x1[w]),float(y0[w])-.95,1));CE[e]+=1
                    elif t[w]==3 and an>.8: TE[e].append((float(x0[w]),float(x1[w]),float(y0[w]),0,float(om[w])))
                    elif t[w]==4 and al>.3: TO[e].append(co[ii[w]])
                elif q=='balcon' and .85<al<1.12 and om[w]>.35 and an>1.: TE[e].append((float(x0[w]),float(x1[w]),float(y0[w]),2,float(om[w]),co[ii[w]]))
        zf=Zona()
        for j in dict.fromkeys(Jk):
            c,a,b,nor,L,bi=fach[j];a=np.asarray(a,float);b=np.asarray(b,float);bl=B[bi];off=bl['off'];tp=TOP.get(j)
            if not tp: n['sin pared']+=1;continue
            xs=np.linspace(.3,L-.3,7);pr=[max([y for x0,x1,y in tp if x0-.05<=x<=x1+.05] or [0]) for x in xs];H=float(np.median(pr))
            if max(pr)-min(p_ for p_ in pr if p_>0 or 1)>1.3 or H<4.6: n['perfil irregular o bajo']+=1;continue
            ref=bl['ref'][:14];g=lambda x:min(2.2,max(-2.5,HT(*(a+(b-a)*x/L+np.asarray(nor)*.4))-off));g0=max(0.,g(L/2));pl=max(2,int(bl['n'] or 2));cen=np.asarray(c);frente=len(CBT.query(Point(*(cen+np.asarray(nor)*8)),predicate='dwithin',distance=9))>0
            h0=g0+(3.45 if pl>=3 else 3.1);nf=pl-1;fh=(H-.3-h0)/nf
            if not 2.5<=fh<=3.6: nf=max(1,round((H-.3-h0)/2.95));fh=(H-.3-h0)/nf
            if fh<2.2: h0=g0+2.7;fh=(H-.3-h0)/nf
            if fh<2.2 or fh>4.6: n['alturas raras']+=1;continue
            s=estilo(ref,pl);rng=random.Random(h01((j,'f')));fl=lambda y:int((y-h0)//fh)
            def grupos(l,sep):         # agrupa por columna: (centro, ancho, plantas distintas)
                G_=[]
                for e in sorted(l):
                    if G_ and e[0]-G_[-1][-1][0]<sep: G_[-1].append(e)
                    else: G_.append([e])
                return [(float(np.median([e[0] for e in q])),float(np.median([e[1] for e in q])),len({e[2] for e in q}),q) for q in G_]
            te=[((e[0]+e[1])/2,min(e[1]-e[0],L),fl(e[2]+.6),e) for e in TE.get(j,()) if 0<=fl(e[2]+.6)<nf];wi=[((e[0]+e[1])/2,e[1]-e[0],fl((e[2]+e[3])/2),e[3]-e[2]) for e in W.get(j,()) if 0<=fl((e[2]+e[3])/2)<nf]
            # las hojas de un acristalamiento se funden en su terraza
            fu=collections.defaultdict(list)
            for e in te: fu[e[2]].append((e[0]-e[1]/2,e[0]+e[1]/2,e[3]))
            te=[]
            for f,l in fu.items():
                l.sort(key=lambda e:e[0]);cu=[*l[0]]
                for x0,x1,e in l[1:]:
                    if x0<cu[1]+.12: cu[1]=max(cu[1],x1)
                    else: te.append(((cu[0]+cu[1])/2,cu[1]-cu[0],f,cu[2]));cu=[x0,x1,e]
                te.append(((cu[0]+cu[1])/2,cu[1]-cu[0],f,cu[2]))
            mi=1 if nf<=2 else max(2,.28*nf);cols=[];oc=[]
            cab=lambda x0,x1,gp:x0>.1 and x1<L-.1 and all(x1<u-gp or x0>v+gp for u,v in oc)
            for x,w,k_,q in sorted(grupos(te,1.3),key=lambda e:(-e[2],-e[1])):
                w=min(max(w,1.5),9.);x=min(max(x,w/2+.12),L-w/2-.12)
                if k_>=mi and w<L-.2 and cab(x-w/2,x+w/2,.25): oc.append((x-w/2,x+w/2));cols.append((x,w,'t',sum(e[3][3]==1 for e in q)/len(q),[e[3][5] for e in q if e[3][3]==2]))
            gv=grupos(wi,.75)
            for x,w,k_,q in sorted(gv,key=lambda e:(-e[2],-e[1])):
                al=float(np.median([e[3] for e in q]));w=.7 if w<.85 else min(2.2,max(1.3 if nf>=4 else 1.05,round(w/.15)*.15))
                if k_>=mi and cab(x-w/2,x+w/2,.42): oc.append((x-w/2,x+w/2));cols.append((x,w,'b' if al>1.9 and w<1.8 else 'v',0,[]))
            den=len(wi)+len(te)
            if not frente and den<.1*nf*L/3.2: n['medianera']+=1;continue
            base=[c_ for c_ in cols if c_[2]!='t'];tw=base[0][1] if base else (1.35 if L>3 else 1.05);tw=min(max(tw,1.05),1.8)
            lib=[];x=0.
            for u,v in sorted(oc)+[(L,L)]: lib.append((x,u));x=max(x,v)
            for u,v in lib:          # huecos sin leer (árboles, sombras): se completan con el ritmo de la casa
                d=v-u
                if d>4.7 and (frente or den):
                    k_=int(d/3.35) or 1
                    for i in range(k_):
                        x=u+d*(i+.5)/k_
                        if cab(x-tw/2,x+tw/2,.4): cols.append((x,tw,'v',0,[]))
            if not cols and L>2.6 and frente:
                k_=max(1,int(L/3.3));cols=[((i+.5)*L/k_,min(1.35,L/k_-.6),'v',0,[]) for i in range(k_)]
            z=zf;m=Muro(z,a,b,nor,s['lay'],s['tint'],h01(ref)*.9+.05);OFF[0]=off;hu=[];gm=min(g(x) for x in np.linspace(0,L,5));ptol=min(.6,len(TO.get(j,()))/2/max(1,len([c_ for c_ in cols if c_[2]=='t'])*nf or len(cols)*nf))
            for x,w,t,ce,so in cols:
                sol=None
                if so: q=srgb(np.median(np.array(so),0));sol=tuple(np.clip(np.median(np.array(so),0),.05,.8)) if q.max()>70 else None
                for f in range(nf):
                    y=h0+f*fh;sd=rng.random();per=rng.choice([0,0,.35,.35,.6,1.])
                    if t=='t':
                        x0,x1=x-w/2,x+w/2;pw=min(2.1,w-.5);r_=(x-pw/2,x+pw/2,y+.04,min(y+2.2,y+fh-.3));hu.append(r_);hueco(m,*r_,s,1,sd,per if per<.7 else 0);dep=1.0;m.caja(x0,x1,y-.17,y,0,dep,s['losa'])
                        if rng.random()<ce*.8+.04:
                            m.caja(x0,x1,y,y+.95,dep-.08,dep,sol or s['losa']);k_=max(1,round(w/1.15))
                            for i in range(k_): m.pieza(1,x0+w*i/k_,x0+w*(i+1)/k_,y+.95,y+fh-.19,dep-.03,(.72,.72,.70),rng.random())
                            for x_,sg in((x0,-1),(x1,1)): m.lado('balcon',x_,y,y+.95,0,dep,sg,LI,sol or s['losa']);m.lado('balcon',x_,y+.95,y+fh-.19,0,dep,sg,(1.05+.9*rng.random(),math.floor(dep*100)+min(.99,(fh-1.1)/10)),(.7,.7,.68))
                        else:
                            if sol: m.caja(x0,x1,y,y+.98,dep-.09,dep,sol);[m.lado('balcon',x_,y,y+.98,0,dep,sg,LI,sol) for x_,sg in((x0,-1),(x1,1))]
                            else: baranda(m,x0,x1,y,dep-.04,s['bar'])
                            if rng.random()<max(ptol,.12): toldo(m,x0+.04,x1-.04,y+fh-.21,dep+.12,s['toldo'],rng)
                        if f==nf-1: m.caja(x0,x1,y+fh-.17,y+fh,0,dep,s['losa'])
                    else:
                        if t=='b': y0,y1=y+.05,y+2.2
                        elif w<.85: y0,y1=y+1.15,y+2.1
                        else: y0,y1=y+.92,y+2.25
                        y1=min(y1,y+fh-.25);r_=(x-w/2,x+w/2,y0,y1);hu.append(r_);hueco(m,*r_,s,1,sd,per)
                        if t=='b': m.caja(r_[0]-.15,r_[1]+.15,y-.1,y,0,.34,s['losa']);baranda(m,r_[0]-.13,r_[1]+.13,y,.3,s['bar'])
                        else: m.caja(r_[0]-.05,r_[1]+.05,y0-.07,y0,0,.07,s['alf'],'detalle')
            # planta baja
            ho=[];sh=sorted(por.pop(j,[]));po=[x for x in PORT.get(j,()) if .9<x<L-.9];ms=Muro(z,a,b,nor,s['b_lay'],s['b_tint'],h01(ref)*.9+.05);sb=dict(s,lay=s['b_lay'],tint=s['b_tint']);ocu=[(x-.95,x+.95) for x in po]
            for x in po:
                gx=g(x);w=rng.choice([.6,.7,.8]);r_=(x-w,x+w,gx+.1,gx+2.35);hueco(ms,*r_,sb,5,rng.random(),fo=.35);ho.append(r_);ms.caja(x-w-.1,x+w+.1,gx-.3,gx+.1,-.35,.32,(.46,.45,.43),'pieza')
                if pl>=4 and rng.random()<.7: ms.caja(x-w-.5,x+w+.5,gx+2.62,gx+2.76,0,.9,s['losa'],'pieza')
            k_=max(1,round(L/4.3));w=L/k_;sl=[];co_=bool(sh)
            for i in range(k_):
                x0,x1=i*w+.22,(i+1)*w-.22
                for u,v in ocu:
                    if u<x1 and v>x0: x0,x1=(v,x1) if x1-v>u-x0 else (x0,u)
                if x1-x0>1.3: sl.append((x0,x1))
            us={}
            for l in sh:
                li=[i for i in range(len(sl)) if i not in us]
                if li: us[min(li,key=lambda i:abs((sl[i][0]+sl[i][1])/2-l[0]))]=l
            for i,(x0,x1) in enumerate(sl):
                x=(x0+x1)/2;gx=g(x);l=us.get(i)
                if l or (co_ and len(sh)>=2 and frente and rng.random()<.5):
                    l=l or ((0,)+inventa(rng));w2=min(x1-x0,4.2);u,v=x-w2/2,x+w2/2;frente_local(ms,u,v,gx,l[1],l[2],l[3],rng,off,sb);OFF[0]=off;ho.append((u,v,gx,gx+2.62))
                else:
                    q=2 if x1-x0>3. else 1
                    for i_ in range(q):
                        xc=x0+(x1-x0)*(i_+.5)/q;r_=(xc-.55,xc+.55,gx+1.15,min(gx+2.35,h0-.3));hueco(ms,*r_,sb,1,rng.random(),rng.choice([0,.6,1.]));ho.append(r_);ms.pieza(3,r_[0]-.03,r_[1]+.03,r_[2]-.03,r_[3]+.03,.05,(.05,.05,.055))
            pared(ms,0,L,gm-.4,h0,ho);pared(m,0,L,h0,H,hu)
            if s['b_lay']!=s['lay'] or s['forj']: m.caja(0,L,h0-.12,h0+.1,0,.05,s['losa'],'detalle')
            if s['forj'] and nf>=3:
                for f in range(1,nf): m.caja(0,L,h0+f*fh-.12,h0+f*fh+.08,0,.03,s['forj'],'detalle')
            al=.35 if L>1.5 else .1;m.caja(0,L,H-.14,H+.06,-.25,al,s['cornisa']);OFF[0]=np.nan;HECHAS.add(j);BORRA.append((a,(b-a)/L,np.asarray(nor,float),L));n['trazadas']+=1;n['ventanas']+=len([1 for c_ in cols if c_[2]!='t'])*nf;n['terrazas']+=len([1 for c_ in cols if c_[2]=='t'])*nf
        pickle.dump({q:tuple(np.array(v[w],np.float32) for w in range(6)) for q,v in zf.m.items() if len(v[0])},open(f'/tmp/fz/{k[0]}_{k[1]}.pkl','wb'),4)
    dibuja_portales([j for j in PORT if j not in HECHAS]);print('  fachadas en limpio',dict(n))
def en_borra(c): return any(abs((c-A)@N)<.6 and -.2<(c-A)@D<LL+.2 for A,D,N,LL in BORRA)
def portales(g):
    """puertas de portal en su punto real (entradas y números del mapa), con peldaño, marco y marquesina"""
    FC=shapely.STRtree([LineString([f[1],f[2]]) for f in fach]);P=g['P'];L_=[]
    for n,t in g['tn'].items():
        if n not in P: continue
        if t.get('entrance') in('yes','main','staircase','secondary'): L_.append((0,P[n],3.))
        elif 'addr:housenumber' in t and not any(k in t for k in('shop','amenity','office')): L_.append((1,P[n],5.))
    n=0;nn=0
    for o,q,dm in sorted(L_,key=lambda v:(v[0],v[1])):
        j=FC.query_nearest(Point(q),max_distance=dm)
        if not len(j): continue
        j=int(j[0]);c,a,b,nor,L,bi=fach[j];a=np.asarray(a);b=np.asarray(b)
        if L<2.4 or en_borra(np.asarray(c)): continue
        x=LineString([a,b]).project(Point(q));x=min(max(x,.95),L-.95)
        if any(abs(x-u)<(2.4 if o==0 else 7.) for u in PORT[j]): continue
        p=a+(b-a)*x/L
        if not libre_de(Point(*(p+np.asarray(nor)*1.))): continue
        off=B[bi]['off'];gx=HT(*(p+np.asarray(nor)*.5))-off
        if gx<-3 or gx>2.5: continue
        PORT[j].append(x);n+=1;nn+=o==0
    print('  portales',n,'con entrada exacta',nn)
def dibuja_portales(js):
    for j in js:
      c,a,b,nor,L,bi=fach[j];a=np.asarray(a);b=np.asarray(b)
      for x in PORT[j]:
        p=a+(b-a)*x/L;off=B[bi]['off'];gx=HT(*(p+np.asarray(nor)*.5))-off;rng=random.Random(h01((j,x)));m=Muro(Z2[zk(*c)],a,b,nor,0,G,.3);OFF[0]=off;w=rng.choice([.55,.62,.75]);c_=rng.choice([(.07,.07,.075),(.12,.075,.045),(.33,.34,.35),(.05,.10,.07)]);mr=rng.choice([(.40,.38,.35),(.28,.27,.26),(.48,.45,.40)])
        for u,v in((x-w-.2,x-w),(x+w,x+w+.2)): m.caja(u,v,gx-.2,gx+2.45,0,.13,mr,'pieza',bajo=False)
        m.caja(x-w-.2,x+w+.2,gx+2.3,gx+2.5,0,.13,mr,'pieza');m.pieza(5,x-w,x+w,gx+.12,gx+2.3,.09,c_,rng.random());m.caja(x-w-.1,x+w+.1,gx-.2,gx+.12,0,.38,(.46,.45,.43),'pieza',bajo=False)
        if L>8 and rng.random()<.45: m.caja(x-w-.45,x+w+.45,gx+2.62,gx+2.74,0,.85,(.52,.50,.47),'pieza')
        OFF[0]=np.nan
def escaleras(g):
    """escaleras de la calle: peldaños según el desnivel real y barandilla a los lados"""
    n=0
    for ns,t in g['ways'].values():
        if t.get('highway')!='steps' or t.get('layer','0').startswith('-') or 'tunnel' in t or t.get('indoor')=='yes': continue
        p=g['pts'](ns)
        if len(p)<2: continue
        L=LineString(p);l=L.length
        if l<1. or l>70 or zk(*p[0]) not in Z_: continue
        h0,h1=HT(*p[0]),HT(*p[-1]);dh=abs(h1-h0)
        if dh<.3: continue
        k=max(2,round(dh/.165));k=min(k,int(l/.27));w=1.4
        for i in range(k):
            a=L.interpolate(l*i/k);b=L.interpolate(l*(i+1)/k);d=math.dist((a.x,a.y),(b.x,b.y))
            if d<.02: continue
            ux,uy=(b.x-a.x)/d,(b.y-a.y)/d;y=h0+(h1-h0)*(i+(1 if h1>h0 else 0))/k+HA+.03;OFF[0]=0.;m=Muro(Z2[zk((a.x+b.x)/2,(a.y+b.y)/2)],np.array([a.x+uy*w,a.y-ux*w]),np.array([a.x-uy*w,a.y+ux*w]),np.array([ux,uy]),0,G,.3)
            c=(.44,.43,.41) if i%2 else (.40,.39,.375);m.caja(0,2*w,y-.45,y,0,d,c,'pieza',bajo=False);m.cara('pieza',[m.p(2*w,y-.45,0),m.p(2*w,y,0),m.p(0,y,0),m.p(0,y-.45,0)],(-ux,0,uy),[(0,0)]*4,LI,tuple(.8*v for v in c));OFF[0]=np.nan
        for s in(-1,1):
            q=[L.interpolate(v) for v in np.arange(0,l+.01,max(.6,l/max(1,round(l/1.6))))];A=[]
            for i,v in enumerate(q):
                e=min(l,L.project(v)+.1);f=L.interpolate(e) if e>L.project(v) else v;bk=L.interpolate(max(0,e-.3));d=math.dist((f.x,f.y),(bk.x,bk.y)) or 1;ux,uy=(f.x-bk.x)/d,(f.y-bk.y)/d;A.append((v.x-uy*w*s,v.y+ux*w*s,h0+(h1-h0)*L.project(v)/l+HA))
            OFF[0]=0.
            for i,(x,y,h) in enumerate(A):
                z=Z2[zk(x,y)];m=Muro(z,np.array([x-.03,y]),np.array([x+.03,y]),np.array([0.,-1.]),0,G,.3)
                for lado_ in(0,1):
                    nr=np.array([0.,-1.]) if lado_==0 else np.array([1.,0.]);d_=np.array([-nr[1],nr[0]]);m=Muro(z,np.array([x,y])-d_*.025,np.array([x,y])+d_*.025,nr,0,G,.3);m.frente('pieza',0,.05,h,h+.95,.025,LI,(.05,.05,.055));m.cara('pieza',[m.p(.05,h,-.025),m.p(.05,h+.95,-.025),m.p(0,h+.95,-.025),m.p(0,h,-.025)],(-nr[0],0,nr[1]),[(0,0)]*4,LI,(.05,.05,.055))
                if i:
                    X,Y_,H=A[i-1];d=math.dist((x,y),(X,Y_))
                    if d<.05: continue
                    nx,ny=(y-Y_)/d,-(x-X)/d
                    for al in(.93,.5):
                        for sg in(1,-1):
                            V=[(X,H+al-.03,-Y_),(X,H+al+.03,-Y_),(x,h+al+.03,-y),(x,h+al-.03,-y)];V=V if sg>0 else V[::-1];z.add('pieza',[V[w_] for w_ in(0,1,2,0,2,3)],[(sg*nx,0,-sg*ny)]*6,[(0,0)]*6,[LI]*6,[(.05,.05,.055)]*6)
            OFF[0]=np.nan
        n+=1
    print('  escaleras',n)
def asigna(LOC,usado):
    FC=shapely.STRtree([LineString([f[1],f[2]]) for f in fach]);por=collections.defaultdict(list);sin=0
    for i,l in enumerate(LOC):
        if i in usado: continue
        j=FC.query_nearest(Point(l[0],l[1]),max_distance=11)
        if not len(j): sin+=1;continue
        por[int(j[0])].append((LineString([fach[j[0]][1],fach[j[0]][2]]).project(Point(l[0],l[1])),)+l[2:])
    print('  locales asignados',sum(map(len,por.values())),'sin fachada',sin);return por
def resto_locales(por):
    n=0
    s=dict(lay=0,tint=G,marco=(.2,.2,.2))
    for j,l in sorted(por.items()):
        c,a,b,nn,L,bi=fach[j];a=np.asarray(a);b=np.asarray(b)
        if L<2.2: continue
        if any(abs((c-A)@N)<.6 and -.2<(c-A)@D<LL+.2 for A,D,N,LL in BORRA): continue
        off=B[bi]['off'];rng=random.Random(j);m=Muro(Z2[zk(*c)],a,b,nn,0,G,.3);k=max(1,int(L/3.6));w=L/k;slot={};oc={i for i in range(k) for u in PORT.get(j,()) if i*w-1.<u<(i+1)*w+1.}
        for q in sorted(l,key=lambda q:(not q[3+0],q[0])):
            i=min(k-1,max(0,int(q[0]/w)));lib=[v for v in sorted(range(k),key=lambda v:abs(v-i)) if v not in slot and v not in oc]
            if lib: slot[lib[0]]=q
        OFF[0]=off
        for i,q in slot.items():
            an=min(3.4,w-.36);x=min(max((i+.5)*w,an/2+.16),L-an/2-.16);gx=HT(*(a+(b-a)*x/L))-off
            if an<1.2 or gx<-3 or gx>2.: continue
            p=a+(b-a)*x/L+np.asarray(nn)*1.;
            if not libre_de(Point(*p)): continue
            frente_local(m,x-an/2,x+an/2,gx,q[1],q[2],q[3],rng,off,s,.09);OFF[0]=off;n+=1
        OFF[0]=np.nan
    print('  escaparates aplacados',n)
def especie(e,h):
    """malla, altura de la malla y grupo de color según la especie del inventario"""
    e=e.upper();c=0
    if 'PINUS PINEA' in e: return 'pino',9.5,0
    if 'PINUS' in e: return 'carrasco',10.5,0
    if 'CEDRUS' in e or 'PICEA' in e or 'ABIES' in e or 'LEYLAND' in e or 'ARIZONICA' in e or 'SEQUOIA' in e or 'TAXUS' in e: return 'cedro',11.5,0
    if 'CUPRES' in e or 'THUJA' in e or 'JUNIPER' in e or 'CALOCEDRUS' in e: return 'cipres',8.5,0
    if 'BOLLEANA' in e or 'POPULUS NIGRA' in e or 'FASTIGIATA' in e or 'PYRAMIDALIS' in e: return 'chopo',14.,4 if 'ALBA' in e else 0
    if 'PISSARDII' in e or 'CRIMSON' in e or 'PURPUREA' in e or 'NIGRA\'' in e: c=3
    elif any(w in e for w in('ROBINIA','GLEDITSIA','ALBIZIA','GINKGO','ACACIA','MELIA','KOELREUTERIA','PARKINSONIA')): c=1
    elif any(w in e for w in('LIGUSTRUM','QUERCUS ILEX','QUERCUS SUBER','MAGNOLIA','ERIOBOTRYA','LAURUS','PHOTINIA','CERATONIA','CITRUS','ARBUTUS')): c=2
    elif any(w in e for w in('ELAEAGNUS','OLEA','POPULUS ALBA','EUCALYPTUS','TAMARIX')): c=4
    if h<5.2: return 'arbolito',4.4,c
    if h>=9.5 and not c==3: return 'platano',13.5,c
    return 'arbol',7.6,c
def arbolado():
    """inventario municipal de arbolado 2026: punto, especie y altura de cada árbol (CC BY 4.0, Ayuntamiento de Madrid)"""
    global INVT
    A=json.load(open('/home/claude/datos/arboles.json'));A=[q for q in A if zk(q[0],q[1]) in Z_];P=[Point(q[0],q[1]) for q in A];INVT=shapely.STRtree(P);n=collections.Counter();al=0
    den=set(BT.query(P,predicate='within')[0].tolist());cer=set(CBT.query(P,predicate='dwithin',distance=2.6)[0].tolist());enc=set(CBT.query(P,predicate='within')[0].tolist())
    for i,q in enumerate(A):
        if i in den or min(math.dist(q[:2],(.9,46.8))-5,math.dist(q[:2],(-10.6,50.2))-2,math.dist(q[:2],(17.5,-50))-2)<0: n['en edificio']+=1;continue
        h=max(2.,min(28.,q[3] or 4.));k,hm,c=especie(q[2],h);e=min(2.3,h/hm);s=h01((q[0],q[1]));z=Z2[zk(q[0],q[1])];en=i in enc
        z.i[k].append((q[0],0 if en else HA,-q[1],s*6.28,e*(.94+.12*h01((q[1],1))),c+s*.98));n[k]+=1
        if i in cer and not en and not cerca_plaza(q[0],q[1]):          # alcorque en la acera
            w=.55;y=HA+.02;v=[(q[0]+a*w,y,-(q[1]+b*w)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];z.add('pavi',[v[j] for j in(0,2,1,0,3,2)],[(0,1,0)]*6,[(0,0)]*6,[(6.5,1.)]*6,[G]*6);al+=1
    W=json.load(open('/home/claude/datos/papeleras.json'));m=0
    for x,y in W:
        if zk(x,y) in Z_ and not cerca_plaza(x,y) and not len(BT.query(Point(x,y),predicate='within')): inst('papelera',x,-y,h01((x,y))*6);m+=1
    print('  arbolado',dict(n),'alcorques',al,'papeleras',m)
def terrazas(TER):
    FC=shapely.STRtree([LineString([f[1],f[2]]) for f in fach]);n=0;t=0
    for x,y,me,si in TER:
        if cerca_plaza(x,y): continue
        j=FC.query_nearest(Point(x,y),max_distance=25)
        if not len(j): continue
        c,a,b,nn,L,bi=fach[j[0]];a=np.asarray(a);b=np.asarray(b);S=LineString([a,b]);p=S.interpolate(S.project(Point(x,y)));d=(b-a)/L;me=max(2,min(8,me or si//4 or 3));k=0;col=h01((x,y))
        for f in range(4):
            for u in range(-3,4):
                if k>=me: break
                q=np.array([p.x,p.y])+d*u*2.25+np.asarray(nn)*(2.4+f*2.2);P=Point(*q)
                if not libre_de(P) or len(BT.query(P,predicate='dwithin',distance=1.1)) or len(CBT.query(P,predicate='dwithin',distance=1.0)): continue
                inst('mesa',q[0],-q[1],h01((q[0],1))*6);k+=1
                if k%2: inst('sombrilla',q[0],-q[1],0,1.,sd=col)
        n+=k;t+=k>0
    print('  terrazas',t,'mesas',n)
# ---------------------------------------------------------------- limpieza y unión al guardar
TIENDA={'bus','metro','portico','vel','school','library','place_of_worship'}
def limpia(k,z,RE):
    """quita de una zona lo que se ha rehecho a mano y añade lo nuevo"""
    bx=box(k[0]*200-3,k[1]*200-3,k[0]*200+203,k[1]*200+203);zona=k in((-1,-1),(-1,0),(0,-1),(0,0))
    z.rot=[r for r in z.rot if r[0] in TIENDA]
    for q in('arbol','pino','cipres'):          # los detectados desde el aire solo quedan donde el inventario no llega
        if z.i.get(q):
            c=set(INVT.query([Point(e[0],-e[2]) for e in z.i[q]],predicate='dwithin',distance=5.5)[0].tolist());z.i[q]=[e for i,e in enumerate(z.i[q]) if i not in c]
    if 'papelera' in z.i: z.i['papelera']=[]
    nuevo=None;f_=f'/tmp/fz/{k[0]}_{k[1]}.pkl'
    global FRT
    if 'FRT' not in globals(): FRT=shapely.STRtree([Polygon([A-D*.12-N*.5,A+D*(LL+.12)-N*.5,A+D*(LL+.12)+N*1.8,A-D*.12+N*1.8]) for A,D,N,LL in BORRA])
    if len(FRT.query(bx)):
        for q in('foto','muro','pieza','balcon','detalle','jamba'):
            if q not in RE or not len(RE[q][0]): continue
            c=np.asarray(RE[q][0]).reshape(-1,3,3).mean(1);s=np.ones(len(c),bool);it,ie=FRT.query(shapely.points(c[:,0],-c[:,2]),predicate='within')
            if q in('foto','muro'):         # solo la pared de esa cara: los muros laterales se quedan
                nn=np.asarray(RE[q][1]).reshape(-1,3,3)[:,0];BN=np.array([w[2] for w in BORRA],float);BA=np.array([w[0] for w in BORRA],float);v_=(nn[it,0]*BN[ie,0]-nn[it,2]*BN[ie,1]>.85)&(abs((c[it,0]-BA[ie,0])*BN[ie,0]+(-c[it,2]-BA[ie,1])*BN[ie,1])<.35);it=it[v_]
            s[it]=False
            if q=='pieza' or q=='detalle': pass
            if s.all(): continue
            r_=np.repeat(s,3);RE[q]=tuple(np.asarray(w)[r_] for w in RE[q])
            if q=='foto': z.at=np.asarray(z.at,np.float32)[r_]
        for q in('toldo','aire'):
            if z.i.get(q): e_=set(FRT.query([Point(e[0],-e[2]) for e in z.i[q]],predicate='within')[0].tolist());z.i[q]=[e for i,e in enumerate(z.i[q]) if i not in e_]
    if zona:
        cx,cz,an=TORRE;reg=box(-32,-140,30,100);L,W=PA;via=L.buffer(W/2+.4);T_=shapely.affinity.rotate(box(cx-5,-cz-5,cx+5,-cz+5),math.degrees(an));ed=unary_union([BP[i].buffer(.7) for i in BT.query(reg)]);suelo_=reg.difference(ed)
        shapely.prepare(suelo_);shapely.prepare(T_);shapely.prepare(via)
        def filtra(q,p,y):
            c=p.reshape(-1,3,3).mean(1);x,yy=c[:,0],-c[:,2];m=np.zeros(len(c),bool)
            if q in('muro','seto','pieza','detalle','balcon'): m|=shapely.contains_xy(suelo_,x,yy)&(c[:,1]<4)
            if q in('foto','muro','pieza','balcon','detalle','jamba','techo'): m|=shapely.contains_xy(T_,x,yy)
            if q=='marca': m|=shapely.contains_xy(via,x,yy)&(yy>-172)
            return ~m
        n=0
        for q in list(RE):
            v=RE[q];s=filtra(q,np.asarray(v[0]),0);n+=(~s).sum()
            if s.all(): continue
            r=np.repeat(s,3);RE[q]=tuple(np.asarray(w)[r] for w in v)
            if q=='foto': z.at=np.asarray(z.at,np.float32)[r]
        for q in('marca','muro','seto'):
            if q in z.m and len(z.m[q][0]):
                s=np.repeat(filtra(q,np.array(z.m[q][0],float),0),3)
                if not s.all(): z.m[q]=[[w for w,o in zip(l,s) if o] for l in z.m[q]]
        rA=box(-32,-68,34,100);
        for q in list(z.i):
            def queda(e):
                P=Point(e[0],-e[2])
                if q in('arbol','pino','cipres','banco','papelera','contenedor','aparcabicis'): return not rA.contains(P)
                if q=='farola': return not(rA.contains(P) or via.buffer(3).contains(P))
                if q=='coche': return not(via.buffer(1).contains(P) and -e[2]>-92) and not box(-26,28,10,52).contains(P)
                return True
            z.i[q]=[e for e in z.i[q] if queda(e)]
        print('  zona',k,'triángulos sustituidos',int(n))
    import os,pickle
    if os.path.exists(f_):
        for q,v in pickle.load(open(f_,'rb')).items(): RE[q]=v if q not in RE else tuple(np.concatenate([np.asarray(RE[q][w],np.float32).reshape((-1,)+v[w].shape[1:]),v[w]]) for w in range(6))
    if k in Z2:
        y=Z2[k]
        for q,v in y.m.items():
            if not len(v[0]): continue
            d=z.m[q]
            if isinstance(d,tuple): z.m[q]=[list(w) for w in d];d=z.m[q]
            for w in range(6): d[w].extend(v[w])
        for q,v in y.i.items(): z.i[q].extend(v)
        z.rot+=y.rot
    return RE
