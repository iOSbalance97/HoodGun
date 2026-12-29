extends Node3D
var ciudad: Ciudad; var red: Red; var jug: Jugador; var trafico: Trafico; var gente: Gente; var hud: Hud; var coche: Coche=null
var cam: Camera3D; var cam_y:=0.0; var cam_x:=-.16; var cam_d:=4.2; var cam_quieta:=0.0; var tiembla:=0.0
var sol: DirectionalLight3D; var amb: Environment; var cielo: ShaderMaterial; var luces:=[]; var cam_r: Camera3D; var vp: SubViewport
var hora:=14.5; var noche:=0.0; var mojado:=0.0; var moj_q:=0.0; var reloj_s:=0.0; var calidad:=1; var refl_on:=true; var pend_on:=false
var listo:=false; var carga:=0.0; var ent:={mov=Vector2.ZERO,corre=false,salta=false,ataca=false,apunta=false,gas=0.0,freno=0.0,dir=0.0,mano=false}
var tac:={}; var dinero:=120; var balas:=90; var estrellas:=0.0; var poli_on:=true; var calor:=0.0; var sin_ver:=0.0; var pierde:=false; var hay_coche:=false; var meta:=Vector2.INF; var camino:=PackedVector2Array(); var muerto_t:=0.0; var sel:=0; var cnt:=0; var prueba:=""; var billetes:=[]; var escudo:=40.0; var cargador:=12; var meta_n:=""; var recarga:=0.0; var arresto:=0.0; var cielo_t:=0.0
const SITIOS:=[Vector3(8,1,14),Vector3(1020,1,-500),Vector3(1960,1,1790)]
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("prueba="): prueba=a.substr(7)
	hud=Hud.new(); hud.juego=self; var cl:=CanvasLayer.new(); add_child(cl); cl.add_child(hud); hud.process_mode=Node.PROCESS_MODE_ALWAYS; process_mode=Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame; await get_tree().process_frame
	mundo(); red=Red.new(); red.cargar(); hud.red=red; ciudad=Ciudad.new(); add_child(ciudad); ciudad.preparar(); carga=.3
	var cf:=ConfigFile.new(); if cf.load("user://ajustes.cfg")==OK: poli_on=cf.get_value("juego","policia",true)
	jug=Jugador.new().crear(self); add_child(jug); jug.global_position=acera(SITIOS[0]); jug.process_mode=PROCESS_MODE_PAUSABLE
	trafico=Trafico.new(); trafico.red=red; trafico.ciudad=ciudad; trafico.juego=self; gente=Gente.new(); gente.red=red; gente.juego=self; trafico.process_mode=PROCESS_MODE_PAUSABLE; gente.process_mode=PROCESS_MODE_PAUSABLE; add_child(trafico); add_child(gente)
	poner_calidad(1); var am:=AudioStreamPlayer.new(); am.stream=Sonido.de("ambiente",true); am.volume_db=-16; add_child(am); am.play()
	if FileAccess.file_exists("res://pruebas/prueba.gd") and prueba!="": var n: Node=load("res://pruebas/prueba.gd").new(); n.juego=self; n.modo=prueba; add_child(n)
func mundo() -> void:
	var w:=WorldEnvironment.new(); amb=Environment.new(); w.environment=amb; add_child(w); amb.background_mode=Environment.BG_SKY; var s:=Sky.new(); cielo=ShaderMaterial.new(); cielo.shader=load("res://shaders/cielo.gdshader"); cielo.set_shader_parameter("ruido",load("res://texturas/ruido.png")); s.sky_material=cielo; s.radiance_size=Sky.RADIANCE_SIZE_128; s.process_mode=Sky.PROCESS_MODE_INCREMENTAL; amb.sky=s
	amb.ambient_light_source=Environment.AMBIENT_SOURCE_SKY; amb.tonemap_mode=Environment.TONE_MAPPER_ACES; amb.tonemap_white=6; amb.glow_enabled=true; amb.glow_intensity=.85; amb.glow_bloom=.05; amb.glow_hdr_threshold=1.05; amb.glow_blend_mode=Environment.GLOW_BLEND_MODE_SCREEN
	amb.fog_enabled=true; amb.fog_density=.0011; amb.fog_aerial_perspective=.45; amb.fog_sky_affect=0; amb.fog_sun_scatter=.25
	amb.adjustment_enabled=true; amb.adjustment_contrast=1.06; amb.adjustment_saturation=1.05; var g:=Gradient.new(); g.offsets=PackedFloat32Array([0,.25,.5,.75,1]); g.colors=PackedColorArray([Color(.012,.024,.036),Color(.235,.255,.268),Color(.515,.505,.485),Color(.785,.765,.725),Color(1,.985,.94)]); var gt:=GradientTexture1D.new(); gt.gradient=g; gt.width=256; amb.adjustment_color_correction=gt
	sol=DirectionalLight3D.new(); sol.shadow_enabled=true; sol.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sol.directional_shadow_max_distance=130; sol.directional_shadow_split_1=.16; sol.shadow_bias=.05; sol.shadow_normal_bias=1.6; sol.directional_shadow_blend_splits=false; add_child(sol)
	cam=Camera3D.new(); cam.fov=62; cam.far=1100; cam.near=.12; add_child(cam); cam.current=true
	for i in 7: var l:=OmniLight3D.new(); l.omni_range=21; l.light_color=Color(1,.76,.48); l.light_energy=0; l.omni_attenuation=1.1; add_child(l); luces.append(l)
	vp=SubViewport.new(); vp.size=Vector2i(426,196); vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS; vp.positional_shadow_atlas_size=0; vp.use_occlusion_culling=false; add_child(vp); cam_r=Camera3D.new(); cam_r.cull_mask=2; cam_r.far=420; vp.add_child(cam_r); var e2:=Environment.new(); e2.background_mode=Environment.BG_SKY; e2.sky=s; e2.ambient_light_source=Environment.AMBIENT_SOURCE_SKY; e2.tonemap_mode=Environment.TONE_MAPPER_LINEAR; cam_r.environment=e2
func acera(p: Vector3) -> Vector3:
	var m:=1e9; var o:=p; var c:=Vector2i((Vector2(p.x,p.z)/Red.C).floor())
	for x in range(-2,3): for y in range(-2,3): for a in red.prej.get(c+Vector2i(x,y),[]): var d: float=red.pn[a].distance_to(Vector2(p.x,p.z)); if d<m: m=d; o=Vector3(red.pn[a].x,.3,red.pn[a].y)
	o.y+=Red.alt3(o); return o
func en_coche() -> bool: return coche!=null
func foco() -> Vector3: return coche.global_position if coche else jug.global_position
func rumbo() -> float: return coche.rotation.y if coche else jug.cuerpo.rotation.y
func ve(w: Vector3) -> bool: return cam.is_position_in_frustum(w+Vector3(0,1,0)) and despejado(cam.global_position,w+Vector3(0,1.2,0))
func rayo(a: Vector3, b: Vector3, m:=1) -> Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,m))
func despejado(a: Vector3, b: Vector3) -> bool: return rayo(a,b).is_empty()
func pared(a: Vector3, d: Vector3) -> bool: return not rayo(a,a+d).is_empty()
func mira(d: Vector2) -> void: cam_y-=d.x; cam_x=clampf(cam_x-d.y,-1.1,.55); cam_quieta=2.2
func pulsa(b: String, si: bool) -> void:
	tac[b]=si
	if si:
		if b=="coche": subir_bajar()
		elif b=="arma": jug.arma=not jug.arma; tac.apunta=false; tac.apunta_f=false
		elif b=="apunta": tac.apunta_f=not tac.get("apunta_f",false)
		elif b=="corre": tac.corre_f=not tac.get("corre_f",false)
		elif b=="claxon": Sonido.suena(self,"claxon",foco(),0); gente.asustar(foco(),7)
var antes:={}
func leer() -> void:
	var j:=0; var hay:=Input.get_connected_joypads().size()>0; if hay: j=Input.get_connected_joypads()[0]
	var l:=Vector2.ZERO; var r:=Vector2.ZERO; var gt:=0.0; var ft:=0.0; var B:={}
	if hay:
		l=Vector2(Input.get_joy_axis(j,JOY_AXIS_LEFT_X),Input.get_joy_axis(j,JOY_AXIS_LEFT_Y)); r=Vector2(Input.get_joy_axis(j,JOY_AXIS_RIGHT_X),Input.get_joy_axis(j,JOY_AXIS_RIGHT_Y)); if l.length()<.16: l=Vector2.ZERO
		if r.length()<.14: r=Vector2.ZERO
		gt=Input.get_joy_axis(j,JOY_AXIS_TRIGGER_RIGHT); ft=Input.get_joy_axis(j,JOY_AXIS_TRIGGER_LEFT)
		for b in[JOY_BUTTON_A,JOY_BUTTON_B,JOY_BUTTON_X,JOY_BUTTON_Y,JOY_BUTTON_START,JOY_BUTTON_BACK,JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER,JOY_BUTTON_LEFT_STICK]: B[b]=Input.is_joy_button_pressed(j,b)
		if l!=Vector2.ZERO or r!=Vector2.ZERO or gt>.2 or B.values().has(true): hud.mando=true
	var kb:=Vector2(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
	var nu:=func(b): return B.get(b,false) and not antes.get(b,false)
	if hud.menu:
		if nu.call(JOY_BUTTON_DPAD_DOWN): sel=(sel+1)%9
		if nu.call(JOY_BUTTON_DPAD_UP): sel=(sel+8)%9
		if nu.call(JOY_BUTTON_A) and hud.ops.size()>sel: opcion(hud.ops[sel][1])
		elif nu.call(JOY_BUTTON_B) or nu.call(JOY_BUTTON_START): opcion("seguir")
		antes=B; return
	if hud.mapa:
		hud.mc+=l*14.0/hud.mz; hud.mz=clampf(hud.mz*(1.0+(gt-ft)*.03),.06,2.5)
		if nu.call(JOY_BUTTON_A): destino(hud.mc)
		if nu.call(JOY_BUTTON_B) or nu.call(JOY_BUTTON_BACK): hud.mapa=false
		antes=B; ent.mov=Vector2.ZERO; ent.gas=0.0; ent.freno=0.0; return
	if nu.call(JOY_BUTTON_START): hud.menu=true; pausa(true)
	if nu.call(JOY_BUTTON_BACK): hud.mapa=true; hud.mc=Vector2(foco().x,foco().z)
	if nu.call(JOY_BUTTON_Y): subir_bajar()
	if nu.call(JOY_BUTTON_DPAD_UP): pulsa("arma",true)
	if nu.call(JOY_BUTTON_LEFT_STICK) and coche: pulsa("claxon",true)
	if r!=Vector2.ZERO: mira(Vector2(r.x*absf(r.x),r.y*absf(r.y))*.05)
	var m:=(l+kb+hud.palo).limit_length(1); ent.mov=m; ent.corre=B.get(JOY_BUTTON_A,false) or tac.get("corre_f",false) or Input.is_key_pressed(KEY_SHIFT); ent.salta=nu.call(JOY_BUTTON_X) or tac.get("salta",false) or Input.is_key_pressed(KEY_SPACE); ent.apunta=ft>.3 or tac.get("apunta_f",false); ent.ataca=(gt>.4 or tac.get("ataca",false)) if jug.arma else (nu.call(JOY_BUTTON_B) or gt>.4 or tac.get("ataca",false))
	ent.gas=maxf(maxf(gt,float(tac.get("gas",false))),maxf(0,-kb.y)); ent.freno=maxf(maxf(ft,float(tac.get("freno",false))),maxf(0,kb.y)); ent.dir=clampf(l.x+kb.x+hud.palo.x,-1,1); ent.mano=B.get(JOY_BUTTON_RIGHT_SHOULDER,false) or tac.get("mano",false); antes=B
var guion:={}   # lo usa la prueba automática
func _physics_process(dt: float) -> void:
	if not ciudad or not jug: return
	reloj_s+=dt if not get_tree().paused else 0.0
	ciudad.actualizar(foco())
	if not listo:
		var hechas:=0
		for k in ciudad.zonas: hechas+=1
		carga=clampf(.3+hechas/float(20)*.65,0,1)
		if ciudad.lista(foco()) and hechas>16: listo=true; asentar()
		return
	leer(); for k in guion: ent[k]=guion[k]
	if get_tree().paused: return
	if muerto_t>0:
		muerto_t-=dt; Engine.time_scale=.45
		if muerto_t<=0: Engine.time_scale=1; revivir()
		return
	if coche:
		coche.gas=ent.gas; coche.freno=ent.freno; coche.dir=ent.dir; coche.mano=ent.mano; coche.conducir(dt); jug.global_position=coche.global_position+Vector3(0,.2,0)
		if absf(coche.vel)>3: gente.atropello(coche.global_position,-coche.global_basis.z*signf(coche.vel),absf(coche.vel),coche.anc,coche.larg)
	else:
		if acto.size(): paso_acto(dt)
		else: jug.andar(dt)
		for a in trafico.autos:
			if absf(a.v)+absf(a.c.vel)*float(a.pol)>5 and a.c.global_position.distance_to(jug.global_position)<2.4 and (jug.global_position-a.c.global_position).normalized().dot(-a.c.global_basis.z)>.4: hiere(18); jug.velocity=-a.c.global_basis.z*6+Vector3(0,3,0); jug.global_position.y+=.2; a.par=2
	cnt+=1
	if cnt%10==0:
		hay_coche=coche==null and (trafico.cercano(jug.global_position,3.6)!=null or ciudad.aparcado(jug.global_position,3.6).size()>0)
		if meta!=Vector2.INF:
			var p:=Vector2(foco().x,foco().z); if p.distance_to(meta)<18: meta=Vector2.INF; camino.clear(); hud.aviso("Has llegado")
			elif cnt%60==0: camino=red.ruta(p,meta)
	for i in range(billetes.size()-1,-1,-1):
		var b: Node3D=billetes[i]; b.rotation.y+=dt*2
		if b.global_position.distance_to(jug.global_position)<1.4 and not coche: var n:=randi_range(8,60); dinero+=n; hud.aviso("+%d €"%n,1.5); b.queue_free(); billetes.remove_at(i)
	# policía
	if estrellas>0:
		var vist:=false
		for a in trafico.autos: if a.pol and a.c.global_position.distance_to(foco())<75: vist=true
		for p in gente.lista: if p.poli and p.vivo and p.n.global_position.distance_to(foco())<50: vist=true
		sin_ver=0.0 if vist else sin_ver+dt; pierde=sin_ver>4
		if sin_ver>16+estrellas*5: estrellas=0;calor=0;pierde=false;hud.aviso("Has despistado a la policía")
	else: calor=maxf(0,calor-dt*.05)
	arresto=maxf(0,arresto-dt*.5); if jug.vida<100 and estrellas==0: jug.vida=minf(100,jug.vida+dt*1.5)
func asentar() -> void:
	jug.global_position.y=Red.alt3(jug.global_position)+1.0; cam_y=rumbo()
func _process(dt: float) -> void:
	if not listo: return
	if not get_tree().paused: hora=fmod(hora+dt/75.0,24)
	if humo_r: humo_t-=dt; humo_r.emitting=humo_t>0
	mojado=move_toward(mojado,moj_q,dt*.4); cielo_t-=dt
	if cielo_t<=0: cielo_t=.2; luz()
	RenderingServer.global_shader_parameter_set("reloj",reloj_s); camara(dt); nitidez(dt)
	if refl_on and mojado>.05: reflejo()
## Resolución automática: toda la nitidez que aguante el móvil sin bajar de fluidez
var esc_n:=.8; var esc_t:=4.0; var esc_top:=1.0
func nitidez(dt: float) -> void:
	if OS.has_feature("editor") or DisplayServer.get_name()=="headless": return
	esc_t-=dt
	if esc_t>0 or get_tree().paused: return
	esc_t=3.0; var f:=Engine.get_frames_per_second(); var mn: float=[.45,.6,.75][calidad]; var mx: float=minf(esc_top,[.7,.95,1.0][calidad]); var n:=esc_n
	if f<40: n=maxf(mn,esc_n-.08); esc_top=maxf(mn,esc_n-.04)
	elif f>=57: n=minf(mx,esc_n+.05)
	if absf(n-esc_n)>.01: esc_n=n; get_viewport().scaling_3d_scale=n
func luz() -> void:
	var a:=(hora-6.7)/24.0*TAU*1.0; var el:=sin((hora-7.0)/13.6*PI) if hora>7.0 and hora<20.6 else -sin(fposmod(hora-20.6,24)/10.4*PI); var az:=lerpf(PI*.5,-PI*.5,clampf((hora-7.0)/13.6,0,1)); el=el*1.02
	var d:=Vector3(sin(az)*cos(el),sin(el),cos(az)*cos(el)+.12).normalized(); var dia:=smoothstep(-.12,.16,d.y); noche=1.0-smoothstep(-.02,.17,d.y)
	RenderingServer.global_shader_parameter_set("noche",noche); RenderingServer.global_shader_parameter_set("mojado",mojado); RenderingServer.global_shader_parameter_set("pendientes",1.0 if pend_on else 0.0)
	cielo.set_shader_parameter("sol",d); cielo.set_shader_parameter("dia",dia); cielo.set_shader_parameter("nubes",.27+mojado*.65)
	var luna:=d.y<0.02; var ds:=Vector3(-.35,.8,.3).normalized() if luna else Vector3(d.x,maxf(d.y,.07),d.z).normalized(); sol.look_at_from_position(Vector3.ZERO,-ds,Vector3.UP); var cal:=smoothstep(.0,.42,d.y)
	sol.light_color=Color(.55,.66,1) if luna else Color(1,.55,.3).lerp(Color(1,.93,.82),cal); sol.light_energy=(.22 if luna else lerpf(.25,1.62,smoothstep(.02,.35,d.y)))*(1.0-.55*mojado); sol.shadow_enabled=calidad>0 or not luna
	amb.ambient_light_energy=lerpf(6.8,.92,dia); amb.ambient_light_sky_contribution=1; amb.fog_light_color=Color(.07,.055,.06).lerp(Color(.70,.74,.78) if cal>.5 else Color(.72,.50,.40).lerp(Color(.62,.70,.80),cal*2),dia); amb.fog_density=.0013+.0012*mojado+.0007*noche; amb.tonemap_exposure=lerpf(1.25,.88,dia)
	var p:=foco(); var l:=[]; var c:=Vector2i(floori(p.x/20),floori(p.z/20))
	if noche>.05:
		for x in range(-2,3): for y in range(-2,3): for q in ciudad.postes.get(c+Vector2i(x,y),[]): if q[2]=="farola" or q[2]=="fernandina": l.append([q[0].distance_to(Vector2(p.x,p.z)),q[0],q[2]=="fernandina"])
		l.sort_custom(func(u,v): return u[0]<v[0])
	for i in luces.size():
		luces[i].visible=i<l.size() and i<[3,5,7][calidad]
		if luces[i].visible: luces[i].position=Vector3(l[i][1].x,(4.3 if l[i][2] else 6.6)+Red.alt(l[i][1].x,l[i][1].y),l[i][1].y); luces[i].light_energy=(3.2 if l[i][2] else 5.0)*noche*smoothstep(46,30,l[i][0])
func camara(dt: float) -> void:
	cam_quieta-=dt; var ob: Vector3; var dist: float; var ap: bool=jug.arma and ent.apunta and not coche
	if coche:
		ob=coche.global_position+Vector3(0,1.55 if coche.tipo!="furgoneta" else 1.9,0); dist=6.2+absf(coche.vel)*.045
		if cam_quieta<=0 and absf(coche.vel)>2: cam_y=lerp_angle(cam_y,coche.rotation.y+(PI if coche.vel<-3 else 0.0),minf(1,dt*3.2)); cam_x=lerpf(cam_x,-.17,minf(1,dt*2))
		cam.fov=lerpf(cam.fov,62+clampf(absf(coche.vel)*.42,0,17),minf(1,dt*3))
	else:
		var lado:=Vector3(.62 if ap else .38,0,0).rotated(Vector3.UP,cam_y); ob=jug.global_position+Vector3(0,1.62,0)+lado; dist=1.75 if ap else 3.5; cam.fov=lerpf(cam.fov,48.0 if ap else 62.0,minf(1,dt*8))
	cam_d=lerpf(cam_d,dist,minf(1,dt*7)); var b:=Basis.from_euler(Vector3(cam_x,cam_y,0)); var fin:=ob+b.z*cam_d; var r:=rayo(ob,fin+b.z*.25); var q:=fin
	if r: q=ob+b.z*maxf(.35,ob.distance_to(r.position)-.3)
	q.y=maxf(q.y,Red.alt3(q)+.35); tiembla=maxf(0,tiembla-dt*1.8); q+=Vector3(randf()-.5,randf()-.5,randf()-.5)*tiembla*.35; cam.global_transform=Transform3D(b,q)
func reflejo() -> void:
	var t:=cam.global_transform; var y:=Red.alt3(foco())+.04; for w in ciudad.suelos: var m=w.get_ref(); if m: m.set_shader_parameter("plano",y)
	for m in["suelo","agua"]: ciudad.mat[m].set_shader_parameter("plano",y)
	t.origin.y=2*y-t.origin.y; var f:=func(v: Vector3): return Vector3(v.x,-v.y,v.z)
	t.basis=Basis(f.call(t.basis.x),-f.call(t.basis.y),f.call(t.basis.z)); cam_r.global_transform=t; cam_r.fov=cam.fov
func poner_calidad(q: int) -> void:
	calidad=q; ciudad.radio=[2,3,4][q]; esc_n=[.55,.8,1.0][q]; esc_t=4.0; esc_top=1.0; get_viewport().scaling_3d_scale=esc_n; trafico.tope=[14,22,30][q]; gente.tope=[14,24,34][q]; sol.directional_shadow_max_distance=[60,120,170][q]; vp.size=[Vector2i(320,148),Vector2i(480,222),Vector2i(720,332)][q]; reflejos()
func reflejos() -> void:
	var si:=refl_on and moj_q>.05; vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS if si else SubViewport.UPDATE_DISABLED
	for m in["suelo","agua"]: ciudad.mat[m].set_shader_parameter("con_reflejo",1.0 if si else 0.0); if si: ciudad.mat[m].set_shader_parameter("reflejo",vp.get_texture())
	for w in ciudad.suelos: var m=w.get_ref(); if m: m.set_shader_parameter("con_reflejo",1.0 if si else 0.0); if si: m.set_shader_parameter("reflejo",vp.get_texture())
func pausa(si: bool) -> void: get_tree().paused=si; sel=0; hud.dedos.clear(); hud.palo=Vector2.ZERO; tac.clear()
func opcion(o: String) -> void:
	match o:
		"seguir": hud.menu=false; pausa(false)
		"calidad": poner_calidad((calidad+1)%3)
		"hora": hora=fmod(hora+3,24)
		"lluvia": moj_q=0.0 if moj_q>.5 else 1.0; reflejos()
		"reflejos": refl_on=not refl_on; reflejos()
		"pend": pend_on=not pend_on
		"poli":
			poli_on=not poli_on; guarda()
			if not poli_on: sin_buscar()
		"estre": sin_buscar(); hud.menu=false; pausa(false)
		"ir0","ir1","ir2": hud.menu=false; pausa(false); viaja(SITIOS[int(o[2])])
func viaja(p: Vector3) -> void:
	if coche: subir_bajar(true)
	jug.global_position=acera(p); jug.velocity=Vector3.ZERO; listo=false; estrellas=0; calor=0
func destino(p: Vector2, n:="") -> void: meta_n=n; meta=p; camino=red.ruta(Vector2(foco().x,foco().z),p); hud.aviso("Destino marcado",1.5)
var acto:={}      # subida o bajada en marcha
func subir_bajar(forzar:=false) -> void:
	if muerto_t>0: return
	if acto.size():
		if forzar: acaba_acto()
		else: return
	if coche:
		if absf(coche.vel)>9 and not forzar: return
		var c:=coche; var w:=c.to_global(Vector3(-c.anc/2-.72,.3,.1)); var izq:=not pared(c.global_position+Vector3(0,1,0),w-c.global_position)
		if not izq: w=c.to_global(Vector3(c.anc/2+.55,.3,0))
		c.vaciar(); if not trafico.sueltos.has(c): trafico.sueltos.append(c)
		var v:=c.vel; c.vel=0; coche=null; jug.coche=null; jug.velocity=Vector3.ZERO; jug.visible=true; jug.cuerpo.rotation.y=c.rotation.y
		if forzar or not izq or absf(v)>4 or c.quemado: jug.collision_layer=2; jug.global_position=w; Sonido.suena(self,"puerta",w,-4); return
		w.y=Red.alt3(w); var r:=rayo(w+Vector3(0,1.2,0),w-Vector3(0,.6,0)); if r: w.y=r.position.y
		jug.global_position=c.to_global(silla(c)); jug.cuerpo.entero("sale"); jug.cuerpo.todo_t=-.45; jug.cuerpo.fun=1; acto={c=c,t=0.0,baja=true,fuera=w}; Sonido.suena(self,"puerta",c.global_position,-4); return
	var c:=trafico.cercano(jug.global_position,3.6); var ap:=ciudad.aparcado(jug.global_position,3.6)
	if c==null and ap.is_empty(): return
	var echa:=false
	if c==null or (ap.size() and ap[3].origin.distance_to(jug.global_position)<c.global_position.distance_to(jug.global_position)):
		ciudad.quitar(ap); c=trafico.nuevo(Ciudad.COCHES[int(String(ap[1]).substr(5))],Color(ap[4].r,ap[4].g,ap[4].b),0); c.global_transform=Transform3D(Basis(Vector3.UP,atan2(ap[3].basis.z.x,ap[3].basis.z.z)),ap[3].origin); trafico.sueltos.append(c); if testigos(18): delito(.6)
	elif not trafico.sueltos.has(c):
		var pol:=c.clase==2; trafico.sacar(c); c.sirena(false); c.empuje=Vector3.ZERO; echa=true; delito(2.2 if pol else 1.0)
	var l:=c.to_local(jug.global_position); var P:=c.to_global(Vector3(-c.anc/2-.62,.4,Coche.PUERTA[c.tipo][1]-c.larg/2-.12)); acto={c=c,t=0.0,baja=false,anda=true,esp=0.0,echa=echa,pasos=[P]}
	if pared(c.global_position+Vector3(0,1,0),P-c.global_position): dentro(c); return      # no cabe la puerta: se sube sin más
	if l.x>-c.anc/2+.1:      # está al otro lado: rodea el coche por el extremo más cercano
		var s:=-1.0 if l.z<0 else 1.0; acto.pasos=[c.to_global(Vector3(-c.anc/2-.5,.4,s*(c.larg/2+.55))),P]
		if l.x>c.anc/2-.1: acto.pasos.push_front(c.to_global(Vector3(c.anc/2+.4,.4,s*(c.larg/2+.55))))
	jug.arma=false; jug.cuerpo.arma.visible=false; jug.cuerpo.apunta=0
## Punto (en el coche) donde va el cuerpo sentado al volante
func silla(c: Coche) -> Vector3: var a:=c.asiento(); return Vector3(a.x,a.y-.56,a.z-.33)
func dentro(c: Coche) -> void:
	acto={}; c.puerta(0); coche=c; jug.coche=c; c.empuje=Vector3.ZERO; c.ocupar(jug); jug.cuerpo.entero(""); jug.cuerpo.position=Vector3.ZERO; jug.visible=false; jug.collision_layer=0; Sonido.suena(self,"puerta",c.global_position,-4); cam_quieta=0
func acaba_acto() -> void:
	var a:=acto; acto={}; jug.cuerpo.entero(""); jug.collision_layer=2; jug.velocity=Vector3.ZERO
	if is_instance_valid(a.c): a.c.puerta(0)
	if a.baja: jug.global_position=a.fuera
	elif jug.global_position.y<Red.alt3(jug.global_position): jug.global_position.y=Red.alt3(jug.global_position)+.3
func paso_acto(dt: float) -> void:
	var c: Coche=acto.c if is_instance_valid(acto.c) else null; var h: Humano=jug.cuerpo
	if c==null or c.quemado: acaba_acto(); return
	if acto.baja:
		acto.t+=dt; var t: float=acto.t; c.puerta(smoothstep(0,.45,t)*(1.0-smoothstep(1.55,1.95,t))); var k:=smoothstep(.50,1.35,t)
		jug.global_position=c.to_global(silla(c)).lerp(acto.fuera,k); h.rotation.y=c.rotation.y+sin(k*PI)*1.0; h.animar(dt,0)
		if t>1.45 and h.todo=="sale": h.entero("")
		if t>=1.95: Sonido.suena(self,"puerta",c.global_position,-4); acaba_acto()
		return
	if acto.anda:
		acto.esp+=dt; var P: Vector3=acto.pasos[0]; var d:=P-jug.global_position; d.y=0
		if d.length()<.22 or acto.esp>3.2:
			acto.pasos.pop_front(); if acto.esp>3.2: acto.pasos.clear()
			if acto.pasos.is_empty(): acto.anda=false; acto.t=0.0; acto.de=jug.global_position; acto.gi=h.rotation.y; h.gesto("usa",2.4); h.alto_t=.35
			return
		var v:=d.normalized()*minf(3.6,1.2+d.length()*3.0); jug.velocity=Vector3(v.x,jug.velocity.y-18*dt if not jug.is_on_floor() else -1.0,v.z); jug.move_and_slide(); h.rotation.y=lerp_angle(h.rotation.y,atan2(-d.x,-d.z),minf(1,dt*12)); h.animar(dt,Vector2(jug.velocity.x,jug.velocity.z).length()); return
	acto.t+=dt; var t: float=acto.t; var cara:=c.rotation.y-PI/2; jug.velocity=Vector3.ZERO; jug.collision_layer=0
	c.puerta(smoothstep(.28,.70,t)*(1.0-smoothstep(2.05,2.45,t)))
	if t>.28 and not acto.get("son",false): acto.son=true; Sonido.suena(self,"puerta",c.global_position,-4)
	if acto.echa and t>.62:      # saca al conductor y lo tira al suelo
		acto.echa=false; var n:=gente.toma("hombre"); n.azar(); n.global_position=c.to_global(Vector3(-c.anc/2-1.15,.2,.9)); n.rotation.y=c.rotation.y+PI/2; var p:=gente.base(n,"hombre"); p.a=0; p.cae=3.0; p.vel=-c.global_basis.x*2.6+Vector3(0,1.2,0); gente.lista.append(p); Sonido.suena(self,"golpe",n.global_position,-4)
	var e:=.95 if t<.95 else t
	if t<.95: h.rotation.y=lerp_angle(acto.gi,cara,smoothstep(0,.35,t)); h.animar(dt,0)
	else:
		if h.todo!="siente": h.entero("siente")
		var k:=smoothstep(.95,1.95,e); var m:=c.to_global(Vector3(-c.anc/2-.30,.10,silla(c).z)); var s:=c.to_global(silla(c)); var a: Vector3=acto.de; jug.global_position=a.lerp(m,k).lerp(m.lerp(s,k),k); h.rotation.y=lerp_angle(cara,c.rotation.y,smoothstep(1.0,1.6,t)); h.animar(dt*1.25,0)
	if t>=2.45: dentro(c)
func testigos(r: float) -> bool:
	for p in gente.lista: if p.vivo and p.n.global_position.distance_to(foco())<r and randf()<.5: return true
	return false
## Quita las estrellas y manda a casa a las patrullas
func sin_buscar() -> void:
	estrellas=0; calor=0; sin_ver=0; pierde=false; arresto=0
func guarda() -> void:
	var c:=ConfigFile.new(); c.set_value("juego","policia",poli_on); c.save("user://ajustes.cfg")
func delito(n: float) -> void:
	if not poli_on: return
	calor=minf(6,calor+n); var e:=0.0
	for i in 5: if calor>=[1.0,2.4,3.8,5.0,6.0][i]: e=i+1
	if e>estrellas: estrellas=e; sin_ver=0; hud.aviso("¡La policía te busca!",2)
func destello(p: Vector3) -> void:
	var l:=OmniLight3D.new(); l.omni_range=9; l.light_energy=3.5; l.light_color=Color(1,.75,.4); add_child(l); l.global_position=p; get_tree().create_timer(.05).timeout.connect(l.queue_free)
## Humo y marcas de goma al derrapar
var huellas: MultiMesh; var hue_i:=0; var hue_p:=Vector3.INF; var humo_r: CPUParticles3D; var humo_t:=0.0
func derrape(c: Coche, dt: float) -> void:
	if huellas==null:
		huellas=MultiMesh.new(); huellas.transform_format=MultiMesh.TRANSFORM_3D; var q:=PlaneMesh.new(); q.size=Vector2(.21,.62); var m:=StandardMaterial3D.new(); m.albedo_color=Color(.012,.012,.014,.42); m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.roughness=.6; m.render_priority=1; q.material=m; huellas.mesh=q; huellas.instance_count=480
		for i in 480: huellas.set_instance_transform(i,Transform3D(Basis(),Vector3(0,-900,0)))
		var mi:=MultiMeshInstance3D.new(); mi.multimesh=huellas; mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb=AABB(Vector3(-9000,-1000,-9000),Vector3(18000,2000,18000)); add_child(mi)
		humo_r=CPUParticles3D.new(); var g:=QuadMesh.new(); g.size=Vector2(1.5,1.5); var hm:=ShaderMaterial.new(); hm.shader=load("res://shaders/humo.gdshader"); g.material=hm; humo_r.mesh=g; humo_r.amount=46; humo_r.lifetime=1.5; humo_r.local_coords=false; humo_r.emission_shape=CPUParticles3D.EMISSION_SHAPE_BOX; humo_r.emission_box_extents=Vector3(.8,.05,.2); humo_r.direction=Vector3.UP; humo_r.spread=50; humo_r.initial_velocity_min=.4; humo_r.initial_velocity_max=1.5; humo_r.gravity=Vector3(0,.7,0); humo_r.damping_min=.5; humo_r.damping_max=1.0; var cu:=Curve.new(); cu.add_point(Vector2(0,.35)); cu.add_point(Vector2(1,1.6)); humo_r.scale_amount_curve=cu; var gr:=Gradient.new(); gr.offsets=PackedFloat32Array([0,.15,1]); gr.colors=PackedColorArray([Color(.8,.8,.8,0),Color(.8,.8,.82,.34),Color(.85,.85,.87,0)]); humo_r.color_ramp=gr; add_child(humo_r)
	var z: float=c.larg/2-Coche.DAT[c.tipo][4]; humo_r.global_transform=Transform3D(c.global_basis,c.to_global(Vector3(0,.12,z))); humo_r.emitting=true; humo_t=.12
	if hue_p.distance_to(c.global_position)>.45:
		hue_p=c.global_position; var v:=c.velocity; var a:=atan2(v.x,v.z) if v.length()>.5 else c.rotation.y
		for s in[-1,1]: var w: Vector3=c.to_global(Vector3(s*(c.anc/2-.13),0,z)); var n:=Red.normal(w.x,w.z,1.5); w.y=c.suelo_n+.035; huellas.set_instance_transform(hue_i,Transform3D(Basis(Quaternion(Vector3.UP,n))*Basis(Vector3.UP,a),w)); hue_i=(hue_i+1)%480
func chispa(p: Vector3, col: Color, n:=10) -> void:
	var c:=CPUParticles3D.new(); var q:=QuadMesh.new(); q.size=Vector2(.05,.05); var m:=StandardMaterial3D.new(); m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color=col; m.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED; q.material=m; c.mesh=q; c.amount=n; c.one_shot=true; c.explosiveness=1; c.lifetime=.5; c.spread=70; c.direction=Vector3.UP; c.initial_velocity_min=2; c.initial_velocity_max=5; add_child(c); c.global_position=p; c.emitting=true; get_tree().create_timer(1.2).timeout.connect(c.queue_free)
## Lo que pasa al llegar a un sitio del barrio
func visita(k: String, n: String) -> void:
	if k in["hospital","salud"] and jug.vida<100 and estrellas==0: jug.vida=100; hud.aviso("Te han curado",2.5)
	elif k=="policia" and estrellas==0 and escudo<100: escudo=100; hud.aviso("Chaleco antibalas",2.5)
	elif k=="deporte" and balas<60: balas=60; hud.aviso("Munición",2)
func disparo() -> void:
	if recarga>0: return
	if cargador<=0:
		if balas<=0: hud.aviso("Sin balas",1); return
		recarga=1.1; jug.cuerpo.gesto("recarga",1.5); hud.aviso("Recargando…",1); get_tree().create_timer(1.1).timeout.connect(func(): var n:=mini(12,balas); cargador=n; balas-=n; recarga=0); return
	cargador-=1; jug.cuerpo.gesto("dispara",1.7); var boca: Vector3=jug.cuerpo.arma.global_position; Sonido.suena(self,"disparo",boca,3); destello(boca); tiembla=.12; gente.asustar(boca,45); if testigos(60): delito(.35)
	var o:=cam.global_position; var d:=-cam.global_basis.z; var ini:=o+d*cam_d; var r:=rayo(ini,o+d*160,1|4); var lim: float=160.0 if r.is_empty() else o.distance_to(r.position); var mejor=null
	for p in gente.lista:
		if not p.vivo: continue
		var c: Vector3=p.n.global_position+Vector3(0,1.0,0); var t: float=(c-o).dot(d); if t<cam_d*.8 or t>lim: continue
		var q: Vector3=o+d*t-c; if Vector2(q.x,q.z).length()<.36 and absf(q.y)<.95: lim=t; mejor=p
	if mejor!=null: gente.herir(mejor,45,d*2.2+Vector3(0,1,0)); delito(1.2 if not mejor.poli else 1.8); chispa(o+d*lim,Color(.45,.02,.02),6)
	elif r: chispa(r.position,Color(1,.8,.4)); if r.collider is Coche: r.collider.dano(9); 
func punetazo() -> void:
	Sonido.suena(self,"paso",jug.global_position,-4); var f:=-jug.cuerpo.global_basis.z
	for p in gente.lista:
		var o: Vector3=p.n.global_position-jug.global_position
		if p.vivo and p.cae<=0 and o.length()<1.7 and o.normalized().dot(f)>.4: gente.herir(p,14,f*3+Vector3(0,1.5,0)); Sonido.suena(self,"golpe",jug.global_position); delito(.7 if not p.poli else 1.5); return
func dispara_poli(p: Dictionary, d: float) -> void:
	var w: Vector3=p.n.arma.global_position; Sonido.suena(self,"disparo",w,0); destello(w); if randf()<clampf(.75-d*.018,.15,.7): (coche.dano(5) if coche and randf()<.6 else hiere(7))
func hiere(n: float) -> void:
	if muerto_t>0: return
	var pa:=minf(escudo,n*.7); escudo-=pa; n-=pa; jug.vida-=n; tiembla=.3; if jug.vida<=0 and acto.size(): acaba_acto()
	if jug.vida<=0: jug.vida=0; hud.gran="HAS CAÍDO"; muerto_t=1.8
func detener(dt: float) -> void:
	arresto+=dt*1.5; hud.aviso("¡Te están deteniendo, corre!",.4); if arresto>2.4 and muerto_t<=0: hud.gran="DETENIDO"; muerto_t=1.8
func revivir() -> void:
	hud.gran=""; jug.vida=100; dinero=maxi(0,dinero-80); balas=maxi(balas,30); arresto=0; escudo=maxf(escudo,30); cargador=12; jug.arma=false; tac.clear(); viaja(SITIOS[0])
func dinero_en(p: Vector3) -> void:
	var b:=MeshInstance3D.new(); var m:=BoxMesh.new(); m.size=Vector3(.32,.03,.16); var s:=StandardMaterial3D.new(); s.albedo_color=Color(.25,.6,.3); s.emission_enabled=true; s.emission=Color(.1,.6,.2); m.material=s; b.mesh=m; add_child(b); b.global_position=Vector3(p.x,.45+Red.alt3(p),p.z); billetes.append(b)
func choque(c: Coche, i: float) -> void:
	Sonido.suena(self,"choque",c.global_position,clampf(i-14,-12,4)); chispa(c.global_position-c.global_basis.z*c.larg*.5+Vector3(0,.6,0),Color(1,.75,.35),14); if c==coche: tiembla=clampf(i*.05,0,.8)
func explota(c: Coche) -> void:
	Sonido.suena(self,"disparo",c.global_position,10,.45); chispa(c.global_position+Vector3(0,1,0),Color(1,.5,.1),60); var l:=OmniLight3D.new(); l.omni_range=22; l.light_energy=7; l.light_color=Color(1,.5,.15); add_child(l); l.global_position=c.global_position+Vector3(0,2,0); var tw:=create_tween(); tw.tween_property(l,"light_energy",0.0,.9); tw.tween_callback(l.queue_free); tiembla=.9
	if c==coche: subir_bajar(true); hiere(70)
	for p in gente.lista: if p.vivo and p.n.global_position.distance_to(c.global_position)<6: gente.herir(p,80,(p.n.global_position-c.global_position).normalized()*7+Vector3(0,5,0))
	gente.asustar(c.global_position,60)
