import json,struct,numpy as np
def escribir(ruta,mallas,huesos=None):
    """mallas: [(nombre,{pos,nor,uv,col,j,w,idx})]; huesos: [(nombre,padre,posicion_global)]"""
    b=bytearray();vs=[];ac=[]
    def acc(a,t,tgt=None,mm=False):
        a=np.ascontiguousarray(a)
        while len(b)%4: b.append(0)
        v=dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes)
        if tgt: v['target']=tgt
        b.extend(a.tobytes());vs.append(v)
        d=dict(bufferView=len(vs)-1,componentType={'f':5126,'I':5125,'H':5123,'B':5121}[a.dtype.char if a.dtype.char!='L' else 'I'],count=len(a),type=t)
        if mm: d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        ac.append(d);return len(ac)-1
    ms=[];nd=[]
    for n,m in mallas:
        at=dict(POSITION=acc(m['pos'].astype('f'),'VEC3',34962,True),NORMAL=acc(m['nor'].astype('f'),'VEC3',34962))
        if 'uv' in m: at['TEXCOORD_0']=acc(m['uv'].astype('f'),'VEC2',34962)
        if 'col' in m: at['COLOR_0']=acc(m['col'].astype('f'),'VEC4',34962)
        if 'j' in m: at['JOINTS_0']=acc(m['j'].astype('H'),'VEC4',34962);at['WEIGHTS_0']=acc(m['w'].astype('f'),'VEC4',34962)
        ms.append(dict(name=n,primitives=[dict(attributes=at,indices=acc(m['idx'].astype('I').reshape(-1),'SCALAR',34963),material=0)]))
        nd.append(dict(name=n,mesh=len(ms)-1))
    g=dict(asset=dict(version='2.0',generator='HoodGun'),scene=0,materials=[dict(name='base')],meshes=ms,nodes=nd,accessors=ac,bufferViews=vs)
    raiz=list(range(len(nd)))
    if huesos:
        o=len(nd);ix={h[0]:i for i,h in enumerate(huesos)}
        for n,p,q in huesos:
            r=np.array(q)-(np.array(huesos[ix[p]][2]) if p else 0);nd.append(dict(name=n,translation=[float(x) for x in r]))
        for i,(n,p,q) in enumerate(huesos):
            if p: nd[o+ix[p]].setdefault('children',[]).append(o+i)
            else: raiz.append(o+i)
        M=np.tile(np.eye(4,dtype='f'),(len(huesos),1,1))
        for i,h in enumerate(huesos): M[i,3,:3]=-np.array(h[2])
        g['skins']=[dict(joints=list(range(o,o+len(huesos))),inverseBindMatrices=acc(M.reshape(-1,16),'MAT4'),skeleton=o)]
        for i in range(len(ms)): nd[i]['skin']=0
    g['scenes']=[dict(nodes=raiz)]
    while len(b)%4: b.append(0)
    g['buffers']=[dict(byteLength=len(b))]
    j=json.dumps(g).encode();j+=b' '*(-len(j)%4)
    open(ruta,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x004E4942)+bytes(b))
def normales(p,f):
    n=np.zeros_like(p);c=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
