class_name Humano extends Node3D
## Cuerpo con esqueleto animado por código.
var sk: Skeleton3D; var h:={}; var baja:={}; var fase:=0.0; var malla: MeshInstance3D; var arma: MeshInstance3D
var golpe:=0.0; var apunta:=0.0; var caido:=0.0; var aire:=0.0; var cab:=0.0; var mezcla:=0.0
static var mat: ShaderMaterial
const NOM:=["root","spine04","spine02","neck01","head","upperarm01_L","upperarm01_R","lowerarm01_L","lowerarm01_R","wrist_L","wrist_R","upperleg01_L","upperleg01_R","lowerleg01_L","lowerleg01_R","foot_L","foot_R","clavicle_L","clavicle_R"]
func crear(modelo: String) -> Humano:
	if mat==null: mat=ShaderMaterial.new(); mat.shader=load("res://shaders/humano.gdshader"); mat.set_shader_parameter("ruido",load("res://texturas/ruido.png"))
	var e: Node3D=(load("res://modelos/%s.glb"%modelo) as PackedScene).instantiate(); add_child(e)
	sk=e.find_children("*","Skeleton3D",true,false)[0]; malla=e.find_children("*","MeshInstance3D",true,false)[0]; malla.material_override=mat; malla.layers=3
	for n in NOM: h[n]=sk.find_bone(n)
	for s in["L","R"]:
		var a:=sk.get_bone_global_rest(h["upperarm01_"+s]).origin; var b:=sk.get_bone_global_rest(h["wrist_"+s]).origin; var d:=b-a
		baja[s]=(atan2(absf(d.x),-d.y)-.13)*(1.0 if d.x<0 else -1.0)
	fase=randf()*TAU; return self
func armar() -> void:
	arma=MeshInstance3D.new(); arma.mesh=Ciudad.malla("pistola"); var m:=ShaderMaterial.new(); m.shader=load("res://shaders/objeto.gdshader"); arma.material_override=m
	var b:=BoneAttachment3D.new(); b.bone_name="wrist_R"; sk.add_child(b); b.add_child(arma)
	var d:=(sk.get_bone_global_rest(h.wrist_R).origin-sk.get_bone_global_rest(h.lowerarm01_R).origin).normalized()
	arma.transform=Transform3D(Basis.looking_at(d,Vector3(0,0,-1)).rotated(Vector3(0,0,1),0),d*.085); arma.visible=false
func color(ar: Color, ab: Color, pi_: Color, pe: Color, poli:=0.0) -> void:
	malla.set_instance_shader_parameter("arriba",ar);malla.set_instance_shader_parameter("abajo",ab);malla.set_instance_shader_parameter("piel",pi_);malla.set_instance_shader_parameter("pelo",pe);malla.set_instance_shader_parameter("poli",poli)
func azar() -> void:
	var R:=[Color(.55,.55,.55),Color(.06,.06,.07),Color(.35,.05,.05),Color(.06,.13,.3),Color(.7,.68,.6),Color(.12,.22,.13),Color(.45,.33,.2),Color(.6,.35,.1),Color(.25,.12,.28)]
	var P:=[Color(.07,.10,.2),Color(.03,.03,.035),Color(.25,.22,.17),Color(.14,.18,.27),Color(.2,.2,.21)]
	var S:=[Color(.80,.58,.46),Color(.74,.50,.37),Color(.62,.40,.28),Color(.36,.21,.14),Color(.85,.64,.53),Color(.2,.115,.075)]
	var H:=[Color(.03,.02,.015),Color(.10,.055,.03),Color(.22,.13,.06),Color(.4,.38,.36),Color(.35,.22,.09)]
	color(R.pick_random(),P.pick_random(),S.pick_random(),H.pick_random())
func g(n: String, q: Quaternion) -> void: sk.set_bone_pose_rotation(h[n],q)
func rx(a: float) -> Quaternion: return Quaternion(Vector3.RIGHT,a)
func animar(dt: float, v: float, sentado:=false) -> void:
	golpe=maxf(0,golpe-dt*3.2)
	mezcla=lerpf(mezcla,clampf(v/6.5,0,1),minf(1,dt*8)); var c:=mezcla; var an:=clampf(v/1.2,0,1)
	fase=fmod(fase+dt*(2.2+v*1.62)*(1.0 if v>.1 else 0.0)*1.55,TAU); var s:=sin(fase); var k:=cos(fase); var resp:=sin(Time.get_ticks_msec()*.0018+baja.L)*.02
	if sentado:
		for q in["L","R"]: g("upperleg01_"+q,rx(1.45)); g("lowerleg01_"+q,rx(-1.25)); g("upperarm01_"+q,rx(.85)*Quaternion(Vector3.BACK,baja[q])); g("lowerarm01_"+q,cod(q,.45))
		return
	var amp:=lerpf(.42,.92,c)*an
	pierna("L",s,k,amp,c,an); pierna("R",-s,-k,amp,c,an)
	sk.set_bone_pose_position(h.root,sk.get_bone_rest(h.root).origin+Vector3(0,(absf(k)*.045-.03)*an*(1+c)-.03*c-aire*.0,0))
	g("root",Quaternion(Vector3.UP,s*.10*an)*rx(-.05*an-.16*c)); g("spine04",Quaternion(Vector3.UP,-s*.10*an)*rx(resp)); g("spine02",Quaternion(Vector3.UP,-s*.12*an)*rx(-.02+resp)); g("neck01",rx(.03+.08*c)); g("head",Quaternion(Vector3.UP,s*.10*an+cab)*rx(.06*c))
	var br:=lerpf(.38,.85,c)*an; var cd:=lerpf(.18,1.45,c)*maxf(an,.6)
	brazo("L",-s*br,cd,.0); brazo("R",s*br,cd,.0)
	if golpe>0:
		var t:=sin(clampf(1.0-golpe,0,1)*PI); g("upperarm01_R",rx(1.5*t)*Quaternion(Vector3.BACK,baja.R)); g("lowerarm01_R",cod("R",1.6*(1.0-t))); g("spine02",Quaternion(Vector3.UP,.45*t)); g("upperarm01_L",rx(.7)*Quaternion(Vector3.BACK,baja.L)); g("lowerarm01_L",cod("L",1.7))
	if apunta>.01:
		var a:=apunta
		g("upperarm01_R",Quaternion(Vector3.UP,.16*a)*rx(1.42*a)*Quaternion(Vector3.BACK,baja.R)); g("lowerarm01_R",cod("R",-.30*a)); g("upperarm01_L",Quaternion(Vector3.UP,-.52*a)*rx(1.30*a)*Quaternion(Vector3.BACK,baja.L)); g("lowerarm01_L",cod("L",-.05))
	if aire>.5: g("upperleg01_L",rx(.7)); g("lowerleg01_L",rx(-1.0)); g("upperleg01_R",rx(-.1)); g("lowerleg01_R",rx(-.6))
func cod(l: String, a: float) -> Quaternion:
	var z:=Quaternion(Vector3.BACK,baja[l]); return z.inverse()*rx(a)*z
func pierna(l: String, s: float, k: float, amp: float, c: float, an: float) -> void:
	g("upperleg01_"+l,rx(s*amp+.10*c+.03)); g("lowerleg01_"+l,rx(-(maxf(0,k)*lerpf(.85,1.75,c)+.12*c)*an-.05)); g("foot_"+l,rx((-s*.18+maxf(0,-k)*.12)*an))
func brazo(l: String, a: float, b: float, _x: float) -> void:
	g("upperarm01_"+l,rx(a-.03)*Quaternion(Vector3.BACK,baja[l])); g("lowerarm01_"+l,cod(l,b))
