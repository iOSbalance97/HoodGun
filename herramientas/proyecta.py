"""Proyecta la malla fotorrealista municipal sobre los edificios limpios: alturas, tejados, fachadas y suelo reales."""
import json,io,os,math,warnings,numpy as np,cv2
from malla import leer
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter,map_coordinates
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
warnings.filterwarnings('ignore')
class Malla:
    def __init__(s,d):
        s.d=d;s.t=[];c=f'{d}/cajas.npy';J=json.load(open(f'{d}/indice.json'));s.J=J
        s.alt=os.path.dirname(d.rstrip('/'))+'/casco'
        if J and len(J[0])>3: s.b=np.array([q[3] for q in J])
        elif os.path.exists(c): s.b=np.load(c)
        else:
            s.b=np.full((len(J),4),9e9)
            for i,(n,M,_) in enumerate(J):
                V=[q[0] for q in leer(f'{d}/{n}',np.array(M))]
                if V: V=np.concatenate(V);s.b[i]=[V[:,0].min(),V[:,2].min(),V[:,0].max(),V[:,2].max()]
            np.save(c,s.b)
        s.ref=None
    def zona(s,x0,z0,x1,z1,m=14):
        s.sc=s.me=s.P=s.U=s.K=None;P=[];U=[];K=[];s.img=[];b=s.b
        for i in np.where((b[:,0]<x1+m)&(b[:,2]>x0-m)&(b[:,1]<z1+m)&(b[:,3]>z0-m))[0]:
            n,M=s.J[i][:2];f_=f'{s.d}/{n}';f_=f_ if os.path.exists(f_) else f'{s.alt}/{n}'
            if not os.path.exists(f_): continue
            for V,T,F,im in leer(f_,np.array(M)):
                if not im: continue
                g=cv2.imdecode(np.frombuffer(im,np.uint8),cv2.IMREAD_REDUCED_COLOR_2)
                if g is None: continue
                ce=V[F].mean(1);F=F[(ce[:,0]>x0-m)&(ce[:,0]<x1+m)&(ce[:,2]>z0-m)&(ce[:,2]<z1+m)]
                if not len(F): continue
                P.append((V[F]-[(x0+x1)/2,680.,(z0+z1)/2]).astype('f4'));U.append(T[F].astype('f4'));K.append(np.full(len(F),len(s.img),np.int32));s.img.append(g)
        P=np.concatenate(P);s.U=np.concatenate(U).astype('f4');s.K=np.concatenate(K);s.o=np.array([(x0+x1)/2,680.,(z0+z1)/2])
        s.P=P;s.sc=rs.EmbreeScene();s.me=TriangleMesh(s.sc,s.P);print('  triángulos',len(P))
    def rayos(s,o,d):
        r=s.sc.run((o-s.o).astype('f4'),d.astype('f4'),output=1);p=r['primID'];ok=p>=0;t=np.where(ok,r['tfar'],np.inf);return p,t,r['u'],r['v'],ok
    def color(s,p,u,v,ok):
        c=np.zeros((len(p),3),np.uint8);i=np.where(ok)[0];q=s.U[p[i]];uv=q[:,0]*(1-u[i]-v[i])[:,None]+q[:,1]*u[i][:,None]+q[:,2]*v[i][:,None];k=s.K[p[i]];o=np.argsort(k,kind='stable');i,uv,k=i[o],uv[o],k[o]
        cor=np.flatnonzero(np.diff(k))+1
        for a in np.split(np.arange(len(k)),cor):
            if not len(a): continue
            g=s.img[k[a[0]]];h,w=g.shape[:2];x=(uv[a,0]%1.0001*w-.5).astype('f4');y=(uv[a,1]%1.0001*h-.5).astype('f4')
            for z in range(0,len(a),30000): c[i[a[z:z+30000]]]=cv2.remap(g,x[z:z+30000,None],y[z:z+30000,None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0]
        return c
    def alto(s,x,z):
        x=np.asarray(x,float);z=np.asarray(z,float);n=len(x);p,t,*_,ok=s.rayos(np.c_[x,np.full(n,900.),z],np.tile([0.,-1,0],(n,1)));return np.where(ok,900-t,np.nan)
def terreno(m,cal,x0,z0,x1,z1):
    """cota del suelo a partir de puntos en calzada; devuelve función g(x,z)"""
    h=m.alto(cal[:,0],cal[:,1]);ok=~np.isnan(h);c=np.floor(cal[ok]/8).astype(int);d={}
    for q,v in zip(map(tuple,c),h[ok]): d.setdefault(q,[]).append(v)
    K=np.array(list(d));V=np.array([np.percentile(v,12) for v in d.values()]);n=8
    gx=np.arange(x0-24,x1+25,4.);gz=np.arange(z0-24,z1+25,4.);X,Z=np.meshgrid(gx,gz)
    med=np.array([np.median(V[((K-k)**2).sum(1)<=16]) for k in K]);b=abs(V-med)<1.6;pt=(K[b]+.5)*8
    G=griddata(pt,V[b],(X,Z),'linear');N=griddata(pt,V[b],(X,Z),'nearest');G=np.where(np.isnan(G),N,G);G=gaussian_filter(G,1.6)
    def g(x,z):
        return map_coordinates(G,[(np.atleast_1d(z)-gz[0])/4,(np.atleast_1d(x)-gx[0])/4],order=1,mode='nearest')
    return g
def cenital(m,g,x0,z0,T,n=2048):
    r=(np.arange(n)+.5)*T/n;c=np.zeros((n,n,3),np.uint8);h=np.zeros((n,n),'f4')
    for a in range(0,n,512):
        X,Z=np.meshgrid(x0+r,z0+r[a:a+512]);X=X.ravel();Z=Z.ravel();p,t,u,v,ok=m.rayos(np.c_[X,np.full(len(X),900.),Z],np.tile([0.,-1,0],(len(X),1)));c[a:a+512]=m.color(p,u,v,ok).reshape(-1,n,3);h[a:a+512]=(np.where(ok,900-t,999)-g(X,Z)).reshape(-1,n)
    a=(abs(h)<.42).astype(np.uint8);a=cv2.erode(a,np.ones((5,5)));a=cv2.GaussianBlur(a*255,(0,0),2.5);return np.dstack([c,np.maximum(a,8)]),h   # alfa 0 borraría el color al guardar
def fachadas(m,g,muros,ppm=9.,W=2048):
    """muros: [a,q,(nx,ny),H0,H1] en coordenadas (E,N); H sobre el suelo. Devuelve atlas y rectángulos."""
    R=[]
    for k,(a,q,n,lo,hi) in enumerate(muros): R.append((max(3,int((hi-lo)*ppm)),max(3,min(W-4,int(math.dist(a,q)*ppm))),k))
    R.sort(reverse=True);x=y=2;fh=0;pos={}
    for h,w,k in R:
        if x+w+2>W: x=2;y+=fh+3;fh=0
        pos[k]=(x,y,w,h);x+=w+3;fh=max(fh,h)
    H=int(math.ceil((y+fh+3)/64)*64);A=np.zeros((H,W,4),np.uint8);O=[];D=[];I=[]
    for k,(a,q,n,lo,hi) in enumerate(muros):
        x,y,w,h=pos[k];s=(np.arange(w)+.5)/w;t=hi-(np.arange(h)+.5)/h*(hi-lo);S,Tt=np.meshgrid(s,t);S=S.ravel();Tt=Tt.ravel()
        b=g(np.array([(a[0]+q[0])/2]),np.array([-(a[1]+q[1])/2]))[0];ex=a[0]+(q[0]-a[0])*S;ny=a[1]+(q[1]-a[1])*S
        O.append(np.c_[ex+n[0]*1.25,b+Tt,-(ny+n[1]*1.25)].astype('f4'));D.append(np.tile(np.array([-n[0],0,n[1]],'f4'),(len(S),1)));I.append((k,len(S)))
    O=np.concatenate(O);D=np.concatenate(D);print('  rayos de fachada',len(O))
    p,t,u,v,ok=m.rayos(O.astype(float),D);ok&=t<2.9;C=m.color(p,u,v,ok);o=0;info={}
    for k,n in I:
        x,y,w,h=pos[k];c=C[o:o+n].reshape(h,w,3);b=ok[o:o+n].reshape(h,w);tt=t[o:o+n].reshape(h,w);o+=n
        hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);verde=(hsv[...,0]>33)&(hsv[...,0]<82)&(hsv[...,1]>70)&(tt<1.0)     # ramas pegadas a la pared
        b=b&~verde;fr=b.mean()
        if fr>.05:
            bad=(~b).astype(np.uint8)
            c=cv2.inpaint(c,bad,3,cv2.INPAINT_TELEA) if 0<bad.mean()<.95 and bad.size<400000 else c
            L=np.percentile(c[b].mean(1),60)/255;gan=np.clip(.46/max(L,.05),.85,2.3);md=np.median(c[b],0).astype(float)+1;br=md[0]/md[2];wb=np.array([1/max(1,min(1.75,br*1.12))**.75,1/max(1,min(1.4,md[1]/md[2]))**.35,1.]) if br>.72 and gan>1.15 else np.ones(3);c=np.clip(c*float(gan)*wb,0,255).astype(np.uint8);blur=cv2.GaussianBlur(c,(0,0),1.6);c=cv2.addWeighted(c,1.7,blur,-.7,0)
        al=cv2.GaussianBlur((cv2.erode(b.astype(np.uint8),np.ones((3,3)))*255),(0,0),2) if min(h,w)>8 else (b*255).astype(np.uint8)
        A[y-2:y+h+2,x-2:x+w+2]=cv2.copyMakeBorder(np.dstack([c,np.maximum(al,8)]),2,2,2,2,cv2.BORDER_REPLICATE);info[k]=(x/W,y/H,(x+w)/W,(y+h)/H,fr,np.median(c[b],0)[::-1]/255 if b.any() else None)
    return A,info

def arboles(c,h,x0,z0,T):
    """copas de la malla -> [(x,z,altura,radio)]"""
    n=h.shape[0];k=8;m=n//k;H=np.where(h>60,0,h).reshape(m,k,m,k).max((1,3));C=cv2.resize(c[...,:3],(m,m),interpolation=cv2.INTER_AREA).astype(float);B_,G_,R_=C[...,0],C[...,1],C[...,2]
    v=((2*G_-R_-B_)>14)&(H>2.3)&(H<26);v=cv2.morphologyEx(v.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));D=cv2.distanceTransform(v,cv2.DIST_L2,3)
    F=gaussian_filter(H*v,1.4)+gaussian_filter(D,1)*.6;mx=cv2.dilate(F.astype('f4'),np.ones((7,7)));y,x=np.where((F>=mx-1e-4)&(v>0)&(D>1.2));e=T/m
    return [((X+.5)*e+x0,(Y+.5)*e+z0,float(H[Y,X]),float(D[Y,X]*e)) for Y,X in zip(y,x)]

def parches(m,g,muros,bases=None,ppm=14.,d0=1.7):
    """color, relieve (+ hacia la calle) y validez de cada muro, sin empaquetar"""
    if not muros: return []
    O=[];D=[];I=[]
    for k,(a,q,n,lo,hi) in enumerate(muros):
        w=max(3,min(3000,int(math.dist(a,q)*ppm)));h=max(3,int((hi-lo)*ppm));S,Tt=np.meshgrid((np.arange(w)+.5)/w,hi-(np.arange(h)+.5)/h*(hi-lo));S=S.ravel();Tt=Tt.ravel()
        b=bases[k] if bases else g(np.array([(a[0]+q[0])/2]),np.array([-(a[1]+q[1])/2]))[0]
        O.append(np.c_[a[0]+(q[0]-a[0])*S+n[0]*d0,b+Tt,-(a[1]+(q[1]-a[1])*S+n[1]*d0)].astype('f4'));D.append(np.tile(np.array([-n[0],0,n[1]],'f4'),(len(S),1)));I.append((w,h))
    O=np.concatenate(O);D=np.concatenate(D);C=[];Tm=[];K=[]
    for z in range(0,len(O),1500000):
        p,t,u,v,ok=m.rayos(O[z:z+1500000].astype(float),D[z:z+1500000]);ok&=t<d0+1.6;C.append(m.color(p,u,v,ok));Tm.append(np.where(ok,d0-t,np.nan));K.append(ok)
    C=np.concatenate(C);Tm=np.concatenate(Tm);K=np.concatenate(K);o=0;R=[]
    for w,h in I: n=w*h;R.append((C[o:o+n].reshape(h,w,3),Tm[o:o+n].reshape(h,w).astype('f4'),K[o:o+n].reshape(h,w)));o+=n
    return R
