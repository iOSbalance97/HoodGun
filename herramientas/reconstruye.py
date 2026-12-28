"""De la foto rectificada y el relieve de una fachada saca sus piezas: ventanas, terrazas, toldos, puertas y material.
Todo en metros: x desde la izquierda, y desde el suelo."""
import numpy as np,cv2,math
P=14.
def limpia(m,k): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))
def material(c,val,mas):
    """color de pared: mediana de lo que no es hueco"""
    b=val&~mas
    if b.sum()<60: return None
    px=c[b].astype(float);L=px.mean(1);px=px[L>=np.percentile(L,45)];return np.median(px,0)
def balance(col):
    return np.asarray(col,float)
def _balance(col):
    b,g,r=col+1e-3;br=b/r
    if (b+g+r)/3<115 and br>.55:           # pared en sombra: el cielo la azulea
        f=min(1.7,1+max(0,br-.5)*.9);b/=f;g/=f**.4
    return np.array([b,g,r])
def analiza(c,t,val,lo,hi,n,calle=True):
    h,w=c.shape[:2];W=w/P;H=hi-lo;R=dict(ventanas=[],terrazas=[],toldos=[],puertas=[],alero=0.,cob=float(val.mean()),color=None,W=W,H=H)
    if w<8 or h<14: return R
    tt=np.where(np.isfinite(t),t,-9);ok=val&(tt>-1.2)&(tt<1.65);R['cob']=float(ok.mean())
    if R['cob']<.3: 
        return R
    lum=c[ok].astype(float).mean(1);so=float(np.clip((128-np.percentile(lum,62))/70,0,1));R['sombra']=so      # luz de sombra -> luz neutra
    c=np.clip(c.astype('f4')*(1+.75*so)*np.array([1-.24*so,1-.03*so,1+.13*so],'f4'),0,255).astype(np.uint8)
    R['img']=c;R['ok']=ok
    base=np.percentile(tt[ok],30);d=np.where(ok,tt-base,0);d=cv2.medianBlur(d.astype('f4'),5)
    cc=c.copy();cc[~ok]=np.median(c[ok],0)
    lab=cv2.cvtColor(cc,cv2.COLOR_BGR2LAB).astype('f4');sm=cv2.resize(cc,(max(4,w//2),max(4,h//2)),interpolation=cv2.INTER_AREA);k=min(35,(min(sm.shape[:2])-1)//2*2+1);k=max(3,k)
    bg=cv2.resize(cv2.medianBlur(sm,k),(w,h));lb=cv2.cvtColor(bg,cv2.COLOR_BGR2LAB).astype('f4');de=np.sqrt(((lab-lb)*np.array([.75,1.25,1.25]))**2).sum(2)
    hsv=cv2.cvtColor(cc,cv2.COLOR_BGR2HSV);hu,sa,va=[hsv[...,i].astype(int) for i in range(3)]
    ter=limpia((d>.38)&ok,9);ter[:int(.0*P)]=0
    # alero: banda superior que sobresale en casi todo el ancho
    fil=((d>.27)&ok).sum(1)/np.maximum(ok.sum(1),1);a=0;top=min(h-1,int(2.6*P));mal=0
    while a<top and (fil[a]>.66 or ok[a].mean()<.35 or a<4): a+=1
    if a<=4: a=0
    if a>=3: R['alero']=float(np.clip(np.median(d[:a][ok[:a]]) if ok[:a].any() else .3,.2,.9));ter[:a+2]=0
    U=24*float(np.clip(np.median(lab[...,0][ok])/118,.42,1.));R['umbral']=U
    hue=((de>U)&ok)|(ter>0);hue[:a+2]=False
    R['color']=material(c,ok,cv2.dilate(hue.astype(np.uint8),np.ones((3,3),np.uint8))>0)
    # plantas
    pl=max(1,int(round(H/3.05))) if abs(H/3.05-n)>1.2 else max(1,n)
    pr=(limpia((de>U)&ok,3)).mean(1);best=(-9,H/pl,0.)
    for fh in np.arange(2.6,3.45,.05):
        for f0 in np.arange(-.4,1.3,.1):       # f0: cota del primer forjado respecto a 1 planta
            s=0;m=0
            for q in range(1,pl+1):
                y0=f0+q*fh
                for yy,sg in((y0-fh*.42,1),(y0-fh*.55,1),(y0-.05,-1),(y0+.12,-1)):
                    j=int((hi-lo-(yy-lo if lo else yy))*P)
                    if 0<=j<h: s+=sg*pr[j];m+=1
            s=s/max(m,1)-.02*abs(fh-3.)-.01*abs(f0-.3)-.05*max(0,(f0+pl*fh)-H-.6)
            if s>best[0]: best=(s,fh,f0)
    _,fh,f0=best;R['fh']=fh;R['f0']=f0;R['pl']=pl
    lin=lambda q: f0+q*fh                      # techo de la planta q (q=1 baja)
    fila=lambda y: int(np.clip((hi-y)*P,0,h-1))
    # toldos: telas de color saturado distinto de la pared
    wc=R['color'] if R['color'] is not None else np.median(c[ok],0);wh=cv2.cvtColor(np.uint8([[np.clip(wc,0,255)]]),cv2.COLOR_BGR2HSV)[0,0].astype(int)
    dh=np.minimum(abs(hu-wh[0]),180-abs(hu-wh[0]));tel=ok&(sa>70)&(va>45)&((dh>16)|((sa>wh[1]+85)&(va>110)))&(d>-.15);tel&=~((hu>34)&(hu<62)&(va<120));tel=limpia(tel,5)
    N,_,st,ce=cv2.connectedComponentsWithStats(tel,8);tol=[]
    for i in range(1,N):
        x,y,bw,bh,ar=st[i]
        if ar>.55*P*P and bw>.9*P and bh>.4*P and ar>.45*bw*bh and bh<3.4*P*1.05:
            col=np.median(c[y:y+bh,x:x+bw][(tel[y:y+bh,x:x+bw]>0)],0);tol.append([x/P,hi-(y+bh)/P,(x+bw)/P,hi-y/P,col])
        elif ar>2*P*P and bh>3.4*P and bw>.9*P:
            for q in range(1,pl+1):
                a0,a1=max(y,fila(lin(q))),min(y+bh,fila(lin(q-1)))
                if a1-a0>.5*P and tel[a0:a1,x:x+bw].mean()>.35:
                    ys,xs=np.where(tel[a0:a1,x:x+bw]>0);tol.append([(x+np.percentile(xs,3))/P,hi-(a0+np.percentile(ys,97))/P,(x+np.percentile(xs,97))/P,hi-(a0+np.percentile(ys,3))/P,np.median(c[a0:a1,x:x+bw][ys,xs],0)])
    tol=[e for e in tol if e[4].max()>62 and not(e[4][0]>e[4][1]*1.25 and e[4].max()<125)];R['toldos']=tol
    # terrazas por planta
    for q in range(2,pl+1):
        a0,a1=fila(min(lin(q),H+lo)),fila(lin(q-1)-.15)
        if a1-a0<10: continue
        z=ter[a0:a1];col=z.mean(0)>.33;col=cv2.morphologyEx(col.astype(np.uint8)[None],cv2.MORPH_CLOSE,np.ones((1,9),np.uint8))[0];i=0
        while i<w:
            if not col[i]: i+=1;continue
            j=i
            while j<w and col[j]: j+=1
            if (j-i)/P>1.25:
                dd=d[a0:a1,i:j];mm=z[:,i:j]>0;dep=float(np.clip(np.percentile(dd[mm],70),.45,1.5));mit=(a1-a0)//2;arr=np.median(dd[2:mit]);aba=np.median(dd[mit:-2]);pa=c[a0:a1,i:j];cer=bool(arr>.62*dep and aba>.62*dep);ant=pa[mit+3:-3];an=ant.reshape(-1,3).astype(float)
                R['terrazas'].append(dict(x0=i/P,x1=j/P,q=q,y0=lin(q-1),y1=min(lin(q),H+lo),dep=dep,cer=cer,col=np.median(an,0) if len(an) else wc,var=float(an.mean(1).std()) if len(an) else 0,vid=np.median(pa[3:mit].reshape(-1,3),0)))
            i=j
    if W>7:      # una franja de lado a lado solo arriba es el alero o el ático, no una terraza
        R['terrazas']=[T for T in R['terrazas'] if T['x1']-T['x0']<.8*W or any(S['q'] in(T['q']-1,T['q']-2) and S['x1']-S['x0']>.55*W for S in R['terrazas'])]
    ter[:]=0
    for T in R['terrazas']: ter[fila(T['y1']):fila(T['y0'])+1,int(T['x0']*P):int(T['x1']*P)+1]=1
    # ventanas
    # umbral múltiple: de cada hueco se queda el recorte más rectangular (sirve igual al sol que en sombra)
    dl=lab[...,0]-lb[...,0];lim=ok&(ter==0)&(tel==0);lim[:a+2]=False
    for q in range(1,pl+1): j=fila(lin(q));lim[max(0,j-1):j+1]=False
    cand=[]
    for sg in(-1,1,0):
        for u in(7,10,14,18,23,29,36,44):
            v=(de>u)&lim
            if sg: v&=(dl*sg>0)
            v=cv2.morphologyEx(v.astype(np.uint8),cv2.MORPH_OPEN,np.ones((4,4),np.uint8));N,la_,st,_=cv2.connectedComponentsWithStats(v,4)
            for z in range(1,N):
                x,y,bw,bh,ar=st[z];A,B_=bw/P,bh/P
                if not(.42<=A<=4.2 and .45<=B_<=2.75) or x<3 or x+bw>w-3: continue
                r_=ar/(bw*bh)
                if r_<.72 or A/B_>4: continue
                m_=la_[y:y+bh,x:x+bw]==z;con=float(de[y:y+bh,x:x+bw][m_].mean())
                if con<15*(1-.45*so): continue
                yb=hi-(y+bh)/P;yt=hi-y/P;q=max(1,min(pl,int(math.ceil((.5*(yb+yt)-f0)/fh))))
                nat=math.exp(-((A-1.25)/1.3)**2)*.25+math.exp(-((B_-1.35)/.8)**2)*.25;cand.append((r_+nat+min(con,40)/60,x/P,yb,(x+bw)/P,yt,q))
    cand.sort(reverse=True);caj=[]
    for e in cand:
        if any(min(e[3],b[2])-max(e[1],b[0])>-.08 and min(e[4],b[3]+(lin(b[4]-1) if b[4]>1 else 0))-max(e[2],b[1]+(lin(b[4]-1) if b[4]>1 else 0))>-.1 for b in caj): continue
        o_=lin(e[5]-1) if e[5]>1 else 0;caj.append([e[1],e[2]-o_,e[3],e[4]-o_,e[5]])
    alt=[b for b in caj if b[4]>1];colm=[]
    for b in sorted(alt,key=lambda b:b[0]+b[2]):
        cx=(b[0]+b[2])/2
        for g in colm:
            m=np.median([(e[0]+e[2])/2 for e in g]);wm=np.median([e[2]-e[0] for e in g])
            if abs(m-cx)<.42 and abs((b[2]-b[0])-wm)<.9: g.append(b);break
        else: colm.append([b])
    tapa=lambda x0,x1,q: any(T['q']==q and min(x1,T['x1'])-max(x0,T['x0'])>.15 for T in R['terrazas'])
    usa=[];fil_=[];anc=[]
    sill=[b[1] for b in alt];top=[b[3] for b in alt]
    for g in sorted(colm,key=lambda g:-len(g)):
        x0,x1=np.median([b[0] for b in g]),np.median([b[2] for b in g]);y0,y1=np.median([b[1] for b in g]),np.median([b[3] for b in g]);pis={b[4] for b in g}
        if len(g)==1 and (x1-x0)*(y1-y0)<.5: continue
        y0=float(np.clip(y0,.05,1.6));y0=.08 if y0<.38 else y0;y1=float(np.clip(y1,max(y0+.6,1.75 if x1-x0>.8 else 1.3),2.65))
        if x1-x0<.4: continue
        if any(min(x1,u[1])-max(x0,u[0])>-.12 and u[2]&pis for u in usa): continue
        falta={q for q in range(2,pl+1) if q not in pis and (ok[fila(min(lin(q),H+lo)):fila(lin(q-1)),int(x0*P):max(int(x1*P),int(x0*P)+1)].mean()<.4 and len(pis)>=2)}
        if len(g)==1 and pl>3 and R['sombra']>.45: continue
        if any(min(x1,u[1])-max(x0,u[0])>-.4 and u[2]&pis and (x1-x0)<.75 for u in usa): continue
        chi=y1-y0<1.0;fil_.sort(key=lambda e:abs(e[0]-y0)+abs(e[1]-y1));m_=[e for e in fil_ if e[2]==chi]
        if m_ and (abs(m_[0][0]-y0)<.33 and abs(m_[0][1]-y1)<.38 or len(m_)>=2): y0,y1=m_[0][:2]
        else: fil_.append((y0,y1,chi))
        an_=[e for e in anc if abs(e-(x1-x0))<.35]
        if an_: xm=(x0+x1)/2;x0,x1=xm-an_[0]/2,xm+an_[0]/2
        else: anc.append(x1-x0)
        usa.append((x0,x1,pis|falta))
        for q in sorted(pis|falta):
            if tapa(x0,x1,q) or lin(q-1)+y1>H+lo-.12: continue
            yb,yt=lin(q-1)+y0,lin(q-1)+y1;pa=c[fila(yt):fila(yb)+1,int(x0*P):max(int(x1*P),int(x0*P)+1)].astype(float);l=pa.mean(2) if pa.size else np.zeros((1,1));fl=l.mean(1)>max(105,wc.mean()*.92) if q in pis else None
            per=float(fl.mean()) if fl is not None else -1.
            cp=np.median(pa.reshape(-1,3)[l.reshape(-1)>=np.percentile(l,60)],0) if pa.size else np.array([200,200,200.]);R['ventanas'].append(dict(x0=float(x0),x1=float(x1),y0=yb,y1=yt,per=per,col=cp,q=q))
    # bajos: puertas y escaparates
    if lo<.1:
        for b in sorted([b for b in caj if b[4]==1],key=lambda b:-(b[2]-b[0])):
            x0,y0,x1,y1,_=b
            if any(min(x1,p['x1'])-max(x0,p['x0'])>-.15 for p in R['puertas']): continue
            pa=c[fila(y1):fila(max(y0,.1))+1,int(x0*P):int(x1*P)+1].reshape(-1,3).astype(float)
            if y1<1.5 or not len(pa): continue
            R['puertas'].append(dict(x0=x0,x1=x1,y0=0. if y0<.55 else y0,y1=float(np.clip(y1,2.0,f0+fh-.2)),col=np.median(pa,0)))
    return R
