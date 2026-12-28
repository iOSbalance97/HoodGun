"""Relieve del terreno: cota en cualquier punto y corte de triángulos por la rejilla para que calles, bordillos y marcas se apoyen exactas."""
import numpy as np
class Relieve:
    def __init__(s,f):
        b=open(f,'rb').read();s.x0,s.z0,s.n,s.m,s.p=np.frombuffer(b[:20],'<i4').tolist();s.o=float(np.frombuffer(b[20:24],'<f4')[0]);s.K=np.frombuffer(b[24:],'<i2').reshape(s.m,s.n)/100.
        gz,gx=np.gradient(s.K,s.p);s.gx,s.gz=gx,gz
    def _c(s,x,z):
        u=np.clip((np.asarray(x,float)-s.x0)/s.p,0,s.n-1.001);v=np.clip((np.asarray(z,float)-s.z0)/s.p,0,s.m-1.001);i=u.astype(int);j=v.astype(int);return i,j,u-i,v-j
    def h(s,x,z):
        i,j,a,b=s._c(x,z);K=s.K;q=K[j,i];d=K[j+1,i+1];return np.where(a>=b,q+(K[j,i+1]-q)*a+(d-K[j,i+1])*b,q+(K[j+1,i]-q)*b+(d-K[j+1,i])*a)
    def normal(s,x,z):
        i,j,a,b=s._c(x,z);f=lambda G:G[j,i]*(1-a)*(1-b)+G[j,i+1]*a*(1-b)+G[j+1,i]*(1-a)*b+G[j+1,i+1]*a*b;n=np.stack([-f(s.gx),np.ones(len(a)),-f(s.gz)],1);return n/np.linalg.norm(n,axis=1)[:,None]
    def corta(s,A):
        """A: (triángulos,3,atributos) con x,y,z delante"""
        e=1e-5;A=A.astype(np.float64)
        for f in(lambda P:P[...,0]/s.p,lambda P:P[...,2]/s.p,lambda P:(P[...,0]-s.x0-P[...,2]+s.z0)/s.p):
            hecho=[]
            while len(A):
                v=f(A);lo,hi=v.min(1),v.max(1);k=np.floor((lo+hi)/2);c=k
                for alt in(np.floor(lo+e)+1,np.ceil(hi-e)-1): c=np.where((c>lo+e)&(c<hi-e),c,alt)
                si=(c>lo+e)&(c<hi-e);hecho.append(A[~si])
                if not si.any(): break
                A=A[si];w=v[si]-c[si][:,None];arr=w>0;solo=np.where(arr.sum(1)==1,arr.argmax(1),(~arr).argmax(1));ix=(solo[:,None]+np.arange(3))%3;r=np.arange(len(A))[:,None];A=A[r,ix];w=w[r,ix]
                t1=(w[:,0]/(w[:,0]-w[:,1]))[:,None];t2=(w[:,0]/(w[:,0]-w[:,2]))[:,None];P=A[:,0]+(A[:,1]-A[:,0])*t1;Q=A[:,0]+(A[:,2]-A[:,0])*t2
                N=np.concatenate([np.stack([A[:,0],P,Q],1),np.stack([P,A[:,1],A[:,2]],1),np.stack([P,A[:,2],Q],1)]);cr=np.linalg.norm(np.cross(N[:,1,:3]-N[:,0,:3],N[:,2,:3]-N[:,0,:3]),axis=1);A=N[cr>1e-5]
            A=np.concatenate(hecho) if hecho else A
        return A
