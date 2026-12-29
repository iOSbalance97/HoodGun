#!/usr/bin/env python3
"""Convierte OpenStreetMap + Catastro en las zonas 3D del juego.
Uso: generar_mapa.py <carpeta_datos> <carpeta_salida> [carpeta_malla kx,ky ...]   (datos: osm.json y cat/*.gml)"""
import sys,os,re,json,glob,zlib,math,random,collections,hashlib
import numpy as np, shapely
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union,polygonize
from shapely import STRtree
from pyproj import Transformer
import mapbox_earcut as earcut
DAT,OUT=sys.argv[1],sys.argv[2];MALLA=sys.argv[3] if len(sys.argv)>3 else None;ACT=set()
if MALLA:
    ACT={tuple(map(int,q.split(','))) for q in sys.argv[4:]}      # zonas con malla real: kx,ky
os.makedirs(OUT,exist_ok=True)
TR=Transformer.from_crs(4326,25830,always_xy=True)
E0,N0=TR.transform(-3.6213251,40.3794304)      # origen: metro Villa de Vallecas
X0,Y0=TR.transform(-3.655,40.335);X1,Y1=TR.transform(-3.575,40.395)
T=200; HA=0.14                                  # tamaño de zona y alto de acera
def h01(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:8],16)/0xffffffff
# ---------------------------------------------------------------- OSM
els=json.load(open(f'{DAT}/osm.json'))['elements']
ids=[];lon=[];lat=[];tn={};ways={};rels=[]
for e in els:
    if e['type']=='node':
        ids.append(e['id']);lon.append(e['lon']);lat.append(e['lat'])
        if e.get('tags'): tn[e['id']]=e['tags']
    elif e['type']=='way': ways[e['id']]=(e['nodes'],e.get('tags',{}))
    else: rels.append(e)
ex,ny=TR.transform(np.array(lon),np.array(lat)); P={i:(a-E0,b-N0) for i,a,b in zip(ids,ex,ny)}
def pts(w): return [P[n] for n in w if n in P]
def limpio(g):
    g=shapely.make_valid(g) if not g.is_valid else g
    return g
areas=[]
for wid,(ns,t) in ways.items():
    if len(ns)>3 and ns[0]==ns[-1] and t:
        p=pts(ns)
        if len(p)>3: areas.append((limpio(Polygon(p)),t))
for r in rels:
    o=[];i=[]
    for m in r['members']:
        if m['type']=='way' and m['ref'] in ways:
            p=pts(ways[m['ref']][0])
            if len(p)>1: (i if m['role']=='inner' else o).append(LineString(p))
    if o:
        pol=unary_union(list(polygonize(unary_union(o))))
        if i: pol=pol.difference(unary_union(list(polygonize(unary_union(i)))))
        if not pol.is_empty: areas.append((limpio(pol),r.get('tags',{})))
# ---------------------------------------------------------------- Catastro
def polis(txt):
    out=[]
    for pp in re.findall(r'<gml:PolygonPatch>(.*?)</gml:PolygonPatch>',txt,re.S):
        rr=[]
        for s in re.findall(r'<gml:posList[^>]*>([^<]*)<',pp):
            a=np.array(s.split(),float).reshape(-1,2); a[:,0]-=E0;a[:,1]-=N0; rr.append(a)
        if rr and len(rr[0])>3: out.append(Polygon(rr[0],[q for q in rr[1:] if len(q)>3]))
    return out
info={}
for f in glob.glob(f'{DAT}/cat/BUILDING_*.gml'):
    for b in re.findall(r'<bu-ext2d:Building gml.*?</bu-ext2d:Building>',open(f,encoding='latin1').read(),re.S):
        ref=re.search(r'localId>([^<]+)<',b).group(1)
        y=re.search(r'<bu-core2d:beginning>(\d{4})',b);u=re.search(r'currentUse[^>]*>([^<]*)<',b);d=re.search(r'numberOfDwellings[^>]*>(\d+)',b)
        info[ref]=(int(y.group(1)) if y else 1975,(u.group(1) if u else '').split('_')[-1],int(d.group(1)) if d else 0)
partes={}
for f in glob.glob(f'{DAT}/cat/BUILDINGPART_*.gml'):
    for b in re.findall(r'<bu-ext2d:BuildingPart gml.*?</bu-ext2d:BuildingPart>',open(f,encoding='latin1').read(),re.S):
        k=re.search(r'localId>([^<]+)<',b).group(1)
        if k in partes: continue
        n=int((re.search(r'numberOfFloorsAboveGround>(\d+)',b) or [0,0])[1])
        if n>0: partes[k]=(k.split('_')[0],n,polis(b))
print('edificios',len(info),'volúmenes con plantas',len(partes),collections.Counter(v[1] for v in info.values()).most_common(8))
ROJOS=[(.93,.80,.74),(1,.92,.86),(.86,.72,.66),(1,.86,.76)]; OCRES=[(1,.95,.86),(.95,.88,.78),(1,.9,.72)]
YESOS=[(1,.97,.9),(.98,.9,.74),(.95,.95,.95),(.93,.78,.62),(.9,.86,.78)]; MOD=[(1,1,1),(.8,.8,.82),(.95,.9,.82),(.62,.63,.66)]
B=[]   # dict por volumen
for k,(ref,n,ps) in partes.items():
    y,u,d=info.get(ref,(1975,'residential',1)); h=h01(ref)
    if u=='industrial': lay,kind,tint=(4,1,MOD[int(h*4)]) if h<.6 else (0,1,ROJOS[int(h*97)%4])
    elif u=='retail': lay,kind,tint=6,2,(1,1,1)
    elif u=='office': lay,kind,tint=3,2,(.9,.95,1)
    elif u=='publicServices': lay,kind,tint=(1,0,OCRES[int(h*97)%3]) if h<.5 else (0,0,ROJOS[int(h*97)%4])
    elif y>=1998:
        lay,tint=[(5,(1,1,1)),(1,(1,.97,.9)),(6,(1,1,1)),(3,(1,1,1)),(7,(1,.95,.88)),(0,(1,.9,.84))][int(h*6)%6]; kind=3
    elif y>=1958: lay,kind,tint=(0,0,ROJOS[int(h*97)%4]) if h<.68 else (7 if h<.8 else 1,0,OCRES[int(h*97)%3])
    else: lay,kind,tint=2,0,YESOS[int(h*97)%5]
    hp={1:6.8,2:4.6}.get(kind,3.0)
    if kind==1 and n>1: hp=4.2
    for p in ps:
        p=limpio(p)
        for q in (p.geoms if hasattr(p,'geoms') else [p]):
            if q.geom_type!='Polygon' or q.area<1.5: continue
            q=shapely.geometry.polygon.orient(q.simplify(.03),1)
            B.append(dict(ref=ref,n=n,p=q,y=y,u=u,lay=lay,kind=kind,tint=tint,h=n*hp+(.5 if kind!=1 else 0),hp=hp,s=h))
BP=[b['p'] for b in B]; BT=STRtree(BP); print('volúmenes',len(B))
# edificios que OSM tiene y Catastro no (cubiertas, quioscos, obra nueva)
extra=0
for g,t in areas:
    if 'building' not in t or t.get('location')=='underground': continue
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type!='Polygon' or q.area<6: continue
        c=BT.query(q,predicate='intersects')
        if len(c) and sum(BP[i].intersection(q).area for i in c)>.15*q.area: continue
        try:n=max(1,int(float(t.get('building:levels','0'))))
        except: n=1
        s=h01(q.centroid.wkt); roof=t['building'] in('roof','carport')
        B.append(dict(ref='osm',n=n,p=shapely.geometry.polygon.orient(q.simplify(.05),1),y=2005,u='',lay=3,kind=9 if roof else (3 if n>2 else 0),tint=(1,1,1),h=n*3+.5 if not roof else 4,hp=3,s=s));extra+=1
BP=[b['p'] for b in B]; BT=STRtree(BP); print('extra de OSM',extra)
# ---------------------------------------------------------------- calles
ANCHO=dict(motorway=11,trunk=10.5,primary=9.5,secondary=9,tertiary=8,residential=6,unclassified=6.5,living_street=4.5,service=4,motorway_link=5,trunk_link=5,primary_link=5,secondary_link=5,tertiary_link=5,busway=4)
aceras=[];
for ns,t in ways.values():
    if t.get('highway')=='footway' and t.get('footway')=='sidewalk':
        p=pts(ns)
        if len(p)>1: aceras.append(LineString(p))
AT=STRtree(aceras)
grado=collections.Counter()
for ns,t in ways.values():
    if t.get('highway') in ANCHO:
        for i,n in enumerate(ns): grado[n]+=1 if i in(0,len(ns)-1) else 2
calles=[]
for wid,(ns,t) in ways.items():
    c=t.get('highway')
    if c not in ANCHO or t.get('area')=='yes' or 'tunnel' in t or t.get('layer','0').startswith('-'): continue
    p=pts(ns)
    if len(p)<2: continue
    L=LineString(p)
    if L.length<.5: continue
    uno=t.get('oneway') in('yes','1','-1') or c.startswith('motorway') or t.get('junction')=='roundabout'
    if t.get('oneway')=='-1': ns=ns[::-1];p=p[::-1];L=LineString(p)
    try: lan=int(t['lanes'])
    except: lan={'motorway':3,'primary':2,'secondary':2}.get(c,1 if uno or c=='service' else 2)
    w=lan*3.25+(.8 if lan>1 else .6); aparca=[0,0]
    if c in('residential','tertiary','secondary','primary','unclassified'):
        def lado(l):
            v=t.get('parking:'+l,t.get('parking:both'))
            if v is None: return 1 if c in('residential','unclassified','tertiary') else 0
            if v in('no','separate','none'): return 0
            o=t.get(f'parking:{l}:orientation',t.get('parking:both:orientation','parallel'))
            return {'perpendicular':3,'diagonal':2}.get(o,1)
        aparca=[lado('left'),lado('right')]
    ex_=sum({0:0,1:2.1,2:4.3,3:4.8}[a] for a in aparca)
    # medidas reales: distancia a aceras y a fachadas
    s=[L.interpolate(d) for d in np.arange(min(4,L.length/2),L.length,9)]
    db=[];da=[]
    for q in s:
        i=BT.query_nearest(q,max_distance=25)
        if len(i): db.append(BP[i[0]].distance(q))
        i=AT.query_nearest(q,max_distance=16)
        if len(i): da.append(aceras[i[0]].distance(q))
    tope=99
    if db: tope=min(tope,2*(np.percentile(db,15)-1.3))
    if len(da)>=max(1,len(s)*.5): tope=min(tope,2*(np.median(da)-1.1))
    if w+ex_>tope:
        for i in(1,0):
            if w+ex_>tope and aparca[i]: ex_-={1:2.1,2:4.3,3:4.8}[aparca[i]];aparca[i]=0
    W=max(2.8,min(w+ex_,max(tope,2.8)))
    nom=t.get('name',t.get('ref',''))
    calles.append(dict(id=wid,ns=[n for n in ns if n in P],L=L,c=c,uno=uno,lan=lan,W=W,ap=aparca,nom=nom,v=t.get('maxspeed','')))
import autovia as AV
from relieve import Relieve
RL=Relieve(f'{OUT}/alto.bin');VI=AV.Vias(calles,ways,grado,P,RL,os.path.dirname(DAT.rstrip('/'))+'/datos/malla/alturas/dsm.npy')
CL=[c['L'] for c in calles]; CB=[c['cb'] for c in calles]; CT=STRtree(CL); CBT=STRtree(CB)
CBG=[c['cbg'] for c in calles]; CGT=STRtree(CBG); AUG=[c['cbg'] for c in calles if AV.es_auto(c)];AUT=STRtree(AUG)
print('calles',len(calles))
# ---------------------------------------------------------------- clases de suelo
# capas de textura: 0 asfalto 1 baldosa 2 losa 3 césped 4 tierra 5 arena 6 hormigón 7 grava 8 teja 9 liso
G=(1,1,1)
def clase(t):
    if t.get('leisure')=='swimming_pool' or t.get('natural')=='water' or t.get('amenity')=='fountain': return 'agua',0,0,G
    if t.get('leisure')=='pitch' or t.get('leisure')=='track':
        s=t.get('surface','');sp=t.get('sport','')
        if s in('grass','artificial_turf') or (not s and 'soccer' in sp): return 'suelo',1,3,(.8,1.15,.7)
        if s in('dirt','sand','ground','fine_gravel'): return 'suelo',1,5,(1,.95,.85)
        return 'suelo',1,9,(.62,.3,.24) if sp in('basketball','multi') else (.22,.42,.36)
    if t.get('leisure')=='playground': return 'suelo',2,9,(.72,.36,.26)
    if t.get('amenity') in('parking','parking_space') and t.get('parking') not in('underground','multi-storey'): return 'suelo',3,0,(1.05,1.05,1.05)
    if t.get('area:highway') or (t.get('highway') in('pedestrian','footway') and t.get('area')=='yes') or t.get('place')=='square': return 'suelo',4,2,G
    if t.get('landuse') in('grass','village_green') or t.get('leisure')=='garden' or t.get('natural') in('grassland','scrub','shrubbery'): return 'suelo',5,3,G
    if t.get('leisure') in('park','dog_park') or t.get('landuse') in('forest','recreation_ground') or t.get('natural')=='wood': return 'suelo',6,3,(1.05,1,.85)
    if t.get('landuse') in('greenfield','brownfield','construction','farmland','allotments','railway') or t.get('natural') in('heath','fell','bare_rock'): return 'suelo',8,4,G
    return None
AR=[]
for g,t in areas:
    if t.get('layer','0').startswith('-') or t.get('location')=='underground': continue
    c=clase(t)
    if c:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon' and q.area>1: AR.append((q,)+c)
sendas=[]
for ns,t in ways.values():
    c=t.get('highway')
    if c in('footway','path','cycleway','pedestrian','steps','track') and t.get('area')!='yes' and 'tunnel' not in t and not t.get('layer','0').startswith('-') and t.get('footway')!='crossing':
        p=pts(ns)
        if len(p)<2: continue
        s=t.get('surface','')
        cap=(9,(.5,.22,.17)) if c=='cycleway' else (5,(1,.96,.88)) if c in('path','track') or s in('dirt','compacted','ground','sand','fine_gravel','gravel') else (1,G)
        w={'cycleway':2.4,'pedestrian':5,'track':3,'path':1.8,'steps':2.5}.get(c,3.0 if t.get('footway')=='sidewalk' else 2.4)
        AR.append((LineString(p).buffer(w/2,quad_segs=3,cap_style='flat'),'suelo',4.5,)+cap); sendas.append((ns,c))
vias=[]
for ns,t in ways.values():
    if t.get('railway') in('rail',) and 'tunnel' not in t and not t.get('layer','0').startswith('-'):
        p=pts(ns)
        if len(p)>1: vias.append(LineString(p)); AR.append((vias[-1].buffer(1.9,cap_style='flat'),'suelo',3.5,7,(.75,.72,.7)))
AT2=STRtree([a[0] for a in AR]); VT=STRtree(vias) if vias else None
urb=STRtree([b['p'] for b in B])
# ---------------------------------------------------------------- zonas
class Zona:
    def __init__(s): s.m=collections.defaultdict(lambda:[[],[],[],[],[],[]]); s.i=collections.defaultdict(list); s.rot=[]; s.n=collections.Counter()
    def add(s,k,pos,nor,uv,uv2,col):       # triángulos sueltos -> se indexan al guardar
        a=s.m[k]; a[0].extend(pos);a[1].extend(nor);a[2].extend(uv);a[3].extend(uv2);a[4].extend(col);a[5].extend([OFF[0]]*len(pos))
OFF=[np.nan]        # cota fija de lo que se está añadiendo (edificios); nan = se apoya en el terreno
def HT(x,y): return float(RL.h(np.array([x]),np.array([-y]))[0])
Z=collections.defaultdict(Zona)
def zk(x,y): return (math.floor(x/T),math.floor(y/T))
def tri(poly):
    r=[np.array(poly.exterior.coords)[:-1]]+[np.array(q.coords)[:-1] for q in poly.interiors]
    r=[q for q in r if len(q)>2]
    if not r: return []
    v=np.concatenate(r); ix=earcut.triangulate_float64(v,np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1,3)
    a,b,c=v[ix[:,0]],v[ix[:,1]],v[ix[:,2]]
    s=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    ok=abs(s)>1e-4; ix=np.where((s>0)[:,None],ix[:,[0,2,1]],ix)[ok]
    return v[ix.reshape(-1)]
def trocea(g,x0,y0,x1,y1):          # a celdas de la rejilla del relieve, por mitades
    if g.is_empty: return []
    if x1-x0<=RL.p+.1 and y1-y0<=RL.p+.1: return [g]
    if x1-x0>=y1-y0: m=x0+round((x1-x0)/RL.p/2)*RL.p;c=((x0,y0,m,y1),(m,y0,x1,y1))
    else: m=y0+round((y1-y0)/RL.p/2)*RL.p;c=((x0,y0,x1,m),(x0,m,x1,y1))
    return [w for q in c for w in trocea(shapely.clip_by_rect(g,*q),*q)]
def plano(z,k,poly,y,lay,tint):
    if poly.is_empty: return
    if k in('suelo','agua','puente') and not math.isfinite(OFF[0]):
        a=poly.bounds;p=RL.p;a=[math.floor(a[0]/p+1e-6)*p,math.floor(a[1]/p+1e-6)*p,math.ceil(a[2]/p-1e-6)*p,math.ceil(a[3]/p-1e-6)*p];poly=[w for q in trocea(poly,*a) for w in (q.geoms if hasattr(q,'geoms') else [q])]
        for q in poly:
            if q.geom_type!='Polygon' or q.area<.02: continue
            v=tri(q); n=len(v)
            if n: z.add(k,[(a,y,-b) for a,b in v],[(0,1,0)]*n,[(lay,0)]*n,[(0,0)]*n,[tint]*n)
        return
    for q in (poly.geoms if hasattr(poly,'geoms') else [poly]):
        if q.geom_type!='Polygon' or q.area<.02: continue
        v=tri(q); n=len(v)
        z.add(k,[(a,y,-b) for a,b in v],[(0,1,0)]*n,[(lay,0)]*n,[(0,0)]*n,[tint]*n)
def quad(z,k,a,b,y0,y1,nor,u0,u1,v0,v1,uv2,col):
    p=[(a[0],y0,-a[1]),(a[0],y1,-a[1]),(b[0],y1,-b[1]),(b[0],y0,-b[1])]; t=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
    o=(0,1,2,0,2,3); z.add(k,[p[i] for i in o],[nor]*6,[t[i] for i in o],[uv2]*6,[col]*6)
def caja(z,k,L,w,y0,y1,lay,tint):   # tira con tapa (muros, vías)
    for a,b in zip(L[:-1],L[1:]):
        d=math.dist(a,b)
        if d<.05: continue
        nx,ny=(b[1]-a[1])/d,-(b[0]-a[0])/d; q=w/2
        A=(a[0]+nx*q,a[1]+ny*q);Bb=(b[0]+nx*q,b[1]+ny*q);C=(b[0]-nx*q,b[1]-ny*q);D=(a[0]-nx*q,a[1]-ny*q); zz=z
        quad(zz,k,A,Bb,y0,y1,(nx,0,-ny),0,0,0,0,(lay,0),tint); quad(zz,k,C,D,y0,y1,(-nx,0,ny),0,0,0,0,(lay,0),tint)
        t=[(A[0],y1,-A[1]),(D[0],y1,-D[1]),(C[0],y1,-C[1]),(A[0],y1,-A[1]),(C[0],y1,-C[1]),(Bb[0],y1,-Bb[1])]
        zz.add(k,t,[(0,1,0)]*6,[(0,0)]*6,[(lay,0)]*6,[tint]*6)
x0,x1=X0-E0,X1-E0;y0,y1=Y0-N0,Y1-N0
KX=range(math.floor(x0/T),math.floor(x1/T)+1);KY=range(math.floor(y0/T),math.floor(y1/T)+1)
for kx in KX:
    for ky in KY:
        bb=box(kx*T,ky*T,kx*T+T,ky*T+T); z=Z[(kx,ky)]; resto=bb
        asf=unary_union([CBG[i] for i in CGT.query(bb,predicate='intersects')]).intersection(bb)
        asf=shapely.set_precision(asf,.01)
        # islotes minúsculos entre carriles fuera
        if not asf.is_empty:
            au_=unary_union([AUG[i] for i in AUT.query(bb,predicate='intersects')]);au_=shapely.set_precision(au_.intersection(asf),.01)
            if not au_.is_empty: plano(z,'puente',au_,0,0,G);plano(z,'suelo',shapely.set_precision(asf.difference(au_),.01),0,0,G)
            else: plano(z,'suelo',asf,0,0,G)
        for q in (asf.geoms if hasattr(asf,'geoms') else [asf]):
            if q.geom_type!='Polygon': continue
            q=shapely.geometry.polygon.orient(q,1)
            for r in [q.exterior]+list(q.interiors):
                c=list(r.coords)
                for a,b in zip(c[:-1],c[1:]):
                    m=((a[0]+b[0])/2,(a[1]+b[1])/2)
                    if min(m[0]-kx*T,kx*T+T-m[0],m[1]-ky*T,ky*T+T-m[1])<.02: continue
                    d=math.dist(a,b)
                    if d<.02: continue
                    nx,ny=(b[1]-a[1])/d,-(b[0]-a[0])/d     # hacia fuera del asfalto -> el bordillo mira hacia dentro
                    if len(AUT.query(Point(m),predicate='dwithin',distance=.05)): quad(z,'suelo',b,a,0,HA,(-nx,0,ny),4,4,0,0,(0,0),(.8,.8,.7))      # autovía: sin bordillo
                    else: quad(z,'suelo',b,a,0,HA,(-nx,0,ny),6,6,0,0,(0,0),(1.25,1.22,1.18))
        resto=resto.difference(asf)
        cand=sorted([AR[i] for i in AT2.query(bb,predicate='intersects')],key=lambda a:a[2])
        porc=collections.OrderedDict()
        for a in cand: porc.setdefault((a[1],a[2],a[3],a[4]),[]).append(a[0])
        for (k,pr,lay,tint),gs in porc.items():
            g=shapely.set_precision(unary_union(gs).intersection(resto),.01)
            if g.is_empty: continue
            resto=resto.difference(g)
            if k=='agua': plano(z,'agua',g,HA-.06,0,G)
            else: plano(z,'suelo',g,HA,lay,tint)
        if not resto.is_empty:
            bs=[BP[i].simplify(1).buffer(16,quad_segs=2) for i in urb.query(bb.buffer(16),predicate='intersects')]
            bs+=[CB[i].buffer(3.2,quad_segs=2) for i in CBT.query(bb.buffer(4),predicate='intersects') if calles[i]['c'] in('residential','tertiary','secondary','primary','living_street','unclassified')]
            u=shapely.set_precision(unary_union(bs).simplify(.3).intersection(resto),.01) if bs else Polygon()
            if not u.is_empty: plano(z,'suelo',u,HA,1,G); resto=resto.difference(u)
            plano(z,'suelo',shapely.set_precision(resto,.01),HA,4,(1.02,1,.95))
print('suelo listo')
# ---------------------------------------------------------------- edificios
def dentro_act(x,y): return zk(x,y) in ACT
for b in B: b['real']=bool(ACT) and b['kind']!=9 and all(dentro_act(*c) for c in b['p'].exterior.coords)
aristas=[];
for bi,b in enumerate(B):
    vec=[j for j in BT.query(b['p'],predicate='dwithin',distance=.06) if j!=bi]
    vv=np.concatenate([np.array(BP[j].exterior.coords) for j in vec]) if vec else np.zeros((0,2))
    for r in [b['p'].exterior]+list(b['p'].interiors):
        c=np.array(r.coords)
        for a,q in zip(c[:-1],c[1:]):
            d=q-a;L=math.hypot(*d)
            if L<.05: continue
            ts=[0,1]
            if len(vv):
                w=vv-a;t=(w@d)/L/L;dist=abs(w[:,0]*d[1]-w[:,1]*d[0])/L
                ts=sorted(set(ts+[round(float(x),4) for x in t[(dist<.06)&(t*L>.15)&(t*L<L-.15)]]))
            nx,ny=d[1]/L,-d[0]/L
            for s,e in zip(ts[:-1],ts[1:]):
                if (e-s)*L<.1: continue
                aristas.append((bi,a+d*s,a+d*e,nx,ny))
Q=shapely.points([((a[1][0]+a[2][0])/2+a[3]*.18,(a[1][1]+a[2][1])/2+a[4]*.18) for a in aristas])
qi,ti=BT.query(Q,predicate='within'); veci=collections.defaultdict(list)
for i,j in zip(qi,ti): veci[i].append(j)
ext={}
for b in B:
    q=ext.setdefault(b['ref'] if b['ref']!='osm' else id(b),[]);q.append(b['p'])
for r_,q in list(ext.items()):
    u=unary_union(q);x_=u.bounds;c=u.representative_point();ext[r_]=HT(c.x,c.y) if max(x_[2]-x_[0],x_[3]-x_[1])<75 else None
for b in B:
    v=ext[b['ref'] if b['ref']!='osm' else id(b)];c=b['p'].representative_point();b['off']=HT(c.x,c.y) if v is None else v
def pie(z,a,q,nor,off,lay,tint,seed):      # la pared baja hasta el terreno donde la calle cae
    L=math.dist(a,q);k=max(1,int(L/10)+1);e=min(HT(*(np.asarray(a)+(np.asarray(q)-a)*i/k)) for i in range(k+1))-off
    if e<0.: quad(z,'muro',a,q,e-.3,0,nor,0,L/3,0,.3,(lay,seed),tuple(.85*w for w in tint))
fach=[]  # (centro, normal) de fachadas a la calle para colocar rótulos
random.seed(28031)
for i,(bi,a,q,nx,ny) in enumerate(aristas):
    b=B[bi]; 
    if b['kind']==9 or b['real']: continue
    OFF[0]=b['off'];H=b['h']; js=[j for j in veci.get(i,()) if j!=bi]; low=0.; otro=False
    for j in js:
        if B[j]['kind']==9: continue
        low=max(low,B[j]['h']+B[j]['off']-b['off']); otro|=B[j]['ref']!=b['ref']
    teja=b.get('teja')
    if teja is None:
        q4=b['p'].simplify(.4); teja=b['teja']=b['n']<=3 and b['kind']==0 and (b['y']<1975 or b['u']=='residential' and b['p'].area<260)
        b['dos']=teja and len(q4.exterior.coords)==5 and not q4.interiors and b['p'].area<330 and q4.minimum_rotated_rectangle.area<1.12*b['p'].area
    pet=0 if teja else .85
    if low>=H+pet-.05: continue
    z=Z[zk((a[0]+q[0])/2,(a[1]+q[1])/2)]; L=math.dist(a,q); nor=(nx,0,-ny)
    seed=h01((b['ref'],round(a[0],1),round(a[1],1)))*.9+.05
    ciego=otro and low>0
    nc=0 if ciego or L<2.0 else max(1,round(L/(3.1 if b['kind'] in(0,3) else 4.2)))
    pl=b['n'] if nc else 0
    uv2=(b['lay']+16*b['kind'],pl+seed)
    v0=low/b['hp'];top=H+pet
    quad(z,'muro',a,q,low,top,nor,0,nc or L/3,v0,top/b['hp'],uv2,b['tint'])
    if pet: quad(z,'muro',q,a,max(H,low),top,(-nx,0,ny),0,L/3,0,.3,(b['lay']+16*b['kind'],seed),b['tint'])
    z.n['muros']+=1
    if low<.1: pie(z,a,q,nor,b['off'],b['lay'],b['tint'],seed)
    if nc and low<.1: fach.append(((a+q)/2,a,q,(nx,ny),L,bi))
    if nc and b['kind']==0 and b['n']>=3 and L>3:
        for f in range(max(1,math.ceil(v0)),b['n']):
            for c in range(nc):
                r=random.random()
                if r<.085:
                    k=(c+.5)/nc;pt=a+(q-a)*k
                    z.i['toldo' if r<.05 else 'aire'].append((pt[0]+nx*.02,b['off']+f*b['hp']+(2.35 if r<.05 else .45),-(pt[1]+ny*.02),math.atan2(nx,-ny),min(1.15,L/nc/2.9),h01(b['ref'])))
for b in B:
    if b['real']: continue
    OFF[0]=b['off']
    c=b['p'].representative_point(); z=Z[zk(c.x,c.y)]
    if b.get('dos'):
        r=np.array(shapely.geometry.polygon.orient(b['p'].simplify(.4).minimum_rotated_rectangle,1).exterior.coords)[:-1]
        if math.dist(r[0],r[1])<math.dist(r[1],r[2]): r=np.roll(r,-1,0)
        m1=(r[1]+r[2])/2;m0=(r[3]+r[0])/2; an=math.dist(r[1],r[2]); hc=min(2.4,an*.22); H=b['h']
        def V(p,y): return (p[0],y,-p[1])
        for A,Bb,C,D in((r[0],r[1],m1,m0),(r[2],r[3],m0,m1)):
            e=(Bb-A)/math.dist(A,Bb);nn=np.array([e[1],-e[0]]);o=nn*.35-0;A2,B2=A+o,Bb+o;y_=H-.35*hc/(an/2)
            n=np.array([nn[0]*hc,an/2,-nn[1]*hc]);n=tuple(n/np.linalg.norm(n))
            z.add('techo',[V(A2,y_),V(D,H+hc),V(C,H+hc),V(A2,y_),V(C,H+hc),V(B2,y_)],[n]*6,[(8,0)]*6,[(0,0)]*6,[G]*6)
        for A,Bb,M in((r[1],r[2],m1),(r[3],r[0],m0)):
            e=(Bb-A)/math.dist(A,Bb); s=(b['lay']+16*b['kind'],.3)
            z.add('muro',[V(A,H),V(M,H+hc),V(Bb,H)],[(e[1],0,e[0])]*3,[(0,0),(.5,.5),(1,0)],[s]*3,[b['tint']]*3)
    else: plano(z,'techo',b['p'],b['h'],8 if b.get('teja') else (6 if b['kind'] in(2,9) else 7),G if b['kind']!=1 else (.8,.8,.8))
    if b['kind']==9:
        plano(z,'techo',b['p'],b['h']+.25,6,G)
        for v in list(b['p'].exterior.coords)[:-1:max(1,len(b['p'].exterior.coords)//6)]: caja(z,'muro',[(v[0]-.12,v[1]),(v[0]+.12,v[1])],.24,-1.5,b['h'],3,G)
OFF[0]=np.nan;print('edificios listos',len(aristas))
REAL={}
CAC=os.environ.get('CACHE','/home/claude/datos/real')
if ACT:
    import proyecta as PR,cv2,pickle,time,resource
    os.makedirs(CAC,exist_ok=True);os.makedirs(f'{OUT}/../fotos',exist_ok=True);M=PR.Malla(MALLA)
    TM=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../texturas/suelo_color.jpg'))
    por=collections.defaultdict(list)
    for i,a in enumerate(aristas):
        if B[a[0]]['real']: por[zk((a[1][0]+a[2][0])/2,(a[1][1]+a[2][1])/2)].append(i)
    reza=collections.defaultdict(list)
    for b in B:
        if b['real']: c=b['p'].representative_point();reza[zk(c.x,c.y)].append(b)
    def zona_real(kx,ky):
        fach=[]
        zx,zz=kx*T,-(ky+1)*T;print('zona real',kx,ky);M.zona(zx,zz,zx+T,zz+T,30);z=Zona()
        g=lambda x,z:RL.h(x,z)+RL.o
        def sobre(P,b):          # altura real del tejado en puntos (E,N), filtrada
            P=np.asarray(P,float).reshape(-1,2);n=len(P);o=np.array([(dx,dy) for dx in(-.35,0,.35) for dy in(-.35,0,.35)]);Q=(P[:,None]+o[None]).reshape(-1,2);h=M.alto(Q[:,0],-Q[:,1]).reshape(n,9);h=np.nanmedian(h,1);h=h-RL.o-b['off']
            return h
        def base(b):
            if 'Hr' in b: return b['Hr']
            q=b['p'].buffer(-.8);q=b['p'] if q.is_empty else q;x0_,y0_,x1_,y1_=q.bounds;s_=max(.8,math.sqrt(q.area/40));G_=[(x,y) for x in np.arange(x0_,x1_,s_) for y in np.arange(y0_,y1_,s_)];I_=shapely.contains_xy(q,*np.array(G_).T) if G_ else [];G_=[p for p,k in zip(G_,I_) if k] or [(q.representative_point().x,q.representative_point().y)]
            h=sobre(G_,b);h=h[~np.isnan(h)];m=np.median(h) if len(h) else np.nan;d=b['n']*3.
            if not(np.isfinite(m) and .45*d<m<2.4*d+3): m=b['h'];b['fiable']=False
            else: b['fiable']=True
            b['Hr']=float(m);return b['Hr']
        def borde(P,b,n=None):     # cota del alero, un poco hacia dentro
            H=base(b)
            if not b['fiable'] or b['n']>3 or b['p'].area<14: return np.full(len(P),H)
            P=np.asarray(P,float);Q=P-np.asarray(n)*.75 if n is not None else P;h=sobre(Q,b);h=np.where(np.isnan(h),H,h);m_=np.median(h);h=np.clip(h,m_-1.5,m_+1.5);return np.clip(h,H-3.2,H+3.2)
        mu=[];dat=[]
        for i in por[(kx,ky)]:
            bi,a,q,nx,ny=aristas[i];b=B[bi];L=math.dist(a,q);ns=max(1,int(round(L/2.6)));pt=[a+(q-a)*k/ns for k in range(ns+1)];hh=borde(pt,b,(nx,ny))
            if ns>2: hh=np.array([np.median(hh[max(0,k-1):k+2]) for k in range(ns+1)])
            if ns>2:             # sin muescas ni picos sueltos en la coronación
                e_=np.pad(hh,2,'edge');mx=np.array([e_[k:k+5].max() for k in range(ns+1)]);e_=np.pad(mx,2,'edge');hh=np.array([e_[k:k+5].min() for k in range(ns+1)]);e_=np.pad(hh,1,'edge');mn=np.array([e_[k:k+3].min() for k in range(ns+1)]);e_=np.pad(mn,1,'edge');hh=np.array([e_[k:k+3].max() for k in range(ns+1)])
            if hh.max()-hh.min()<.55: hh=np.full_like(hh,np.median(hh))
            low=0.
            for j in veci.get(i,()):
                if j!=bi and B[j]['kind']!=9 and B[j]['real']: low=max(low,min(base(B[j]),float(np.min(borde([(a+q)/2],B[j],(-nx,-ny))))-.1)+B[j]['off']-b['off'])
            if low>=hh.max()-.15: continue
            mu.append((a,q,(nx,ny),low,float(hh.max())));dat.append((bi,pt,hh,low,L,i))
        if os.environ.get('VOLCAR'):
            pickle.dump((mu,[(B[d[0]]['ref'],B[d[0]]['n'],B[d[0]]['y'],B[d[0]]['u'],d[4]) for d in dat],PR.parches(M,g,mu)),open(os.environ['VOLCAR']+f'_{kx}_{ky}.pkl','wb'));return
        import reconstruye as RC,construye as CO
        OFF[0]=np.nan;pat=PR.parches(M,g,mu,[B[d[0]]['off']+RL.o for d in dat]);an=[RC.analiza(*pat[k],mu[k][3],mu[k][4],B[dat[k][0]]['n']) for k in range(len(mu))]
        cr=collections.defaultdict(list)       # color de cada edificio: el de sus paredes al sol
        for k,r in enumerate(an):
            if r['color'] is not None: cr[B[dat[k][0]]['ref']].append((float(np.mean(r['color']))*min(1,r['W']*r['H']/40)**.3,RC.balance(r['color']),r))
        est={}
        for ref,l in cr.items():
            l.sort(key=lambda e:-e[0]);c0=CO.mezcla([(e[1],e[2]['W']*e[2]['H']*(1.15-e[2].get('sombra',0))) for e in l]);V_=[v for e in l for v in e[2]['ventanas'] if v['x1']-v['x0']>.7];rr=random.Random(h01(ref));md=lambda f,d:float(np.median([f(v) for v in V_])) if len(V_)>3 else d;q0=l[0][2]
            est[ref]=dict(color=np.clip(c0*np.clip(150/max(60,c0.mean()),.85,1.5),20,240),paso=3.1,fh=q0.get('fh',3.),f0=max(.0,q0.get('f0',.3)),w=min(1.6,md(lambda v:v['x1']-v['x0'],1.25)),h=1.3,y0=.95,per=np.array([205,212,215.]),marco=rr.choice([(.72,.72,.70),(.72,.72,.70),(.10,.065,.045),(.30,.31,.32)]),cornisa=rr.choice([(.55,.53,.49),(.42,.40,.37),(.40,.22,.15)]))
        def luz_de(k):
            r=an[k];e=est.get(B[dat[k][0]]['ref'])
            if r['cob']<=.12 or r['color'] is None: return None
            c=np.asarray(r['color'],float)
            if e is not None:       # mismo tono de pared que el resto del edificio, salvo que sea de otro color
                l1,l0=[cv2.cvtColor(np.uint8([[np.clip(q,0,255)]]),cv2.COLOR_BGR2LAB)[0,0].astype(float) for q in(c,e['color'])]
                c=e['color'] if np.hypot(*(l1-l0)[1:])<17 else CO.mezcla([(np.clip(c*np.clip(140/max(50,c.mean()),.85,1.9),20,240),1.)])
            return r['img'],r['ok'],r['color'],c,r.get('sombra',0.),r
        for k,r in enumerate(an): r['lo']=mu[k][3]
        ATL=CO.Atlas([luz_de(k) for k in range(len(an))])
        open(f'{OUT}/../fotos/f_{kx}_{-ky-1}.foto','wb').write(cv2.imencode('.webp',ATL.A,[cv2.IMWRITE_WEBP_QUALITY,70])[1].tobytes());print('  atlas',ATL.A.shape)
        dfl=dict(color=None,paso=3.1,fh=3.,f0=.3,w=1.25,h=1.3,y0=.95,per=np.array([205,212,215.]),marco=(.72,.72,.70),cornisa=(.5,.48,.45));nv=nt=0
        for k,(bi,pt,hh,low,L,i) in enumerate(dat):
            b=B[bi];a,q,nn,lo,hi=mu[k];r=an[k];e=est.get(b['ref'],dfl);c=e['color'];rng=random.Random(k*7919+kx*31+ky)
            if r['color'] is not None and c is not None:
                w=RC.balance(r['color']);l1=cv2.cvtColor(np.uint8([[np.clip(w,0,255)]]),cv2.COLOR_BGR2LAB)[0,0].astype(float);l0=cv2.cvtColor(np.uint8([[np.clip(c,0,255)]]),cv2.COLOR_BGR2LAB)[0,0].astype(float)
                if np.hypot(*(l1-l0)[1:])>17 and L>5 and r.get('sombra',1)<.6: c=CO.mezcla([(np.clip(w*np.clip(140/max(50,w.mean()),.85,1.9),20,240),1.)])
            lay,tin=CO.capa(c) if c is not None else (b['lay'],b['tint'])
            medi=low>0 or any(B[jj]['ref']!=b['ref'] for jj in veci.get(i,()) if jj!=bi)
            OFF[0]=b['off'];gr=[HT(*(a+(q-a)*w))-b['off'] for w in np.linspace(0,1,max(2,int(L/5)+1))]
            CO.levanta(z,a,q,nn,lo,np.maximum(hh,lo+.05),r,lay,tin,h01((b['ref'],1))*.9+.05,rng,not medi,e,gr,ATL.R[k],b['kind'],b['n']);nv+=len(r['ventanas']);nt+=len(r['terrazas'])
            if L>2 and lo<.1: fach.append(((a+q)/2,a,q,nn,L,bi))
        print('  ventanas',nv,'terrazas',nt,'toldos',sum(len(r['toldos']) for r in an),'cobertura',round(float(np.mean([r['cob'] for r in an])),2))
        C_,hs=PR.cenital(M,g,zx,zz,T);na=0
        TT={8:CO.lin(TM[2048:3072,0:1024].reshape(-1,3)[::99]).mean(0)[::-1],6:CO.lin(TM[1024:2048,2048:3072].reshape(-1,3)[::99]).mean(0)[::-1]}
        def TJ(b):
            k=np.zeros(C_.shape[:2],np.uint8);cv2.fillPoly(k,[np.int32([((x-zx)*2048/T,(-y-zz)*2048/T) for x,y in b['p'].exterior.coords])],1);px=C_[k>0][:,:3]
            if len(px)<20: return (1.,1.,1.),False
            c=np.median(px[px.mean(1)>=np.percentile(px.mean(1),40)],0).astype(float);teja=c[2]>c[0]*1.13 and c[2]>75;l=CO.lin(c)[::-1];return tuple(np.clip(l/TT[8 if teja else 6]*1.05,.25,1.9)),bool(teja)
        for b in reza[(kx,ky)]:          # tejados con su forma real
            c=b['p'].representative_point()
            if zk(c.x,c.y)!=(kx,ky): continue
            OFF[0]=b['off'];H=base(b);xx0,yy0,xx1,yy1=b['p'].bounds;pol=shapely.segmentize(b['p'],2.6);inn=b['p'].buffer(-1.1);G_=np.array([(x,y) for x in np.arange(xx0+1,xx1,2.2) for y in np.arange(yy0+1,yy1,2.2)]).reshape(-1,2)
            if b['fiable'] and len(G_) and not inn.is_empty: G_=G_[shapely.contains_xy(inn,G_[:,0],G_[:,1])]
            else: G_=G_[:0]
            ring=np.concatenate([np.array(r.coords)[:-1] for r in [pol.exterior]+list(pol.interiors)]);V_=np.concatenate([ring,G_]);inr=[]
            cc_=np.array([c.x,c.y])
            for v in ring:           # punto interior más cercano para leer la cota del borde
                w=shapely.ops.nearest_points(inn,Point(v))[0] if not inn.is_empty else c;d=np.array([w.x,w.y])-v;l=np.linalg.norm(d);inr.append(v+d/l*min(l,.75) if l>.01 else v)
            cor=TJ(b);tl=8 if cor[1] else 6;tt_=cor[0]
            h=np.concatenate([borde(np.array(inr),b),borde(G_,b) if len(G_) else np.zeros(0)])
            from scipy.spatial import Delaunay
            try:D_=Delaunay(V_+np.random.default_rng(1).normal(0,1e-4,V_.shape)).simplices
            except Exception: plano(z,'techo',b['p'],H,tl,tt_);continue
            ce=V_[D_].mean(1);D_=D_[shapely.contains_xy(b['p'],ce[:,0],ce[:,1])]
            for t3 in D_:
                p3=[np.array([V_[w][0],h[w],-V_[w][1]]) for w in t3];n3=np.cross(p3[1]-p3[0],p3[2]-p3[0])
                if n3[1]<0: n3=-n3
                else: p3=[p3[0],p3[2],p3[1]]
                l=np.linalg.norm(n3)
                if l<1e-6: continue
                n3=tuple(n3/l);z.add('techo',[tuple(w) for w in p3],[n3]*3,[(tl,0)]*3,[(0,0)]*3,[tt_]*3)
        OFF[0]=np.nan
        for (x,zz_,al,ra) in PR.arboles(C_,hs,zx,zz,T):
            if len(BT.query(Point(x,-zz_),predicate='within')) or len(CBT.query(Point(x,-zz_),predicate='within')) and al<4: continue
            z.i['arbol'].append((x,HA,zz_,h01((x,zz_))*6.28,min(2.2,al/7.6),h01((zz_,x))));na+=1
        print('  árboles reales',na)
        def lib(P):
            q=Polygon([(x,-y) for x,y in P])
            if not q.is_valid: q=q.buffer(0)
            return q.area>1 and not len(BT.query(q.buffer(.4),predicate='intersects')) and sum(CB[w].intersection(q).area for w in CBT.query(q,predicate='intersects'))<.12*q.area
        b_cerca=lambda P:len(BT.query(Polygon([(x,-y) for x,y in P]).buffer(1.6),predicate='intersects'))>0
        nb=0
        for P_,al,ver,col in CO.bajos(C_,hs,zx,zz,T,lib):
            if not ver and (col.mean()<88 or b_cerca(P_)): continue
            q=shapely.geometry.polygon.orient(Polygon([(x,-y) for x,y in P_]).buffer(0),1) if Polygon([(x,-y) for x,y in P_]).buffer(0).geom_type=='Polygon' else None
            if q is None: continue
            nb+=1;k_='seto' if ver else 'muro';ly,ti=(0,G) if ver else CO.capa(np.clip(col*1.1,90,230));ly=0 if ver else 3
            for r_ in [q.exterior]+list(q.interiors):
                cs=list(r_.coords)
                for a_,b_ in zip(cs[:-1],cs[1:]):
                    d_=math.dist(a_,b_)
                    if d_>.05: quad(z,k_,a_,b_,HA-.05,HA+al,((b_[1]-a_[1])/d_,0,(b_[0]-a_[0])/d_),0,d_,0,al,(ly,0),ti)
            v=tri(q);z.add(k_,[(x,HA+al,-y) for x,y in v],[(0,1,0)]*len(v),[(0,0)]*len(v),[(ly,0)]*len(v),[ti]*len(v))
        print('  jardineras y setos',nb)
        open(f'{OUT}/../fotos/c_{kx}_{-ky-1}.foto','wb').write(cv2.imencode('.webp',cv2.resize(C_,(1536,1536),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,58])[1].tobytes())
        dm={k:tuple(np.array(v[w],np.float32) for w in range(6)) for k,v in z.m.items()}
        pickle.dump(dict(m=dm,i=dict(z.i),at=np.array(getattr(z,'at',[]),np.float32),f=[(np.asarray(e[0]),np.asarray(e[1]),np.asarray(e[2]),tuple(e[3]),e[4],e[5]) for e in fach]),open(f'{CAC}/t_{kx}_{ky}','wb'),4);os.rename(f'{CAC}/t_{kx}_{ky}',f'{CAC}/{kx}_{ky}.pkl')
    ORD=[tuple(q) for q in json.load(open(os.environ['ORDEN']))] if os.environ.get('ORDEN') else sorted(ACT)
    ORD=[q for q in ORD if q in ACT and not os.path.exists(f'{CAC}/{q[0]}_{q[1]}.pkl')]
    def hijo(q):
        import gc,traceback;gc.disable();cv2.setNumThreads(1);t0=time.time()
        try: zona_real(*q)
        except Exception: traceback.print_exc();open(f'{CAC}/{q[0]}_{q[1]}.mal','w').write('1')
        print('HECHA',q,round(time.time()-t0,1),'s mem',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
    if ORD:       # un proceso por zona: al acabar devuelve toda la memoria; si lo matan, se repite
        import gc;gc.collect();gc.freeze();NP=int(os.environ.get('NP','2'));viv={};cola=list(ORD);veces=collections.Counter();ult=0
        def libre(): return int([l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1])//1024
        while cola or viv:
            lis=[q for q in cola if not MALLA.endswith('fina') or os.path.exists(f'{MALLA}/ok_{q[0]}_{q[1]}')]
            if lis and (not viv or len(viv)<NP and libre()>2500 and time.time()-ult>7):
                q=lis[0];cola.remove(q);veces[q]+=1;h=os.fork()
                if h==0:
                    try: hijo(q)
                    finally: sys.stdout.flush();os._exit(0)
                viv[h]=q;ult=time.time();continue
            h,e=os.waitpid(-1,os.WNOHANG) if viv else (0,0)
            if h:
                q=viv.pop(h)
                if not os.path.exists(f'{CAC}/{q[0]}_{q[1]}.pkl'):
                    print('FALLA',q,e,flush=True)
                    if veces[q]<3: cola.append(q)
            else: time.sleep(.3)
    if os.environ.get('SOLO_REAL'): print('REALES LISTAS');sys.exit()
    for (kx,ky) in ACT:
        f_=f'{CAC}/{kx}_{ky}.pkl';Z[(kx,ky)]
        if os.path.exists(f_): fach.extend(pickle.load(open(f_,'rb'))['f'])
def une_real(k,z):
    f_=f'{CAC}/{k[0]}_{k[1]}.pkl'
    if not ACT or k not in ACT or not os.path.exists(f_): return {}
    d=pickle.load(open(f_,'rb'))
    for q,v in d['i'].items(): z.i[q].extend(v)
    z.at=d['at'];return d['m']
# muros, vallas y setos
for ns,t in ways.values():
    k=t.get('barrier')
    if k in('wall','fence','hedge','retaining_wall','guard_rail') and not t.get('layer','0').startswith('-'):
        p=pts(ns)
        if len(p)<2: continue
        try:h=float(t.get('height','').split()[0])
        except:h={'wall':2,'retaining_wall':1.2,'hedge':1.3,'guard_rail':.8}.get(k,1.8)
        for a,b in zip(p[:-1],p[1:]):
            z=Z[zk((a[0]+b[0])/2,(a[1]+b[1])/2)]; d=math.dist(a,b)
            if d<.05: continue
            if k in('wall','retaining_wall'):
                au_=len(AUT.query(Point((a[0]+b[0])/2,(a[1]+b[1])/2),predicate='dwithin',distance=30))>0;caja(z,'muro',[a,b],.22,0,max(h,2.6) if au_ and k=='wall' else h,3 if au_ else 0,(.86,.9,.8) if au_ else (.95,.85,.78))      # junto a la autovía: pantalla acústica de hormigón
            elif k=='hedge': caja(z,'seto',[a,b],.7,0,h,0,G)
            else: quad(z,'valla',a,b,HA,h,((b[1]-a[1])/d,0,(b[0]-a[0])/d),0,d,0,h,(0 if k=='fence' else 1,0),G)
for L in vias:
    for s in(-.72,.72):
        r=L.offset_curve(s)
        for g in (r.geoms if hasattr(r,'geoms') else [r]):
            c=list(g.coords)
            for a,b in zip(c[:-1],c[1:]):
                m=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
                if len(CBT.query(m,predicate='within')): continue
                caja(Z[zk(m.x,m.y)],'suelo',[a,b],.07,HA,HA+.12,0,(.8,.7,.62))
# el uv de caja() en 'suelo' lleva la capa en uv.x: corregir
# ---------------------------------------------------------------- marcas viales
ELV={id(c['L']):c for c in calles if c['el'] is not None}
for c in calles:
    if c['el'] is not None: c['ap']=[0,0]
AV.pinta(VI,Z,zk,OFF);AV.carteles(VI,Z,zk,ways,tn)
def raya(L,off,w,trazo,hueco,ini=0,fin=None,col=G):
    fin=L.length if fin is None else fin; d=ini; ce=ELV.get(id(L))
    while d<fin-.3:
        e=min(d+trazo,fin); a=L.interpolate(d);b=L.interpolate(e); l=math.dist((a.x,a.y),(b.x,b.y))
        if l>.2:
            nx,ny=(b.y-a.y)/l,-(b.x-a.x)/l; z=Z[zk(a.x,a.y)]; q=[]
            y0=y1=.012
            if ce is not None:
                (s0,e0),(s1,e1)=VI.alt(ce,d),VI.alt(ce,e)
                if s0 or s1: OFF[0]=0.;y0,y1=e0+.035,e1+.035
            for p,s,y_ in((a,off-w/2,y0),(b,off-w/2,y1),(b,off+w/2,y1),(a,off+w/2,y0)): q.append((p.x+nx*s,y_,-(p.y+ny*s)))
            z.add('marca',[q[0],q[2],q[3],q[0],q[1],q[2]][::-1],[(0,1,0)]*6,[(0,0)]*6,[(0,0)]*6,[col]*6);OFF[0]=np.nan
        d=e+hueco
cruces=[P[n] for n,g in grado.items() if g>=3 and n in P]; XT=STRtree([Point(c) for c in cruces])
def libre(L):       # tramos lejos de los cruces
    s=[d for d in np.arange(0,L.length,1.) if not len(XT.query(L.interpolate(d),predicate='dwithin',distance=9))]
    out=[]
    for d in s:
        if out and d-out[-1][1]<=1.01: out[-1][1]=d
        else: out.append([d,d])
    return [o for o in out if o[1]-o[0]>4]
porn=collections.defaultdict(list)
for i,c in enumerate(calles):
    for n in c['ns']: porn[n].append(i)
for c in calles:
    if c['c']=='service': continue
    if AV.es_auto(c): AV.marcas(VI,c,raya);continue
    tr_=libre(c['L']); apw=[{0:0,1:2.1,2:4.3,3:4.8}[a] for a in c['ap']]; util=c['W']-sum(apw); cen=(apw[0]-apw[1])/2   # + = derecha
    c['cen']=cen;c['util']=util
    nl=max(1,min(c['lan'],int(util/2.6)));c['nl']=nl
    for a,b in tr_:
        if nl>1:
            for k in range(1,nl):
                o=cen-util/2+util*k/nl
                if not c['uno'] and k==nl//2 and nl%2==0: raya(c['L'],o,.12,4,.0 if c['c'] in('primary','secondary') else 3,a,b)
                else: raya(c['L'],o,.11,2,3.5 if c['uno'] else 4,a,b)
        for s,l in((-1,0),(1,1)):
            if c['ap'][l]:
                raya(c['L'],s*(c['W']/2-apw[l]),.09,3,0,a,b,(.85,.85,.85))
                hue={1:5.4,2:3.2,3:2.6}[c['ap'][l]]; d=a+1.5
                while d<b-hue:
                    r=random.random()
                    if r<.7:
                        p=c['L'].interpolate(d+hue/2);q=c['L'].interpolate(d+hue/2+.3);l_=max(.01,math.dist((p.x,p.y),(q.x,q.y)));ux,uy=(q.x-p.x)/l_,(q.y-p.y)/l_
                        o=s*(c['W']/2-apw[l]/2);x,y=p.x+uy*o,p.y-ux*o
                        rot=math.atan2(ux,-uy)+(0 if (s>0 or c['uno']) else math.pi)
                        if c['ap'][l]==2: rot+=s*-.9
                        if c['ap'][l]==3: rot+=math.pi/2
                        cc=BT.query(Point(x,y),predicate='dwithin',distance=1.1)
                        if not len(cc): Z[zk(x,y)].i['coche'].append((x,0,-y,rot,random.randrange(5),random.random()))
                    d+=hue
npaso=0
for n,t in tn.items():
    if n not in P: continue
    x,y=P[n]; h=t.get('highway')
    if h in('crossing','traffic_signals') and porn.get(n):
        ci=porn[n][0];c=calles[ci];L=c['L'];d=L.project(Point(x,y))
        if c['el'] is not None and VI.alt(c,d)[0]: continue
        a=L.interpolate(max(0,d-1));b=L.interpolate(min(L.length,d+1));l=max(.01,math.dist((a.x,a.y),(b.x,b.y)));ux,uy=(b.x-a.x)/l,(b.y-a.y)/l
        if h=='crossing' and t.get('crossing')!='unmarked':
            npaso+=1; W=c['W']; k=int(W/1.0)
            for i in range(k):
                o=-W/2+W*(i+.5)/k; q=[]
                for s,e in((-2,-.25),(2,-.25),(2,.25),(-2,.25)): q.append((x+ux*s+uy*(o+e),.014,-(y+uy*s-ux*(o+e))))
                Z[zk(x,y)].add('marca',[q[2],q[1],q[0],q[3],q[2],q[0]],[(0,1,0)]*6,[(0,0)]*6,[(0,0)]*6,[G]*6)
        if h=='traffic_signals' or t.get('crossing')=='traffic_signals' or t.get('crossing:signals')=='yes':
            for s in ((1,) if c['uno'] else (1,-1)):
                o=c['W']/2+.45; px,py=x+uy*o*s-ux*2.6*s,y-ux*o*s-uy*2.6*s
                Z[zk(px,py)].i['semaforo'].append((px,HA,-py,math.atan2(ux*s,-uy*s),1,(n%97)/97))
print('pasos de cebra',npaso)
# ---------------------------------------------------------------- mobiliario y árboles
def calle_cerca(x,y,r=25,cl=None):
    i=CT.query_nearest(Point(x,y),max_distance=r)
    if not len(i): return None
    c=calles[i[0]];d=c['L'].project(Point(x,y));q=c['L'].interpolate(d);return c,q
def mira(x,y,r=25):
    q=calle_cerca(x,y,r)
    return 0. if not q else math.atan2(q[1].x-x,-(q[1].y-y))
def fuera(x,y,m=.6):      # empuja a la acera lo que caiga en calzada
    i=CBT.query(Point(x,y),predicate='within')
    if len(i):
        c=calles[i[0]];q=c['L'].interpolate(c['L'].project(Point(x,y)));d=math.dist((x,y),(q.x,q.y))
        if d<.1: return x,y
        k=(c['W']/2+m)/d; return q.x+(x-q.x)*k,q.y+(y-q.y)*k
    return x,y
MOB=dict(bench='banco',waste_basket='papelera',recycling='contenedor',drinking_water='fuente',bicycle_parking='aparcabicis')
lamps=[]
for n,t in tn.items():
    if n not in P: continue
    x,y=P[n];z=Z[zk(x,y)]
    if t.get('natural')=='tree':
        if len(BT.query(Point(x,y),predicate='within')) or dentro_act(x,y): continue
        s=(t.get('species','')+t.get('genus','')).lower();r=h01(n)
        k='pino' if 'pinus' in s or t.get('leaf_type')=='needleleaved' else 'cipres' if 'cupre' in s else 'arbol'
        z=Z[zk(x,y)];z.i[k].append((x,HA,-y,r*6.283,.75+h01(n+1)*.5,h01(n+2)))
    elif t.get('highway')=='street_lamp': x,y=fuera(x,y,.4);lamps.append((x,y))
    elif t.get('amenity') in MOB:
        x,y=fuera(x,y); k=MOB[t['amenity']]
        for j in range(3 if k=='contenedor' else 1): Z[zk(x,y)].i[k].append((x+j*1.9*math.cos(mira(x,y)),HA,-(y)-j*1.9*math.sin(-mira(x,y))*-1,mira(x,y),1,(h01(n)+j*.37)%1))
    elif t.get('highway')=='bus_stop': x,y=fuera(x,y,1.2);Z[zk(x,y)].i['parada'].append((x,HA,-y,mira(x,y),1,0));Z[zk(x,y)].rot.append(('bus',t.get('name',''),x,2.75,-y,mira(x,y)))
    elif t.get('railway')=='subway_entrance': z.i['metro'].append((x,HA,-y,mira(x,y),1,0));z.rot.append(('metro',t.get('name','Metro'),x,3.1,-y,mira(x,y)))
for ns,t in ways.values():
    if t.get('natural')=='tree_row':
        p=pts(ns)
        if len(p)>1:
            L=LineString(p)
            for d in np.arange(0,L.length,7):
                q=L.interpolate(d);Z[zk(q.x,q.y)].i['arbol'].append((q.x,HA,-q.y,h01(d)*6.28,.7+h01((d,1))*.5,h01((d,2))))
LAM={};reales=len(lamps); LT=STRtree([Point(l) for l in lamps]); nuevas=[]
for c in calles:       # solo donde el mapa no tiene ninguna farola registrada
    if c['c']=='service': continue
    L=c['L'];k=0;au=AV.es_auto(c)
    if au and c['t'].get('lit')=='no': continue
    for d in np.arange(8,L.length,42 if au else 28):
        q=L.interpolate(d)
        if len(LT.query(q,predicate='dwithin',distance=40)): continue
        e=L.interpolate(min(L.length,d+.5));l=math.dist((q.x,q.y),(e.x,e.y))
        if l<.1: continue
        s=1 if k%2 or c['uno'] else -1;k+=1;o=(c['hr']+1.3) if au else s*(c['W']/2+.5);x,y=q.x+(e.y-q.y)/l*o,q.y-(e.x-q.x)/l*o
        if len(CBT.query(Point(x,y),predicate='within')) or len(BT.query(Point(x,y),predicate='dwithin',distance=.5)) or any(math.dist((x,y),m)<18 for m in nuevas[-60:]): continue
        nuevas.append((x,y));LAM[(x,y)]=(max(0.,VI.alt(c,d)[1]-HT(x,y)) if c['el'] is not None else 0.,1.45 if au else 1)
for i,(x,y) in enumerate(lamps+nuevas): Z[zk(x,y)].i['farola'].append((x,HA+LAM.get((x,y),(0,1))[0],-y,mira(x,y),LAM.get((x,y),(0,1))[1],h01(i)))
print('farolas reales',reales,'añadidas',len(nuevas))
# rótulos reales de comercios
FC=STRtree([LineString([f[1],f[2]]) for f in fach]); nr=0
def rot(t,x,y):
    global nr
    k=t.get('shop') or t.get('amenity');nm=t.get('name') or t.get('brand')
    if not nm or not(t.get('shop') or t.get('amenity') in('restaurant','cafe','bar','pub','fast_food','pharmacy','bank','school','library','place_of_worship','clinic','post_office','cinema','dentist')): return
    i=FC.query_nearest(Point(x,y),max_distance=16)
    if not len(i): return
    c,a,b,n,L,bi=fach[i[0]];g=LineString([a,b]);d=min(max(g.project(Point(x,y)),min(2,L/2)),max(L-2,L/2));q=g.interpolate(d)
    Z[zk(q.x,q.y)].rot.append((k,nm[:26],q.x+n[0]*.12,3.15,-(q.y+n[1]*.12),math.atan2(n[0],-n[1])));nr+=1
for n,t in tn.items():
    if n in P: rot(t,*P[n])
for g,t in areas:
    if t.get('shop') or t.get('amenity'): c=g.representative_point();rot(t,c.x,c.y)
print('rótulos',nr)
# ---------------------------------------------------------------- guardar
import plaza as PZ,pickle
PZ.monta(globals(),[pickle.load(open(f'{CAC}/{a}_{b}.pkl','rb'))['m'] for a in(-1,0) for b in(-1,0) if os.path.exists(f'{CAC}/{a}_{b}.pkl')])
for k_ in list(PZ.Z2): Z[k_]
import zstandard;ZC=zstandard.ZstdCompressor(level=19,threads=2);FMT=[]; tot=0; nz=0
for (kx,ky) in list(Z):
    z=Z.pop((kx,ky))
    if kx not in KX or ky not in KY or os.environ.get('SOLOZ') and f'{kx},{ky}' not in os.environ['SOLOZ'].split(): continue
    RE=PZ.limpia((kx,ky),z,une_real((kx,ky),z))
    for k in set(z.m)|set(RE):
        a_=z.m[k] if k in z.m else None;e_=RE.get(k)
        if e_ is not None: z.m[k]=e_ if a_ is None or not len(a_[0]) else tuple(np.concatenate([np.array(a_[w],np.float32).reshape((-1,)+e_[w].shape[1:]),e_[w]]) for w in range(6))
    cab={'s':[],'i':{},'r':[list(r[:2])+[round(float(v),2) for v in(r[2],r[3]+HT(r[2],-r[4]),r[4],r[5])] for r in z.rot]};bl=[];off=0
    for k,(p,n,u,u2,c,of) in z.m.items():
        if k in('suelo','techo') : u2=[(0,0)]*len(p) if False else u2
        arr=np.zeros((len(p),14),np.float32);arr[:,0:3]=p;arr[:,3:6]=n;arr[:,6:8]=u;arr[:,8:10]=u2;arr[:,10:13]=c;arr[:,13]=1;of=np.array(of)
        if k=='foto': arr=np.c_[arr,np.array(z.at,np.float32)]
        if k in('suelo','techo','puente'):       # caja() guarda la capa en uv2
            m=(arr[:,6]==0)&(arr[:,8]>0);arr[m,6]=arr[m,8]
        fij=np.isfinite(of);arr[fij,1]+=of[fij];lib_=arr[~fij]
        if len(lib_):
            lib_=RL.corta(lib_.reshape(-1,3,lib_.shape[1])).reshape(-1,lib_.shape[1]);ar_=lib_[:,4]>.9;lib_[:,1]+=RL.h(lib_[:,0],lib_[:,2])
            if ar_.any(): lib_[ar_,3:6]=RL.normal(lib_[ar_,0],lib_[ar_,2])
        arr=np.concatenate([arr[fij],lib_]).astype(np.float32)
        arr=np.round(arr,5 if k=='foto' else 3);arr[:,3:6]=np.round(arr[:,3:6],2);t3=arr.reshape(-1,3,arr.shape[1]);ce=t3[:,:,[0,2]].mean(1)//20;t3=t3[np.lexsort((ce[:,1],ce[:,0]))];arr=t3.reshape(-1,arr.shape[1])
        _,pr,inv=np.unique(arr,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);od=np.argsort(pr);rk=np.empty(len(od),int);rk[od]=np.arange(len(od));un=arr[pr[od]];inv=rk[inv]      # por orden de aparición: comprime mucho mejor
        cc=np.clip(un[:,10:14]*127.5,0,255).astype(np.uint8)       # color a mitad de escala (permite >1)
        partes_=[un[:,0:3].tobytes(),un[:,3:6].tobytes(),un[:,6:8].tobytes(),un[:,8:10].tobytes(),(un[:,10:14]*.5).astype(np.float32).tobytes(),inv.astype(np.int32).tobytes()]
        cab['s'].append([k,len(un),len(inv)]);bl+=partes_
        if k=='foto': bl.append((un[:,14:16]).astype(np.float32).tobytes())
    for k,v in z.i.items():
        a=np.array(v,np.float32).reshape(-1,6)
        if k not in('toldo','aire') and len(a): a[:,1]+=RL.h(a[:,0],a[:,2])
        cab['i'][k]=len(a);bl.append(a.tobytes())
    h=json.dumps(cab,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    raw=np.uint32(len(h)).tobytes()+h+b''.join(bl);co=ZC.compress(raw)
    open(f'{OUT}/z_{kx}_{-ky-1}.bin','wb').write(np.uint32(len(raw)).tobytes()+co);tot+=len(co);nz+=1
print('zonas',nz,'MB',round(tot/1e6,1))
# red de calles para tráfico, GPS y nombres
idx={};nod=[];ar=[]
def nid(n):
    if n not in idx: idx[n]=len(nod);nod.append([round(P[n][0],2),round(-P[n][1],2)])
    return idx[n]
sem={n for n,t in tn.items() if t.get('highway')=='traffic_signals' or t.get('crossing')=='traffic_signals'}
noms=[];ni={}
for c in calles:
    if c['nom'] not in ni: ni[c['nom']]=len(noms);noms.append(c['nom'])
    ns=c['ns'];s=0
    try:v=int(c['v'])
    except:v={'motorway':90,'primary':50,'secondary':50,'tertiary':40,'service':15}.get(c['c'],30)
    for i in range(1,len(ns)):
        if i==len(ns)-1 or grado[ns[i]]>2:
            seg=ns[s:i+1];ptl=[q for n in seg for q in(P[n][0],-P[n][1])];ex=[]
            if c['el'] is not None:         # calzada elevada: puntos cada 6 m con su cota
                d0,d1=[c['L'].project(Point(P[n])) for n in(seg[0],seg[-1])];d0=0. if s==0 else d0;d1=c['L'].length if i==len(ns)-1 else d1;mm=[d0]+[d for d in c['s'] if d0+.5<d<d1-.5]+[d1];ptl=[];co=[]
                for d in mm: q=c['L'].interpolate(d);ptl+=[q.x,-q.y];v_=VI.alt(c,d);co.append(round(v_[1],2) if v_[0] else None)
                if any(v_ is not None for v_ in co): ex=[co]
            ar.append([nid(seg[0]),nid(seg[-1]),[round(q,2) for q in ptl],int(c['uno']),c.get('nl',1),round(c['W'],1),round(c.get('cen',0),2),round(c.get('util',c['W']),2),ni[c['nom']],v,['motorway','primary','secondary','tertiary','residential','service'].index(c['c'].replace('_link','') if c['c'].replace('_link','') in('motorway','primary','secondary','tertiary','service') else 'residential'),int(any(n in sem for n in seg))]+ex);s=i
pn=[];pi={};pa=[]
def pid(n):
    if n not in pi: pi[n]=len(pn);pn.append([round(P[n][0],2),round(-P[n][1],2)])
    return pi[n]
for ns,t in ways.values():
    if t.get('highway') in('footway','pedestrian','path') and 'tunnel' not in t and not t.get('layer','0').startswith('-') and t.get('area')!='yes':
        q=[n for n in ns if n in P]
        for a,b in zip(q[:-1],q[1:]): pa.append([pid(a),pid(b),int(t.get('footway')=='crossing')])
par=[[round(v,1) for a,b in g.simplify(2).exterior.coords for v in(a,-b)] for g,k,pr,l,_ in AR if k=='suelo' and pr in(5,6) and g.area>400]
j=json.dumps(dict(nodos=nod,aristas=ar,nombres=noms,pn=pn,pa=pa,parques=par),ensure_ascii=False,separators=(',',':')).encode()
open(f'{OUT}/red.bin','wb').write(np.uint32(len(j)).tobytes()+zlib.compress(j,9));print('red',len(nod),len(ar),'peatonal',len(pn),len(pa),len(j))
