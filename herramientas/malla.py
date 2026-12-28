"""Lee las teselas .b3dm de la malla municipal y las pasa a coordenadas del juego."""
import json,struct,io,numpy as np
from pyproj import Transformer
_t=Transformer.from_crs(4326,25830,always_xy=True);E0,N0=_t.transform(-3.6213251,40.3794304)
_c=Transformer.from_crs(4978,4979,always_xy=True)
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def leer(ruta,M):
    d=open(ruta,'rb').read();h=struct.unpack('<4sIIIIII',d[:28]);o=28+sum(h[3:7]);ft=json.loads(d[28:28+h[3]] or b'{}');rtc=np.array(ft.get('RTC_CENTER',[0,0,0]),float);g=d[o:]
    if g[:4]!=b'glTF': return []
    n=struct.unpack('<I',g[12:16])[0];j=json.loads(g[20:20+n]);b=g[28+n:]
    if 'CESIUM_RTC' in j.get('extensions',{}): rtc=rtc+np.array(j['extensions']['CESIUM_RTC']['center'])
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];s=v.get('byteOffset',0)+a.get('byteOffset',0);t=np.dtype(CT[a['componentType']]);k=NC[a['type']];st=v.get('byteStride',0)
        if st and st!=t.itemsize*k: return np.stack([np.frombuffer(b,t,k,s+q*st) for q in range(a['count'])])
        return np.frombuffer(b,t,a['count']*k,s).reshape(-1,k)
    out=[]
    def nodo(i,W):
        q=j['nodes'][i];L=np.array(q['matrix'],float).reshape(4,4).T if 'matrix' in q else np.eye(4)
        if 'translation' in q: L[:3,3]+=q['translation']
        W=W@L
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']:
                dr=p.get('extensions',{}).get('KHR_draco_mesh_compression')
                if dr:
                    import DracoPy;v=j['bufferViews'][dr['bufferView']];m=DracoPy.decode(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]);V=np.array(m.points,float).reshape(-1,3);U=np.array(m.tex_coord,float).reshape(-1,2);F=np.array(m.faces).reshape(-1,3)
                else: V=acc(p['attributes']['POSITION']).astype(float);U=acc(p['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(V),2));F=acc(p['indices']).reshape(-1,3).astype(int) if 'indices' in p else np.arange(len(V)).reshape(-1,3)
                img=None;ma=j['materials'][p['material']] if 'material' in p else {}
                tx=ma.get('pbrMetallicRoughness',{}).get('baseColorTexture') or ma.get('extensions',{}).get('KHR_techniques_webgl',{}).get('values',{}).get('u_tex')
                if tx is None and j.get('images'): tx={'index':0}
                if tx is not None:
                    t=j['textures'][tx['index']];im=j['images'][t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source',0))];v=j['bufferViews'][im['bufferView']];img=b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
                Y=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])   # glTF es Y arriba
                w=(W@np.c_[V,np.ones(len(V))].T).T;w=(Y@w.T).T[:,:3]+rtc;w=(M@np.c_[w,np.ones(len(w))].T).T[:,:3]
                lo,la,al=_c.transform(w[:,0],w[:,1],w[:,2]);e,nn=_t.transform(lo,la);out.append((np.c_[e-E0,al,N0-nn],U,F,img))
    for i in j['scenes'][j.get('scene',0)]['nodes']: nodo(i,np.eye(4))
    return out
