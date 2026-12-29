"""Pasa a nuestros cuerpos las animaciones de Universal Animation Library 1 y 2 (Quaternius, CC0).
Uso: generar_animaciones.py <UAL1.glb> <UAL2.glb> <jugador.glb> <salida.bin>"""
import sys,json,struct,math,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def qm(a,b):
    ax,ay,az,aw=np.moveaxis(np.asarray(a),-1,0);bx,by,bz,bw=np.moveaxis(np.asarray(b),-1,0);return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def qi(a): return np.asarray(a)*np.array([-1,-1,-1,1])
def qr(q,v): v=np.asarray(v,float);return qm(qm(q,np.concatenate([np.broadcast_to(v,np.shape(q)[:-1]+(3,)),np.zeros(np.shape(q)[:-1]+(1,))],-1)),qi(q))[...,:3]
class G:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:];s.N=s.j['nodes'];s.pa={c:i for i,e in enumerate(s.N) for c in e.get('children',[])};s.id={e.get('name'):i for i,e in enumerate(s.N)}
    def ac(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);k=NC[a['type']];return np.frombuffer(s.b,CT[a['componentType']],a['count']*k,o).reshape(-1,k).astype(float)
    def pose(s,an,ts):
        n=len(ts);R={i:np.tile(e.get('rotation',[0,0,0,1]),(n,1)).astype(float) for i,e in enumerate(s.N)};T={i:np.tile(e.get('translation',[0,0,0]),(n,1)).astype(float) for i,e in enumerate(s.N)}
        if an is not None:
            for c in an['channels']:
                sa=an['samplers'][c['sampler']];t=s.ac(sa['input'])[:,0];v=s.ac(sa['output']);p=c['target']['path'];i=c['target']['node']
                if p=='scale' : continue
                k=np.clip(np.searchsorted(t,ts,side='right')-1,0,max(0,len(t)-2));u=np.clip((ts-t[k])/np.maximum(t[np.minimum(k+1,len(t)-1)]-t[k],1e-6),0,1)[:,None];a,b=v[k],v[np.minimum(k+1,len(t)-1)]
                if p=='rotation': b=np.where((a*b).sum(1,keepdims=True)<0,-b,b);w=a+(b-a)*u;R[i]=w/np.linalg.norm(w,axis=1,keepdims=True)
                else: T[i]=a+(b-a)*u
        GR,GT={},{}
        def g(i):
            if i in GR: return
            if i in s.pa: q=s.pa[i];g(q);GR[i]=qm(GR[q],R[i]);GT[i]=GT[q]+qr(GR[q],T[i])
            else: GR[i],GT[i]=R[i],T[i]
        for i in range(len(s.N)): g(i)
        return GR,GT
MAPA=dict(root='pelvis',spine04='spine_02',spine02='spine_03',neck01='neck_01',head='Head',clavicle_L='clavicle_l',upperarm01_L='upperarm_l',lowerarm01_L='lowerarm_l',wrist_L='hand_l',clavicle_R='clavicle_r',upperarm01_R='upperarm_r',lowerarm01_R='lowerarm_r',wrist_R='hand_r',upperleg01_L='thigh_l',lowerleg01_L='calf_l',foot_L='foot_l',upperleg01_R='thigh_r',lowerleg01_R='calf_r',foot_R='foot_r')
CLIPS=[{'Idle_Loop':'quieto','Idle_Talking_Loop':'habla','Walk_Loop':'anda','Walk_Formal_Loop':'pasea','Jog_Fwd_Loop':'trota','Sprint_Loop':'corre','Crouch_Fwd_Loop':'agachado','Crouch_Idle_Loop':'agacha','Jump_Start':'salta','Jump_Loop':'cae','Jump_Land':'aterriza','Punch_Cross':'directo','Punch_Jab':'jab','Pistol_Aim_Neutral':'apunta','Pistol_Shoot':'dispara','Pistol_Reload':'recarga','Hit_Chest':'impacto','Hit_Head':'impacto2','Death01':'muere','Sitting_Idle_Loop':'sentado','Sitting_Talking_Loop':'sentado2','Driving_Loop':'conduce','Dance_Loop':'baila','Interact':'usa','Roll':'rueda','Pistol_Idle_Loop':'pistola','Sitting_Enter':'siente','Sitting_Exit':'sale'},
 {'Idle_FoldArms_Loop':'cruzado','Idle_TalkingPhone_Loop':'telefono','Hit_Knockback':'tumba','LayToIdle':'levanta','Melee_Hook':'gancho','Idle_No_Loop':'niega','Idle_Rail_Loop':'apoyado','Walk_Carry_Loop':'carga','Yes':'afirma','Consume':'come','ClimbUp_1m':'trepa','Sword_Regular_A':'batazo','Sword_Regular_B':'batazo2'}]
ERGUIDO=dict(trota=(16,27,12),corre=(24,34,12),quieto=(3,7,6),habla=(3,7,6),cruzado=(3,7,6),telefono=(3,7,4),anda=(4,8,7),pasea=(3,6,6),carga=(-6,-8,-20))
Y180=np.array([0,1,0,0.])
def entre(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);q=np.array([*np.cross(a,b),1+a@b]);return q/np.linalg.norm(q)
if __name__=='__main__':
    A=[G(sys.argv[1]),G(sys.argv[2])];J=G(sys.argv[3]);B=list(MAPA);hueso=np.zeros((0,),np.int16);D=[];C={};off=0;jr,jt=J.pose(None,np.zeros(1));dirs={};GUARDA={}
    esc=None
    for g,L in zip(A,CLIPS):
        r0,t0=g.pose(None,np.zeros(1));P=lambda n:qr(Y180[None],t0[g.id[n]])[0]
        if not dirs:
            for l in 'lr':
                for a,b in(('clavicle','upperarm'),('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot')): dirs[f'{a}_{l}']=(P(f'{b}_{l}')-P(f'{a}_{l}')).tolist()
            print({k:np.round(v,2).tolist() for k,v in dirs.items()});lg=lambda T,a,b:np.linalg.norm(T[a][0]-T[b][0]);esc=(lg(jt,J.id['upperleg01_L'],J.id['lowerleg01_L'])+lg(jt,J.id['lowerleg01_L'],J.id['foot_L']))/(lg(t0,g.id['thigh_l'],g.id['calf_l'])+lg(t0,g.id['calf_l'],g.id['foot_l']));print('escala',esc)
        for an in g.j['animations']:
            if an['name'] not in L: continue
            nom=L[an['name']];fin=max(g.ac(s['input'])[-1,0] for s in an['samplers']);n=max(2,round(fin*30)+1);GR,GT=g.pose(an,np.linspace(0,fin,n))
            Q=np.stack([qm(qm(Y180,qm(GR[g.id[MAPA[b]]],qi(r0[g.id[MAPA[b]]]))),qi(Y180)) for b in B],1);Q*=np.where(Q[...,3:]<0,-1,1)
            if nom in ERGUIDO:        # tronco menos volcado: gira hacia atrás espalda, brazos y cabeza por separado
                es,pe,ca=ERGUIDO[nom]
                for i,h_ in enumerate(B):
                    g_=es if h_=='spine04' else ((es+pe)/2 if h_=='neck01' else (ca if h_=='head' else (pe if h_=='spine02' or h_[:4] in('clav','uppe','lowe','wris') and 'leg' not in h_ else 0)))
                    if g_: r_=math.radians(g_)/2;Q[:,i]=qm(np.array([[math.sin(r_),0,0,math.cos(r_)]]),Q[:,i])
            h=qr(np.tile(Y180,(n,1)),GT[g.id['pelvis']]-t0[g.id['pelvis']])*esc
            # velocidad natural: lo que retrocede el pie apoyado
            v=[];f1=[qr(np.tile(Y180,(n,1)),GT[g.id[f'foot_{l}']])*esc for l in 'lr']
            for i in range(n-1): w=min(f1,key=lambda F:F[i,1]);v.append((w[i+1,2]-w[i,2])*(n-1)/fin)
            if nom in('anda','trota'): GUARDA[nom]=(Q,h)
            C[nom]=dict(n=n,o=off,t=round(float(fin),3),v=round(float(np.median(v)),2),b=an['name'].endswith('_Loop'));print(nom,C[nom],'cadera',h.min(0).round(2),h.max(0).round(2))
            d=np.concatenate([Q.reshape(n,-1)*32767,h*10000],1).round().astype(np.int16);D.append(d.reshape(-1));off+=d.size
    # trote suave: el de la biblioteca da saltos muy largos; se templa con el paso normal y se recalcula la cadera
    Q,h=GUARDA['trota'];Q2,h2=GUARDA['anda'];n=len(Q);k=np.linspace(0,1,n);re=lambda M:np.stack([np.interp(k,np.linspace(0,1,len(M)),M[:,c]) for c in range(M.shape[1])],1)
    W=re(Q2.reshape(len(Q2),-1)).reshape(n,19,4);h2=re(h2);W*=np.where((W*Q).sum(-1,keepdims=True)<0,-1,1);w=np.array([.35]+[.25]*12+[.46]*6)[None,:,None];N_=Q*(1-w)+W*w;N_/=np.linalg.norm(N_,axis=-1,keepdims=True)
    dv=lambda s:np.array(dirs[s]);bajo=lambda M:np.minimum(*[qr(M[:,a],dv(f'thigh_{l}'))[:,1]+qr(M[:,a+1],dv(f'calf_{l}'))[:,1] for a,l in((13,'l'),(16,'r'))])*esc
    nh=h*.55+h2*.45;nh[:,1]=(bajo(Q)+h[:,1])*.5+(bajo(W)+h2[:,1])*.5-bajo(N_);c=C['trota'];d=np.concatenate([N_.reshape(n,-1)*32767,nh*10000],1).round().astype(np.int16).reshape(-1);todo=np.concatenate(D);todo[c['o']:c['o']+d.size]=d;D=[todo];print('trote: cadera',nh[:,1].min().round(3),nh[:,1].max().round(3))
    cab=json.dumps(dict(huesos=B,dirs={{v:k for k,v in MAPA.items()}[k]:v for k,v in dirs.items()},clips=C)).encode();cab+=b' '*(-len(cab)%4);open(sys.argv[4],'wb').write(struct.pack('<I',len(cab))+cab+np.concatenate(D).tobytes());print(off*2/1e6,'MB')
