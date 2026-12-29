"""Autovías, enlaces y puentes: perfil en altura real (vuelo municipal), tableros, pilares, terraplenes, barreras, marcas y pórticos."""
import math,heapq,collections,numpy as np,shapely
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import substring,unary_union
from scipy.ndimage import median_filter,gaussian_filter1d
G=(1,1,1);HA=.14
def es_auto(c): return c['c'].startswith('motorway')
def anchos(c):
    """semianchos izquierdo y derecho desde el eje"""
    e=c['lan']*1.75
    return (e+1.,e+2.5) if c['c']=='motorway' else (e+.7,e+1.5)
class Vias:
    def __init__(s,calles,ways,grado,P,RL,dsm):
        s.C=calles;s.W=ways;s.RL=RL;s.P=P;s.A=np.load(dsm);s.grado=grado;s.uni=None
        for i,c in enumerate(calles):
            t=ways[c['id']][1];c['t']=t;c['i']=i;c['pte']=bool(t.get('bridge')) and t.get('bridge')!='no'
            if es_auto(c): c['hl'],c['hr']=anchos(c);c['W']=c['hl']+c['hr'];c['ap']=[0,0]
            else: c['hl']=c['hr']=c['W']/2
        s.perfiles()
        for c in calles:
            L=c['L'];o=(c['hr']-c['hl'])/2;Lo=L.offset_curve(-o) if abs(o)>.01 else L
            if Lo.is_empty or Lo.geom_type!='LineString': Lo=L
            c['Lo']=Lo;c['cb']=Lo.buffer(c['W']/2,quad_segs=5)
            if c['el'] is None: c['cbg']=c['cb'];continue
            g=[]
            for a,b in c['llano']:
                q=substring(L,a,b)
                if q.length<.2: continue
                q=q.offset_curve(-o) if abs(o)>.01 else q;g.append(q.buffer(c['W']/2,cap_style='flat',quad_segs=5))
                for d in(a,b):
                    if d<.01 or d>L.length-.01: g.append(L.interpolate(d).buffer(min(c['hl'],c['hr'])))
            c['cbg']=unary_union(g) if g else Polygon()
        s.T=shapely.STRtree([c['cb'] for c in calles])
    def h(s,x,y): return s.RL.h(np.asarray(x,float),-np.asarray(y,float))
    def dsm(s,x,y):
        A=s.A;o=[]
        for a,b in zip(np.atleast_1d(x),np.atleast_1d(y)):
            i=int((a+3000)/2);j=int((-b+1900)/2);q=A[max(0,j-1):j+2,max(0,i-1):i+2];q=q[np.isfinite(q)] if q.size else q;o.append(np.percentile(q,40)-s.RL.o if q.size>3 else np.nan)
        return np.array(o)
    def muestras(s,L):
        v=[L.project(Point(p)) for p in L.coords];v[0]=0;v[-1]=L.length;o=[0.]
        for a,b in zip(v[:-1],v[1:]):
            n=max(1,int(math.ceil((b-a)/6)));o+=[a+(b-a)*k/n for k in range(1,n+1)]
        return np.maximum.accumulate(np.array(o))
    def perfiles(s):
        C=s.C;nod=collections.defaultdict(list)
        for c in C:
            c['el']=None;c['s']=s.muestras(c['L']);q=[c['L'].interpolate(d) for d in c['s']];c['xy']=np.array([(p.x,p.y) for p in q]);c['H']=s.h(c['xy'][:,0],c['xy'][:,1])
            for n in(c['ns'][0],c['ns'][-1]): nod[n].append(c)
        sd=lambda c,k:c['s'][k]
        pts=[]
        for c in C:
            if not c['pte']: continue
            e=s.dsm(c['xy'][:,0],c['xy'][:,1]);H=c['H']
            if np.isfinite(e).mean()<.5: e=np.linspace(H[0],H[-1],len(H))+6.
            else:
                k=np.arange(len(e));m=np.isfinite(e);e=np.interp(k,k[m],e[m]);n=min(len(e),5)|1;e=median_filter(e,n if n<=len(e) else 1,mode='nearest');e=gaussian_filter1d(e,1.2,mode='nearest')
            if (e-H).max()<1.7: c['pte']=False;continue
            c['E']=np.maximum(e,H);pts.append(c)
        D={};col=[];ini={}
        for c in pts:
            for n,k in((c['ns'][0],0),(c['ns'][-1],-1)):
                D[n]=0.;ini[n]=c['E'][k]-c['H'][k];heapq.heappush(col,(0.,str(n),n))
        hecho=set();toca=set()
        while col:
            d,_,n=heapq.heappop(col)
            if n in hecho: continue
            hecho.add(n)
            if d>230: continue
            x,y=s.P[n];dl=float(s.dsm(x,y)[0]-s.h([x],[y])[0]);dl=6*max(0,1-d/110) if not np.isfinite(dl) else dl
            urb=[c for c in nod[n] if not es_auto(c) and not c['pte']]
            if d>0 and (dl<.4 or s.grado[n]>=3 and urb and dl<1.5): D[n]=d;ini[n]=0.;continue
            ini.setdefault(n,max(0.,dl))
            for c in nod[n]:
                if c['pte'] or c['c']=='service' and d>0: continue
                toca.add(c['i']);m=c['ns'][-1] if c['ns'][0]==n else c['ns'][0];nd=d+c['L'].length
                if nd<D.get(m,1e9): D[m]=nd;heapq.heappush(col,(nd,str(m),m))
        for i in toca:
            c=C[i];H=c['H'];L=c['L'].length;a,b=c['ns'][0],c['ns'][-1];da,db=D.get(a,1e9),D.get(b,1e9);dist=np.minimum(da+c['s'],db+L-c['s']);e=s.dsm(c['xy'][:,0],c['xy'][:,1]);dl=np.where(np.isfinite(e),e-H,6*np.clip(1-dist/110,0,1));dl=np.clip(dl,0,14)
            n=min(len(dl),5);n-=1-n%2;dl=median_filter(dl,max(1,n),mode='nearest');dl=dl*np.clip((230-dist)/60,0,1);dl=np.where(dl<.3,0,dl);dl=gaussian_filter1d(dl,1.2,mode='nearest')
            for v,sx in((ini.get(a),c['s']),(ini.get(b),L-c['s'])):         # empalme con lo que ya hay en cada nudo
                if v is None: continue
                k0=0 if sx is c['s'] else -1;f=np.clip(1-sx/28.,0,1);dl=dl+(v-dl[k0])*f
            c['E']=H+np.maximum(dl,0)
        # cotas iguales en los nudos compartidos
        for n,l in nod.items():
            q=[(c,0 if c['ns'][0]==n else -1) for c in l if 'E' in c]
            if len(q)<2: continue
            if any('E' not in c for c in l): m=s.h([s.P[n][0]],[s.P[n][1]])[0] if ini.get(n,0)<.4 else np.mean([c['E'][k] for c,k in q])
            else: m=np.mean([c['E'][k] for c,k in q])
            for c,k in q:
                sx=c['s'] if k==0 else c['L'].length-c['s'];c['E']=np.maximum(c['H'],c['E']+(m-c['E'][k])*np.clip(1-sx/24.,0,1))
        for c in C:
            if 'E' not in c: continue
            d=c['E']-c['H'];al=d>.06
            if not al.any() or d.max()<.5: c['pte']=False;del c['E'];continue
            al2=al.copy();al2[1:]|=al[:-1];al2[:-1]|=al[1:];c['el']=al2;c['d']=d;tr=[];k=0;n=len(al2);ll=[]
            while k<n:
                j=k
                while j+1<n and al2[j+1]==al2[k]: j+=1
                if al2[k] and j>k: tr.append((k,j))
                k=j+1
            c['tramos']=tr;u=0.
            for a,b in tr:
                if c['s'][a]>u: ll.append((u,c['s'][a]))
                u=c['s'][b]
            if u<c['L'].length: ll.append((u,c['L'].length))
            c['llano']=ll
    def alt(s,c,d):
        """(elevada, cota absoluta) a d metros"""
        if c['el'] is None: p=c['L'].interpolate(d);return False,float(s.h([p.x],[p.y])[0])
        for a,b in c['tramos']:
            if c['s'][a]-1e-6<=d<=c['s'][b]+1e-6: return True,float(np.interp(d,c['s'],c['E']))
        p=c['L'].interpolate(d);return False,float(s.h([p.x],[p.y])[0])
    def fusion(s,x,y,e,i,solo=None):
        """otra calzada a la misma altura en ese punto"""
        for j in s.T.query(Point(x,y),predicate='within'):
            if j==i: continue
            o=s.C[j]
            if solo and not solo(o): continue
            if abs(s.alt(o,o['L'].project(Point(x,y)))[1]-e)<1.4: return o
        return None
    def normales(s,c):
        X=c['xy'];d=np.gradient(X,axis=0);l=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6);return np.c_[d[:,1]/l,-d[:,0]/l]      # a la derecha
def pinta(V,Z,zk,OFF,z_add_nan=float('nan'),dest=None,salidas=None):
    nb=np_=nq=0
    def q(k,P,n,uv2,tint,uv=None,fijo=True):
        """P: 4 puntos (E,N,cota)"""
        W=[np.array([p[0],p[2],-p[1]]) for p in P];n=np.asarray(n,float);n=n/max(1e-9,np.linalg.norm(n));cr=np.cross(W[1]-W[0],W[2]-W[0]);o=(0,1,2,0,2,3) if np.dot(cr,n)<=0 else (0,2,1,0,3,2)
        m=(P[0][0]+P[2][0])/2,(P[0][1]+P[2][1])/2;OFF[0]=0. if fijo else z_add_nan;Z[zk(*m)].add(k,[tuple(W[i]) for i in o],[tuple(n)]*6,[(uv or [(0,0)]*4)[i] for i in o],[uv2]*6,[tint]*6);OFF[0]=z_add_nan
    HOR=(.92,.90,.86);HOR2=(.8,.79,.76);ACE=(.30,.31,.32)
    for c in V.C:
        au=es_auto(c)
        if not au and c['el'] is None: continue
        X=c['xy'];N=V.normales(c);S=c['s'];hl,hr=c['hl'],c['hr'];i=c['i'];el=c['el']
        cot=c['E'] if el is not None else c['H'];A=X-N*hl;B=X+N*hr
        for k in range(len(S)-1):
            alza=el is not None and any(a<=k<b for a,b in c['tramos']);e0,e1=cot[k],cot[k+1];pm=(X[k]+X[k+1])/2;em=(e0+e1)/2;dm=max(c['d'][k],c['d'][k+1]) if alza else 0.;u=X[k+1]-X[k];lu=np.hypot(*u)
            if lu<.05: continue
            pte=c['pte'] and dm>1.2
            if alza:
                q('puente',[(*A[k],e0+.015),(*A[k+1],e1+.015),(*B[k+1],e1+.015),(*B[k],e0+.015)],(0,1,0),(0,0),G,[(0,0)]*4)
                if pte: q('muro',[(*A[k],e0-1.),(*A[k+1],e1-1.),(*B[k+1],e1-1.),(*B[k],e0-1.)],(0,-1,0),(3,.3),HOR2)
            for sg,E_,h in((-1,A,hl),(1,B,hr)):
                n2=(N[k]+N[k+1])/2*sg;nor=(n2[0],0,-n2[1]);p0,p1=E_[k],E_[k+1];mid=(p0+p1)/2;f=V.fusion(mid[0]+n2[0]*.15,mid[1]+n2[1]*.15,em,i)
                if alza and f is None or alza and pte:
                    if pte: q('muro',[(*p0,e0-1.),(*p0,e0+.02),(*p1,e1+.02),(*p1,e1-1.)],nor,(3,.3),HOR2)
                    else:           # terraplén, o muro si no cabe
                        g0,g1=[float(V.h([p[0]],[p[1]])[0]) for p in(p0,p1)];w0,w1=max(.1,e0-g0)*1.6,max(.1,e1-g1)*1.6;t0,t1=p0+n2*w0,p1+n2*w1;tm=(t0+t1)/2
                        if len([j for j in V.T.query(LineString([mid+n2*.3,tm]),predicate='intersects') if j!=i]) or max(e0-g0,e1-g1)>7: q('muro',[(*p0,min(g0,e0)-1.),(*p0,e0+.02),(*p1,e1+.02),(*p1,min(g1,e1)-1.)],nor,(3,.3),HOR2)
                        else:
                            y0,y1=[float(V.h([p[0]],[p[1]])[0]) for p in(t0,t1)];q('puente',[(*p0,e0),(*p1,e1),(*t1,y1),(*t0,y0)],(n2[0],1.2,-n2[1]),(4,0),(.92,.95,.8),[(4,0)]*4)
                if f is not None: continue
                if not au and not alza: continue
                if not alza:       # a nivel: se abre donde cruza o entra otra calle
                    if len([j for j in V.T.query(Point(*mid),predicate='dwithin',distance=2.2) if j!=i and not (es_auto(V.C[j]) and sg<0) and V.C[j]['el'] is None]): continue
                b0,b1=p0+n2*.35,p1+n2*.35;fj=alza
                y=lambda e,v:(e if fj else 0.)+v
                if pte:             # pretil de hormigón con barandilla
                    q('muro',[(*p0,y(e0,0)),(*p0,y(e0,.8)),(*p1,y(e1,.8)),(*p1,y(e1,0))],[-w for w in nor],(3,.6),HOR);q('muro',[(*b0,y(e0,-.6)),(*b0,y(e0,.8)),(*b1,y(e1,.8)),(*b1,y(e1,-.6))],nor,(3,.6),HOR);q('muro',[(*p0,y(e0,.8)),(*p1,y(e1,.8)),(*b1,y(e1,.8)),(*b0,y(e0,.8))],(0,1,0),(3,.6),HOR)
                    c0,c1=(p0+b0)/2,(p1+b1)/2;q('balcon',[(*c0,y(e0,1.02)),(*c0,y(e0,1.12)),(*c1,y(e1,1.12)),(*c1,y(e1,1.02))],nor,(.5,100.),ACE);q('detalle',[(*c0,y(e0,.8)),(*c0,y(e0,1.1)),(*(c0+u/lu*.08),y(e0,1.1)),(*(c0+u/lu*.08),y(e0,.8))],nor,(.5,100.),ACE);nb+=1;continue
                jer=None
                if sg<0 and au and not alza:       # mediana estrecha: muro de hormigón tipo New Jersey
                    for j in V.T.query(Point(*mid),predicate='dwithin',distance=3.4):
                        o=V.C[j]
                        if j!=i and o['c']=='motorway' and c['c']=='motorway' and o['el'] is None:
                            d_=o['L'].project(Point(*mid));a_=o['L'].interpolate(max(0,d_-1));b_=o['L'].interpolate(min(o['L'].length,d_+1))
                            if (b_.x-a_.x)*u[0]+(b_.y-a_.y)*u[1]<0: jer=(j,V.C[j]['cb'].distance(Point(*mid)))
                if jer:
                    if jer[1]<1.5 and jer[0]<i: continue
                    g=jer[1]/2 if jer[1]<1.5 else .4;m0,m1=p0+n2*g,p1+n2*g
                    for w_ in(1,-1):
                        nn=n2*w_;a=[m0+nn*.3,m1+nn*.3];bb=[m0+nn*.13,m1+nn*.13];cc=[m0+nn*.08,m1+nn*.08];nr=(nn[0],.4,-nn[1])
                        q('muro',[(*a[0],0.),(*bb[0],.3),(*bb[1],.3),(*a[1],0.)],nr,(3,.6),HOR,fijo=False);q('muro',[(*bb[0],.3),(*cc[0],.85),(*cc[1],.85),(*bb[1],.3)],nr,(3,.6),HOR,fijo=False)
                    q('muro',[(*(m0-n2*.08),.85),(*(m1-n2*.08),.85),(*(m1+n2*.08),.85),(*(m0+n2*.08),.85)],(0,1,0),(3,.6),HOR,fijo=False);nb+=1;continue
                # bionda metálica
                q('bionda',[(*b0,y(e0,.44)),(*b0,y(e0,.76)),(*b1,y(e1,.76)),(*b1,y(e1,.44))],[-w for w in nor],(6.05,math.floor(lu*100)+.031),(.33,.34,.35),[(0,0),(0,1),(1,1),(1,0)],fijo=fj)
                for r in np.arange(0,1,4./max(4.,lu)):
                    p=b0+(b1-b0)*r+n2*.08;e_=e0+(e1-e0)*r;w=u/lu*.06;q('detalle',[(*(p-w),y(e_,-.1)),(*(p-w),y(e_,.72)),(*(p+w),y(e_,.72)),(*(p+w),y(e_,-.1))],[-w_ for w_ in nor],(.5,100.),ACE,fijo=fj)
                nb+=1
        # discos en los nudos elevados (sin cuñas) y estribos y pilares
        if el is not None:
            for a,b in c['tramos']:
                for k in(a,b):
                    if c['d'][k]<.06: continue
                    r=min(hl,hr);p=X[k];y=cot[k]
                    if k in(0,len(S)-1):
                        for w in range(6): t=[(p[0]+math.cos(math.pi*(w+j)/3)*r,p[1]+math.sin(math.pi*(w+j)/3)*r,y+.005) for j in(0,1)];q('puente',[(p[0],p[1],y+.005),t[0],t[1],t[1]],(0,1,0),(0,0),G)
            if c['pte']:
                for k in(0,len(S)-1):
                    d=c['d'][k]
                    if d<1.2 or V.C and any(o is not c and o['pte'] for o in V.C if o['ns'][0]==c['ns'][k and -1] or o['ns'][-1]==c['ns'][k and -1]): continue
                    t=(X[1]-X[0]) if k==0 else (X[-1]-X[-2]);t=t/np.hypot(*t)*(1 if k==0 else -1);q('muro',[(*A[k],c['H'][k]-1.5),(*A[k],cot[k]-.02),(*B[k],cot[k]-.02),(*B[k],c['H'][k]-1.5)],(t[0],0,-t[1]),(3,.3),HOR2)
                L=c['L'].length;n=int(L//24)
                for w in range(1,n+1):
                    s0=L*w/(n+1);p=c['Lo'].interpolate(min(s0,c['Lo'].length));e=float(np.interp(s0,S,c['E']));g=float(V.h([p.x],[p.y])[0])
                    if e-g<2.6: continue
                    k=int(np.argmin(abs(S-s0)));nn=N[k];tt=np.array([-nn[1],nn[0]]);an=c['W'];cols=[0.] if an<9 else [-an*.27,an*.27];ok=True
                    for o in cols:
                        x,y_=p.x+nn[0]*o,p.y+nn[1]*o
                        for j in V.T.query(Point(x,y_),predicate='dwithin',distance=1.):
                            if j!=i and V.alt(V.C[j],V.C[j]['L'].project(Point(x,y_)))[1]<e-2.5: ok=False
                    if not ok: continue
                    np_+=1
                    def bloque(cx,cy,ax,ay,y0,y1):
                        K=[np.array([cx,cy])+nn*ax*a+tt*ay*b for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
                        for a in range(4):
                            m=(K[a]+K[(a+1)%4])/2-np.array([cx,cy]);q('muro',[(*K[a],y0),(*K[a],y1),(*K[(a+1)%4],y1),(*K[(a+1)%4],y0)],(m[0],0,-m[1]),(3,.3),HOR2)
                    for o in cols: bloque(p.x+nn[0]*o,p.y+nn[1]*o,.55,.55,g-1.,e-1.7)
                    bloque(p.x,p.y,min(an*.44,an/2),.7,e-1.75,e-.98)
    print('  barreras',nb,'pilares',np_,'calzadas elevadas',sum(c['el'] is not None for c in V.C),'puentes',sum(c['pte'] for c in V.C))
def marcas(V,c,raya):
    """líneas de autovía: borde continuo, carriles 5-12 y trazos cortos y anchos en incorporaciones y salidas"""
    L=c['L'];u=c['lan']*3.5;c['cen']=0.;c['util']=u;c['nl']=c['lan'];i=c['i'];pr=c['c']=='motorway'
    def pt(d,o):
        a=L.interpolate(max(0,d-.5));b=L.interpolate(min(L.length,d+.5));l=max(.01,math.dist((a.x,a.y),(b.x,b.y)));p=L.interpolate(d);return p.x+(b.y-a.y)/l*o,p.y-(b.x-a.x)/l*o
    def otra(d,o):
        x,y=pt(d,o);return V.fusion(x,y,V.alt(c,d)[1],i,lambda q:es_auto(q) and (q['c']=='motorway')>=pr or not es_auto(q)) if not pr else V.fusion(x,y,V.alt(c,d)[1],i)
    for o in(-u/2-.12,u/2+.12):
        d=0.
        while d<L.length-.2:
            e=min(L.length,d+6);f=otra((d+e)/2,o)
            if f is None: raya(L,o,.18,6,0,d,e)
            elif pr and not (f['c']=='motorway' and f['i']<i): raya(L,o,.3,1,1,d,e)
            d=e
    for k in range(1,c['lan']):
        o=-u/2+u*k/c['lan'];d=2.
        while d<L.length-1:
            if pr or otra(min(L.length,d+2),o) is None: raya(L,o,.13,5,12,d,min(L.length,d+5))
            d+=17
def carteles(V,Z,zk,ways,tn):
    """pórticos con destino y salida reales, y señales de velocidad"""
    fin=collections.defaultdict(list);n=0
    for c in V.C:
        if es_auto(c):
            for k in c['ns'][1:]: fin[k].append(c)
    def poste(c,d,tipo,txt):
        L=c['L'];d=min(max(d,1.),L.length-1.) if L.length>2 else L.length/2;p=L.interpolate(d);a=L.interpolate(max(0,d-1));b=L.interpolate(min(L.length,d+1));l=max(.01,math.dist((a.x,a.y),(b.x,b.y)));ux,uy=(b.x-a.x)/l,(b.y-a.y)/l;o=c['hr']+1.1;x,y=p.x+uy*o,p.y-ux*o
        if tipo=='vel' and V.fusion(x,y,V.alt(c,d)[1],c['i']): return 0
        e=V.alt(c,d)[1]-float(V.h([x],[y])[0]);Z[zk(x,y)].rot.append((tipo,txt,x,e,-y,math.atan2(-ux,uy)));return 1
    for c in V.C:
        if not es_auto(c): continue
        t=c['t']
        if t.get('destination') and c['c']=='motorway_link':
            o=[q for q in fin[c['ns'][0]] if q is not c]
            if o:
                m=max(o,key=lambda q:q['W']);k=c['ns'][0];d=m['L'].project(Point(V.P[k]));ref=tn.get(k,{}).get('ref','') if tn.get(k,{}).get('highway')=='motorway_junction' else ''
                ds=[q.strip() for q in t['destination'].split(';') if q.strip()][:3];rf=' '.join(q.strip() for q in t.get('destination:ref','').split(';')[:3]);n+=poste(m,d-35,'portico',f'{ref}|{rf}|'+'\n'.join(ds))
        v=t.get('maxspeed','')
        if v.isdigit() and c['L'].length>90: poste(c,min(70,c['L'].length*.4),'vel',v)
    print('  pórticos',n)
