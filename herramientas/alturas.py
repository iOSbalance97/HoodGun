#!/usr/bin/env python3
"""Relieve real del terreno: malla municipal a baja resolución -> cotas del suelo en calles -> rejilla suave.
Uso: alturas.py <malla/alturas> <mapa/red.bin> <salida alto.bin>"""
import sys,json,zlib,os,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from malla import leer
D,RED,OUT=sys.argv[1:4];S=2.;X0,Z0,X1,Z1=-3000,-1900,4000,5100;W=int((X1-X0)/S);H=int((Z1-Z0)/S);PASO=10
J=json.load(open(D+'/indice.json'))
def una(e):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    f,M,_=e
    try:P=np.concatenate([V[F] for V,_,F,_ in leer(f'{D}/{f}',np.array(M))])
    except Exception as x: return None
    a=P.reshape(-1,3).min(0);b=P.reshape(-1,3).max(0);i0,i1=max(0,int((a[0]-X0)/S)),min(W-1,int((b[0]-X0)/S)+1);j0,j1=max(0,int((a[2]-Z0)/S)),min(H-1,int((b[2]-Z0)/S)+1)
    if i1<=i0 or j1<=j0: return None
    o=(a+b)/2;sc=rs.EmbreeScene();me=TriangleMesh(sc,(P-o).astype('f4'));X,Z=np.meshgrid(X0+(np.arange(i0,i1)+.5)*S,Z0+(np.arange(j0,j1)+.5)*S)
    r=sc.run((np.c_[X.ravel(),np.full(X.size,b[1]+5),Z.ravel()]-o).astype('f4'),np.tile(np.array([0,-1,0],'f4'),(X.size,1)),output=1);h=np.where(r['primID']>=0,b[1]+5-r['tfar'],np.nan).astype('f4');return i0,i1,j0,j1,h.reshape(X.shape)
if __name__=='__main__':
    c=D+'/dsm.npy'
    if os.path.exists(c): A=np.load(c)
    else:
        A=np.full((H,W),np.nan,'f4')
        with ProcessPoolExecutor(2) as p:
            for r in p.map(una,J,chunksize=20):
                if r: i0,i1,j0,j1,h=r;A[j0:j1,i0:i1]=np.fmax(A[j0:j1,i0:i1],h)
        np.save(c,A)
    b=open(RED,'rb').read();R=json.loads(zlib.decompress(b[4:]));m=np.zeros((H,W),np.uint8)
    for a in R['aristas']:
        q=np.array(a[2]).reshape(-1,2);cv2.polylines(m,[np.int32((q-[X0,Z0])/S)],False,1,max(1,int(a[5]*.6/S)))
    print('cobertura',np.isfinite(A).mean().round(3),'calle con cota',np.isfinite(A[m>0]).mean().round(3))
    B=5;h,w=H//B,W//B                     # bloques de 10 m
    def bloques(M,pc):
        q=np.where(M,A,np.nan)[:h*B,:w*B].reshape(h,B,w,B).transpose(0,2,1,3).reshape(h,w,-1);import warnings;warnings.simplefilter('ignore');n=np.isfinite(q).sum(2);v=np.nanpercentile(q,pc,axis=2);v[n<3]=np.nan;return v
    G=bloques(m>0,15);lej=cv2.distanceTransform((~np.isfinite(G)).astype(np.uint8),cv2.DIST_L2,5)>4
    L=bloques(np.isfinite(A),8)
    from scipy.ndimage import generic_filter,gaussian_filter,distance_transform_edt
    from scipy.interpolate import griddata
    Lm=cv2.erode(np.nan_to_num(L,nan=9e3).astype('f4'),np.ones((5,5)));G=np.where(lej&(L-Lm<3)&np.isfinite(L),L,G)
    for r_,tol in((9,3.0),(5,1.8),(3,1.2)):           # fuera puentes, copas y camiones
        import warnings;warnings.simplefilter('ignore');med=generic_filter(G,np.nanmedian,size=r_,mode='nearest');G=np.where(abs(G-med)<tol,G,np.nan)
    jj,ii=np.where(np.isfinite(G));print('bloques',len(jj))
    gx=(np.arange(int((X1-X0)/PASO)+1)*PASO);gz=(np.arange(int((Z1-Z0)/PASO)+1)*PASO);GX,GZ=np.meshgrid(gx,gz);pt=np.c_[(ii+.5)*10,(jj+.5)*10];v=G[jj,ii]
    K=griddata(pt,v,(GX,GZ),'linear');N=griddata(pt,v,(GX,GZ),'nearest');dt=distance_transform_edt(~np.isfinite(np.pad(G,((0,1),(0,1)),constant_values=np.nan)[:len(gz),:len(gx)]));K=np.where(np.isnan(K),N,K)
    val=(dt<14).astype('f4');S1,S2=[gaussian_filter(q,30.) for q in(K*val,val)];lj=np.where(S2>1e-4,S1/np.maximum(S2,1e-6),np.median(v));mz=np.clip((dt-6)/40,0,1);K=K*(1-mz)+lj*mz;K=gaussian_filter(K,1.35)
    o=K[int(-Z0/PASO),int(-X0/PASO)];K-=o;print('cota origen',o,'rango',K.min(),K.max())
    for n,x,z in(('metro',0,0),('Sta Eugenia',1040,-480),('Ensanche',1960,1790)): print(n,round(float(K[int((z-Z0)/PASO),int((x-X0)/PASO)]),1))
    gy,gx_=np.gradient(K,PASO);print('pendiente en calles p50/p95/p99',np.percentile(np.hypot(gx_,gy)[np.isfinite(bloques(m>0,15))[:K.shape[0],:K.shape[1]].nonzero()],[50,95,99]).round(3))
    K=K[::2,::2];PASO=20
    open(OUT,'wb').write(np.array([X0,Z0,K.shape[1],K.shape[0],PASO],'<i4').tobytes()+np.float32(o).tobytes()+(np.round(K*100)).astype('<i2').tobytes())
    im=np.clip((K-K.min())/(np.ptp(K))*255,0,255).astype(np.uint8);cv2.imwrite('/tmp/alto.png',cv2.applyColorMap(im,cv2.COLORMAP_TURBO))
