class_name Humano extends Node3D
## Cuerpo con esqueleto. Animaciones: Universal Animation Library 1 y 2 (Quaternius, CC0), pasadas a nuestros huesos.
var sk: Skeleton3D; var h:={}; var baja:={}; var fase:=0.0; var malla: MeshInstance3D; var arma: MeshInstance3D
const HU:=["root","spine04","spine02","neck01","head","clavicle_L","upperarm01_L","lowerarm01_L","wrist_L","clavicle_R","upperarm01_R","lowerarm01_R","wrist_R","upperleg01_L","lowerleg01_L","foot_L","upperleg01_R","lowerleg01_R","foot_R"]
const PA:=[-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,0,16,17]
const QUIETOS:=["quieto","habla","cruzado","telefono","niega","come","apunta","dispara","recarga"]
const NB:=19; const ARR:=[2,3,4,5,6,7,8,9,10,11,12]     # huesos de cintura para arriba
const VEL:={anda=1.15,pasea=1.2,trota=2.8,corre=5.7,carga=.75}
static var clips:={}; static var datos: PackedByteArray; static var ini:=0; static var dirs:={}; static var hechos:={}; static var ejes:={}
var nom_m:=""; var reposo: Vector3; var ib: PackedInt32Array=[]; var pose: Array[Quaternion]=[]; var foto: Array[Quaternion]=[]; var cad:=Vector3.ZERO; var cad_f:=Vector3.ZERO
var base:="quieto"; var t:=0.0; var fun:=1.0; var alto:=""; var alto_t:=0.0; var alto_v:=1.0; var alto_k:=0.0; var todo:=""; var todo_t:=0.0; var postura:="quieto"; var puno:=0
var golpe:=0.0; var apunta:=0.0; var caido:=0.0; var aire:=0.0; var cab:=0.0; var mezcla:=0.0
static var mat: ShaderMaterial
const NOM:=["root","spine04","spine02","neck01","head","upperarm01_L","upperarm01_R","lowerarm01_L","lowerarm01_R","wrist_L","wrist_R","upperleg01_L","upperleg01_R","lowerleg01_L","lowerleg01_R","foot_L","foot_R","clavicle_L","clavicle_R"]
func crear(modelo: String) -> Humano:
	if mat==null: mat=ShaderMaterial.new(); mat.shader=load("res://shaders/humano.gdshader"); mat.set_shader_parameter("ruido",load("res://texturas/ruido.png"))
	var e: Node3D=(load("res://modelos/%s.glb"%modelo) as PackedScene).instantiate(); add_child(e)
	sk=e.find_children("*","Skeleton3D",true,false)[0]; malla=e.find_children("*","MeshInstance3D",true,false)[0]; malla.material_override=mat; malla.layers=3
	for n in NOM: h[n]=sk.find_bone(n)
	nom_m=modelo; reposo=sk.get_bone_rest(h.root).origin; pose.resize(NB); foto.resize(NB)
	for i in NB: pose[i]=Quaternion.IDENTITY; ib.append(h[HU[i]])
	leer(); base="quieto"; t=randf()*2.0; return self
func armar() -> void:
	arma=MeshInstance3D.new(); arma.mesh=Ciudad.malla("pistola"); var m:=ShaderMaterial.new(); m.shader=load("res://shaders/objeto.gdshader"); arma.material_override=m
	var b:=BoneAttachment3D.new(); b.bone_name="wrist_R"; sk.add_child(b); b.add_child(arma)
	var d:=(sk.get_bone_global_rest(h.wrist_R).origin-sk.get_bone_global_rest(h.lowerarm01_R).origin).normalized()
	arma.transform=Transform3D(Basis.looking_at(d,Vector3(0,0,-1)).rotated(Vector3(0,0,1),0),d*.085); arma.visible=false
## Cambia lo que lleva en la mano
var lleva:="pistola"; var tr0: Transform3D
func empuna(a: String) -> void:
	if arma==null: armar()
	if lleva==a: return
	if lleva=="pistola": tr0=arma.transform
	lleva=a; arma.mesh=Ciudad.malla(a); arma.transform=tr0
	if a=="bate": var d:=-tr0.basis.z; arma.transform=Transform3D(Basis.looking_at((Vector3(0,0,-1)*.92+d*.25).normalized(),d),tr0.origin)
func color(ar: Color, ab: Color, pi_: Color, pe: Color, poli:=0.0) -> void:
	malla.set_instance_shader_parameter("arriba",ar);malla.set_instance_shader_parameter("abajo",ab);malla.set_instance_shader_parameter("piel",pi_);malla.set_instance_shader_parameter("pelo",pe);malla.set_instance_shader_parameter("poli",poli)
func azar() -> void:
	var R:=[Color(.55,.55,.55),Color(.06,.06,.07),Color(.35,.05,.05),Color(.06,.13,.3),Color(.7,.68,.6),Color(.12,.22,.13),Color(.45,.33,.2),Color(.6,.35,.1),Color(.25,.12,.28)]
	var P:=[Color(.07,.10,.2),Color(.03,.03,.035),Color(.25,.22,.17),Color(.14,.18,.27),Color(.2,.2,.21)]
	var S:=[Color(.80,.58,.46),Color(.74,.50,.37),Color(.62,.40,.28),Color(.36,.21,.14),Color(.85,.64,.53),Color(.2,.115,.075)]
	var H:=[Color(.03,.02,.015),Color(.10,.055,.03),Color(.22,.13,.06),Color(.4,.38,.36),Color(.35,.22,.09)]
	color(R.pick_random(),P.pick_random(),S.pick_random(),H.pick_random())
## Lee el archivo de animaciones una sola vez
static func leer() -> void:
	if clips.size(): return
	datos=FileAccess.get_file_as_bytes("res://mapa/anim.bin"); var n:=datos.decode_u32(0); var j: Dictionary=JSON.parse_string(datos.slice(4,4+n).get_string_from_utf8()); clips=j.clips; dirs=j.dirs; ini=4+n
## Giros locales de un clip para este cuerpo (se calculan la primera vez que hace falta)
func clip(n: String) -> Dictionary:
	var c: String=nom_m+n
	if hechos.has(c): return hechos[c]
	if not ejes.has(nom_m):
		var e:=[]
		for b in NB:
			var q:=Quaternion.IDENTITY; var hb: String=HU[b]
			if hb.begins_with("wrist"): q=e[b-1]
			elif dirs.has(hb):
				var hi:=-1
				for k in NB: if PA[k]==b: hi=k
				var d: Array=dirs[hb]; q=Quaternion((sk.get_bone_global_rest(h[HU[hi]]).origin-sk.get_bone_global_rest(h[hb]).origin).normalized(),Vector3(d[0],d[1],d[2]).normalized())
				if hb.begins_with("clavicle"): q=Quaternion.IDENTITY
			e.append(q)
		ejes[nom_m]=e
	var i: Dictionary=clips[n]; var E: Array=ejes[nom_m]; var N:=int(i.n); var qs: Array[Quaternion]=[]; qs.resize(N*NB); var hs: PackedVector3Array=[]; hs.resize(N); var o:=ini+int(i.o)*2; var gl: Array[Quaternion]=[]; gl.resize(NB)
	for f in N:
		for b in NB:
			gl[b]=(Quaternion(datos.decode_s16(o)/32767.0,datos.decode_s16(o+2)/32767.0,datos.decode_s16(o+4)/32767.0,datos.decode_s16(o+6)/32767.0).normalized()*E[b]).normalized(); o+=8
			if b>12 and (b-13)%3<2 and QUIETOS.has(n): gl[b]=Quaternion(Vector3.BACK,.12 if b<16 else -.12)*gl[b]
			qs[f*NB+b]=gl[b] if b==0 else (gl[PA[b]].inverse()*gl[b]).normalized()
		hs[f]=Vector3(datos.decode_s16(o),datos.decode_s16(o+2),datos.decode_s16(o+4))/10000.0; o+=6
	hechos[c]={q=qs,h=hs,n=N,t=float(i.t),b=bool(i.b)}; return hechos[c]
func pon(c: Dictionary, tt: float, hu: Array, k: float) -> void:
	var f: float=(fposmod(tt,c.t) if c.b else clampf(tt,0,c.t))/c.t*(c.n-1); var a:=mini(int(f),c.n-2); var u:=f-a; var Q: Array[Quaternion]=c.q
	for b in hu:
		var q:=Q[a*NB+b].slerp(Q[(a+1)*NB+b],u); pose[b]=q if k>=1 else pose[b].slerp(q,k)
	if hu.size()==NB: cad=cad.lerp((c.h as PackedVector3Array)[a].lerp(c.h[a+1],u),k)
const TODOS:=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18]
func cambia(n: String) -> void:
	if n==base: return
	var fa:=t/float(clips[base].t); var paso: bool=VEL.has(base) and VEL.has(n); base=n; t=fa*float(clips[n].t) if paso else 0.0; corte()
func corte() -> void:
	for i in NB: foto[i]=pose[i]
	cad_f=cad; fun=0.0
## Gesto de brazos encima de lo que hagan las piernas
func gesto(n: String, vel:=1.0) -> void: alto=n; alto_t=0.0; alto_v=vel
## Acción de cuerpo entero: se queda en el último fotograma hasta que se quita con entero("")
func entero(n: String) -> void:
	if n==todo: return
	corte(); todo=n; todo_t=0.0
func animar(dt: float, v: float, sentado:=false) -> void:
	fun=minf(1,fun+dt*6.0)
	if todo!="":
		todo_t+=dt; pon(clip(todo),todo_t,TODOS,1)
	else:
		if sentado: cambia("sentado")
		elif aire>.5: cambia("cae")
		elif v<.25: cambia(postura)
		elif v<2.1: cambia("anda" if puno>=0 else "pasea")
		elif v<4.55: cambia("trota")
		else: cambia("corre")
		t+=dt*(v/VEL[base] if VEL.has(base) else 1.0); pon(clip(base),t,TODOS,1)
		if apunta>.01: pon(clip("apunta"),0,ARR,apunta)
		if golpe>0: golpe=0; gesto(["directo","jab","gancho"][absi(puno)%3] if lleva!="bate" or not arma or not arma.visible else ["batazo","batazo2"][absi(puno)%2],1.7 if lleva!="bate" else 1.15); puno+=1
		if alto!="":
			var c:=clip(alto); alto_t+=dt*alto_v; var k:=clampf(minf(alto_t/.09,(c.t-alto_t)/.16),0,1); pon(c,alto_t,ARR,k)
			if alto_t>=c.t: alto=""
	if fun<1:
		var k:=fun*fun*(3-2*fun)
		for i in NB: sk.set_bone_pose_rotation(ib[i],foto[i].slerp(pose[i],k))
		sk.set_bone_pose_position(ib[0],reposo+cad_f.lerp(cad,k))
	else:
		for i in NB: sk.set_bone_pose_rotation(ib[i],pose[i])
		sk.set_bone_pose_position(ib[0],reposo+cad)
	if absf(cab)>.01: sk.set_bone_pose_rotation(ib[4],Quaternion(Vector3.UP,cab)*pose[4])
