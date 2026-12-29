extends Node3D
var ciudad: Ciudad; var red: Red; var jug: Jugador; var trafico: Trafico; var gente: Gente; var hud: Hud; var coche: Coche=null
var cam: Camera3D; var cam_y:=0.0; var cam_x:=-.16; var cam_d:=4.2; var cam_quieta:=0.0; var tiembla:=0.0
var sol: DirectionalLight3D; var amb: Environment; var cielo: ShaderMaterial; var luces:=[]; var cam_r: Camera3D; var vp: SubViewport
var hora:=14.5; var noche:=0.0; var mojado:=0.0; var moj_q:=0.0; var reloj_s:=0.0; var calidad:=1; var refl_on:=true; var pend_on:=false
var listo:=false; var carga:=0.0; var ent:={mov=Vector2.ZERO,corre=false,salta=false,ataca=false,apunta=false,gas=0.0,freno=0.0,dir=0.0,mano=false}
var tac:={}; var dinero:=120; var estrellas:=0.0; var poli_on:=true; var calor:=0.0; var sin_ver:=0.0; var pierde:=false; var hay_coche:=false; var meta:=Vector2.INF; var camino:=PackedVector2Array(); var muerto_t:=0.0; var sel:=0; var cnt:=0; var prueba:=""; var tirados:=[]; var escudo:=40.0; var meta_n:=""; var recarga:=0.0; var arresto:=0.0; var cielo_t:=0.0
const ARMAS:={puno={n="Puños",dan=14.0,cad=.48,alc=1.75},bate={n="Bate",dan=36.0,cad=.68,alc=2.2,pre=120},pistola={n="Pistola",dan=34.0,cad=.24,carg=12,alc=130.0,disp=.006,son="disparo",per=1,auto=false,pre=350,mpre=40,mcan=36},subfusil={n="Subfusil",dan=17.0,cad=.09,carg=30,alc=95.0,disp=.021,son="metralla",per=1,auto=true,pre=1400,mpre=90,mcan=90},escopeta={n="Escopeta",dan=15.0,cad=.85,carg=6,alc=34.0,disp=.055,son="escopetazo",per=8,auto=false,pre=950,mpre=70,mcan=18}}
const ORDEN:=["puno","bate","pistola","subfusil","escopeta"]
var tengo:={puno=true,pistola=true}; var mano:="puno"; var muni:={pistola=48}; var en_carg:={pistola=12}; var gatillo:=false; var blanco=null; var trama
var balas: int:
	get: return muni.get(mano,0)
var cargador: int:
	get: return en_carg.get(mano,0)
const SITIOS:=[Vector3(8,1,14),Vector3(1020,1,-500),Vector3(1960,1,1790)]
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("prueba="): prueba=a.substr(7)
	hud=Hud.new(); hud.juego=self; var cl:=CanvasLayer.new(); add_child(cl); cl.add_child(hud); hud.process_mode=Node.PROCESS_MODE_ALWAYS; process_mode=Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame; await get_tree().process_frame
	mundo(); red=Red.new(); red.cargar(); hud.red=red; ciudad=Ciudad.new(); add_child(ciudad); ciudad.preparar(); carga=.3
	jug=Jugador.new().crear(self); add_child(jug); jug.global_position=acera(SITIOS[0]); jug.process_mode=PROCESS_MODE_PAUSABLE
	trafico=Trafico.new(); trafico.red=red; trafico.ciudad=ciudad; trafico.juego=self; gente=Gente.new(); gente.red=red; gente.juego=self; trafico.process_mode=PROCESS_MODE_PAUSABLE; gente.process_mode=PROCESS_MODE_PAUSABLE; add_child(trafico); add_child(gente)
	trama=load("res://scripts/trama.gd").new(); trama.juego=self; trama.process_mode=PROCESS_MODE_PAUSABLE; add_child(trama); hud.trama=trama; carga_partida()
	poner_calidad(calidad); var am:=AudioStreamPlayer.new(); am.stream=Sonido.de("ambiente",true); am.volume_db=-16; add_child(am); am.play()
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
func mira(d: Vector2) -> void:
	if d.length()>.012: blanco=null
	cam_y-=d.x; cam_x=clampf(cam_x-d.y,-1.1,.55); cam_quieta=2.2
func pulsa(b: String, si: bool) -> void:
	tac[b]=si
	if si:
		if b=="coche": subir_bajar()
		elif b=="arma": cambia_arma(1); tac.apunta=false; tac.apunta_f=false
		elif b=="apunta": tac.apunta_f=not tac.get("apunta_f",false); blanco=busca_blanco() if tac.apunta_f else null
		elif b=="accion": trama.accion()
		elif b=="radio": radio()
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
		if nu.call(JOY_BUTTON_DPAD_DOWN): sel=(sel+1)%maxi(1,hud.ops.size())
		if nu.call(JOY_BUTTON_DPAD_UP): sel=(sel+hud.ops.size()-1)%maxi(1,hud.ops.size())
		if nu.call(JOY_BUTTON_A) and hud.ops.size()>sel: opcion(hud.ops[sel][1])
		elif nu.call(JOY_BUTTON_B) or nu.call(JOY_BUTTON_START): opcion("seguir")
		antes=B; return
	if hud.tienda.size():
		if nu.call(JOY_BUTTON_DPAD_DOWN): sel=(sel+1)%maxi(1,hud.ops.size())
		if nu.call(JOY_BUTTON_DPAD_UP): sel=(sel+hud.ops.size()-1)%maxi(1,hud.ops.size())
		if nu.call(JOY_BUTTON_A) and hud.ops.size()>sel: trama.compra(hud.ops[sel][1])
		elif nu.call(JOY_BUTTON_B): trama.cierra()
		antes=B; return
	if hud.mapa:
		hud.mc+=l*14.0/hud.mz; hud.mz=clampf(hud.mz*(1.0+(gt-ft)*.03),.06,2.5)
		if nu.call(JOY_BUTTON_A): destino(hud.mc)
		if nu.call(JOY_BUTTON_B) or nu.call(JOY_BUTTON_BACK): hud.mapa=false
		antes=B; ent.mov=Vector2.ZERO; ent.gas=0.0; ent.freno=0.0; return
	if nu.call(JOY_BUTTON_START): hud.menu=true; pausa(true)
	if nu.call(JOY_BUTTON_BACK): hud.mapa=true; hud.mc=Vector2(foco().x,foco().z)
	if nu.call(JOY_BUTTON_Y): subir_bajar()
	if nu.call(JOY_BUTTON_DPAD_UP) or nu.call(JOY_BUTTON_RIGHT_SHOULDER) and not coche: pulsa("arma",true)
	if nu.call(JOY_BUTTON_DPAD_DOWN): recarga_ya()
	if nu.call(JOY_BUTTON_LEFT_SHOULDER): pulsa("accion",true)
	if nu.call(JOY_BUTTON_DPAD_UP) and coche: pulsa("radio",true)
	if nu.call(JOY_BUTTON_LEFT_STICK) and coche: pulsa("claxon",true)
	if r!=Vector2.ZERO: mira(Vector2(r.x*absf(r.x),r.y*absf(r.y))*.05)
	var m:=(l+kb+hud.palo).limit_length(1); ent.mov=m; ent.corre=B.get(JOY_BUTTON_A,false) or tac.get("corre_f",false) or Input.is_key_pressed(KEY_SHIFT); ent.salta=nu.call(JOY_BUTTON_X) or tac.get("salta",false) or Input.is_key_pressed(KEY_SPACE); var apa: bool=ent.apunta; ent.apunta=ft>.3 or tac.get("apunta_f",false)
	if ent.apunta and not apa and jug.arma and ft>.3: blanco=busca_blanco()
	ent.ataca=(gt>.4 or tac.get("ataca",false)) if jug.arma else (nu.call(JOY_BUTTON_B) or gt>.4 or tac.get("ataca",false))
	ent.gas=maxf(maxf(gt,float(tac.get("gas",false))),maxf(0,-kb.y)); ent.freno=maxf(maxf(ft,float(tac.get("freno",false))),maxf(0,kb.y)); ent.dir=clampf(l.x+kb.x+hud.palo.x,-1,1); ent.mano=B.get(JOY_BUTTON_RIGHT_SHOULDER,false) or tac.get("mano",false); antes=B
var golpe_c:=0.0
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
			var va: float=maxf(absf(a.v),absf(a.c.vel)); if va<4.5: continue
			var o: Vector3=a.c.to_local(jug.global_position)      # te atropellan: caja del coche, no una distancia
			if absf(o.x)<a.c.anc*.5+.28 and absf(o.z)<a.c.larg*.5+.45 and golpe_c<=0: golpe_c=1.0; hiere(va*2.1); jug.velocity=-a.c.global_basis.z*(va*.6)+a.c.global_basis.x*signf(o.x)*2.5+Vector3(0,3.4,0); jug.global_position.y+=.2; a.par=2.5; Sonido.suena(self,"golpe",jug.global_position,3)
	golpe_c-=dt
	recarga=recarga if jug.arma else 0.0; marca_t-=dt; if not ent.ataca: gatillo=false
	gua_t-=dt; if gua_t<0: gua_t=30.0; if prueba=="": guarda()
	cnt+=1
	if cnt%10==0:
		hay_coche=coche==null and (trafico.cercano(jug.global_position,3.6)!=null or ciudad.aparcado(jug.global_position,3.6).size()>0)
		if meta!=Vector2.INF:
			var p:=Vector2(foco().x,foco().z); if p.distance_to(meta)<18: meta=Vector2.INF; camino.clear(); hud.aviso("Has llegado")
			elif cnt%60==0: camino=red.ruta(p,meta)
	for i in range(tirados.size()-1,-1,-1):
		var b: Dictionary=tirados[i]; b.n.rotation.y+=dt*2; b.t-=dt
		if b.t<0: b.n.queue_free(); tirados.remove_at(i); continue
		if b.n.global_position.distance_to(jug.global_position)<1.4 and not coche:
			if b.k=="euros": gana(b.c)
			else:
				var nueva: bool=not tengo.has(b.k); tengo[b.k]=true; muni[b.k]=muni.get(b.k,0)+b.c
				if not en_carg.has(b.k): en_carg[b.k]=0
				hud.aviso(("%s  +%d balas"%[ARMAS[b.k].n,b.c]) if nueva else "+%d balas"%b.c,1.6); Sonido.suena(self,"recarga",jug.global_position,-6)
			b.n.queue_free(); tirados.remove_at(i)
	# policía
	if estrellas>0:
		var vist:=false
		for a in trafico.autos: if a.pol and a.c.global_position.distance_to(foco())<75: vist=true
		for p in gente.lista: if p.poli and p.vivo and p.n.global_position.distance_to(foco())<50: vist=true
		sin_ver=0.0 if vist else sin_ver+dt; pierde=sin_ver>4
		if sin_ver>14+estrellas*6: estrellas=0;calor=0;pierde=false;hud.aviso("Has despistado a la policía"); Sonido.suena(self,"punto",foco(),-6)
	else: calor=maxf(0,calor-dt*.05)
	arresto=maxf(0,arresto-dt*.5); if jug.vida<100 and estrellas==0: jug.vida=minf(maxf(jug.vida,50),jug.vida+dt*1.2)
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
	sol.light_color=Color(.55,.66,1) if luna else Color(1,.55,.3).lerp(Color(1,.93,.82),cal); sol.light_energy=(.36 if luna else lerpf(.25,1.62,smoothstep(.02,.35,d.y)))*(1.0-.55*mojado); sol.shadow_enabled=calidad>0 or not luna
	amb.ambient_light_energy=lerpf(8.6,.92,dia); amb.ambient_light_sky_contribution=1; amb.fog_light_color=Color(.07,.055,.06).lerp(Color(.70,.74,.78) if cal>.5 else Color(.72,.50,.40).lerp(Color(.62,.70,.80),cal*2),dia); amb.fog_density=.0013+.0012*mojado+.0007*noche; amb.tonemap_exposure=lerpf(1.25,.88,dia)
	var p:=foco(); var l:=[]; var c:=Vector2i(floori(p.x/20),floori(p.z/20))
	if noche>.05:
		for x in range(-2,3): for y in range(-2,3): for q in ciudad.postes.get(c+Vector2i(x,y),[]): if q[2]=="farola" or q[2]=="fernandina": l.append([q[0].distance_to(Vector2(p.x,p.z)),q[0],q[2]=="fernandina"])
		l.sort_custom(func(u,v): return u[0]<v[0])
	for i in luces.size():
		luces[i].visible=i<l.size() and i<[3,5,7][calidad]
		if luces[i].visible: luces[i].position=Vector3(l[i][1].x,(4.3 if l[i][2] else 6.6)+Red.alt(l[i][1].x,l[i][1].y),l[i][1].y); luces[i].light_energy=(3.2 if l[i][2] else 5.0)*noche*smoothstep(46,30,l[i][0])
## Enemigo al que ayudar a apuntar: el más centrado en pantalla, y antes los que te atacan
func busca_blanco():
	var m:=1e9; var o=null; var f:=Vector3(0,0,-1).rotated(Vector3.UP,cam_y)
	for p in gente.lista:
		if not p.vivo: continue
		var d: Vector3=p.n.global_position-jug.global_position; var l:=d.length(); if l>45 or l<.8: continue
		var a:=absf(f.angle_to(Vector3(d.x,0,d.z))); var malo: bool=p.rol=="enemigo" or p.rol=="furioso" or (p.poli and estrellas>0)
		if a>(1.15 if malo else .32) or not despejado(jug.global_position+Vector3(0,1.6,0),p.n.global_position+Vector3(0,1.2,0)): continue
		var k:=a*20+l*.4+(0.0 if malo else 25.0); if k<m: m=k; o=p
	return o
var cam_l:=4.0
func camara(dt: float) -> void:
	if blanco!=null:
		if not ent.apunta or not blanco.vivo or coche: blanco=busca_blanco() if ent.apunta and not coche and not blanco.vivo else null
		else:
			var g: Vector3=blanco.n.global_position+Vector3(0,.45 if blanco.cae>0 else 1.22,0)-cam.global_position; cam_y=lerp_angle(cam_y,atan2(-g.x,-g.z),minf(1,dt*11)); cam_x=lerpf(cam_x,atan2(g.y,Vector2(g.x,g.z).length()),minf(1,dt*11))
	cam_quieta-=dt; var ob: Vector3; var dist: float; var ap: bool=jug.arma and ent.apunta and not coche
	if coche:
		ob=coche.global_position+Vector3(0,1.55 if coche.tipo!="furgoneta" else 1.9,0); dist=6.2+absf(coche.vel)*.045
		if cam_quieta<=0 and absf(coche.vel)>2: cam_y=lerp_angle(cam_y,coche.rotation.y+(PI if coche.vel<-3 else 0.0),minf(1,dt*3.2)); cam_x=lerpf(cam_x,-.17,minf(1,dt*2))
		cam.fov=lerpf(cam.fov,62+clampf(absf(coche.vel)*.42,0,17),minf(1,dt*3))
	else:
		var lado:=Vector3(.62 if ap else .38,0,0).rotated(Vector3.UP,cam_y); ob=jug.global_position+Vector3(0,1.62,0)+lado; dist=1.75 if ap else 3.5; cam.fov=lerpf(cam.fov,48.0 if ap else 62.0,minf(1,dt*8))
	cam_d=lerpf(cam_d,dist,minf(1,dt*7)); var b:=Basis.from_euler(Vector3(cam_x,cam_y,0)); var fin:=ob+b.z*cam_d; var q:=fin; var lim:=cam_d
	var pr:=PhysicsRayQueryParameters3D.create(ob,fin+b.z*.25,1|4); if coche: pr.exclude=[coche.get_rid()]
	var r:=get_world_3d().direct_space_state.intersect_ray(pr); if r: lim=maxf(.35,ob.distance_to(r.position)-.3)
	if not coche:
		var tp:=ciudad.tapa(ob,fin+b.z*.2,1.2); if tp.size(): lim=minf(lim,maxf(.35,(cam_d+.2)*tp[0]-.25))
	cam_l=minf(lim,cam_l+dt*9.0) if lim>cam_l else lerpf(cam_l,lim,minf(1,dt*30)); q=ob+b.z*cam_l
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
		"calidad": poner_calidad((calidad+1)%3); guarda()
		"hora": hora=fmod(hora+3,24)
		"lluvia": moj_q=0.0 if moj_q>.5 else 1.0; reflejos()
		"reflejos": refl_on=not refl_on; reflejos()
		"pend": pend_on=not pend_on
		"poli":
			poli_on=not poli_on; guarda()
			if not poli_on: sin_buscar()
		"estre": sin_buscar(); hud.menu=false; pausa(false)
		"nueva": hud.menu=false; pausa(false); nueva_partida()
		"deja": trama.pierde("Misión abandonada"); hud.menu=false; pausa(false)
		"ir0","ir1","ir2": hud.menu=false; pausa(false); viaja(SITIOS[int(o[2])])
func viaja(p: Vector3) -> void:
	if acto.size(): acaba_acto()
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
		if rad: rad.stop()
		var v:=c.vel; c.vel=0; coche=null; jug.coche=null; jug.velocity=Vector3.ZERO; jug.visible=true; jug.cuerpo.rotation.y=c.rotation.y
		if forzar or not izq or absf(v)>4 or c.quemado: jug.collision_layer=2; jug.global_position=w; Sonido.suena(self,"puerta",w,-4); return
		w.y=Red.alt3(w); var r:=rayo(w+Vector3(0,1.2,0),w-Vector3(0,.6,0)); if r: w.y=r.position.y
		jug.global_position=c.to_global(silla(c)); jug.cuerpo.entero("sale"); jug.cuerpo.todo_t=-.45; jug.cuerpo.fun=1; acto={c=c,t=0.0,baja=true,fuera=w}; Sonido.suena(self,"puerta",c.global_position,-4); return
	var c:=trafico.cercano(jug.global_position,3.6); var ap:=ciudad.aparcado(jug.global_position,3.6)
	if c==null and ap.is_empty(): return
	var echa:=false
	if c==null or (ap.size() and ap[3].origin.distance_to(jug.global_position)<c.global_position.distance_to(jug.global_position)):
		c=trafico.de_aparcado(ap); c.alarma=6.0 if randf()<.35 else 0.0; if testigos(18) or c.clase==2: delito(.6 if c.clase!=2 else 1.6)
	elif not trafico.sueltos.has(c):
		var pol:=c.clase==2; trafico.sacar(c); c.sirena(false); c.empuje=Vector3.ZERO; echa=true; delito(2.2 if pol else 1.0)
	var l:=c.to_local(jug.global_position); var P:=c.to_global(Vector3(-c.anc/2-.62,.4,Coche.PUERTA[c.tipo][1]-c.larg/2-.12)); acto={c=c,t=0.0,baja=false,anda=true,esp=0.0,echa=echa,pasos=[P]}
	if pared(c.global_position+Vector3(0,1,0),P-c.global_position): dentro(c); return      # no cabe la puerta: se sube sin más
	if l.x>-c.anc/2+.1:      # está al otro lado: rodea el coche por el extremo más cercano
		var s:=-1.0 if l.z<0 else 1.0; acto.pasos=[c.to_global(Vector3(-c.anc/2-.5,.4,s*(c.larg/2+.55))),P]
		if l.x>c.anc/2-.1: acto.pasos.push_front(c.to_global(Vector3(c.anc/2+.4,.4,s*(c.larg/2+.55))))
	jug.cuerpo.arma.visible=false; jug.cuerpo.apunta=0; blanco=null; tac.apunta_f=false
## Punto (en el coche) donde va el cuerpo sentado al volante
func silla(c: Coche) -> Vector3: var a:=c.asiento(); return Vector3(a.x,a.y-.56,a.z-.33)
func dentro(c: Coche) -> void:
	acto={}; c.puerta(0); coche=c; jug.coche=c; c.empuje=Vector3.ZERO; c.ocupar(jug); jug.cuerpo.entero(""); jug.cuerpo.position=Vector3.ZERO; jug.visible=false; jug.collision_layer=0; Sonido.suena(self,"puerta",c.global_position,-4); cam_quieta=0; c.alarma=0; pon_radio()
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
## Partida: se guarda sola cada medio minuto, al acabar misiones y en el piso
var gua_t:=30.0
func guarda() -> void:
	var c:=ConfigFile.new(); c.set_value("juego","policia",poli_on); c.set_value("juego","calidad",calidad); c.set_value("juego","emisora",emisora)
	if listo and muerto_t<=0: var f:=foco(); pos_g=[f.x,f.z]
	for k in["dinero","tengo","muni","en_carg","escudo","hora","bajas","pos_g","ropa"]: c.set_value("partida",k,get(k))
	c.set_value("partida","vida",jug.vida); c.set_value("partida","trama",trama.guarda()); c.save("user://ajustes.cfg")
var pos_g:=[]; var ropa:=0
const ROPA:=[["Verde de siempre",Color(.30,.33,.30),Color(.17,.24,.40)],["Chándal negro",Color(.03,.03,.035),Color(.035,.035,.04)],["Franja roja",Color(.62,.60,.58),Color(.40,.03,.03)],["Sudadera gris",Color(.36,.37,.39),Color(.06,.06,.07)],["Azul de obra",Color(.05,.13,.34),Color(.05,.10,.24)],["Todo de blanco",Color(.72,.71,.68),Color(.66,.65,.62)],["Mostaza",Color(.52,.33,.06),Color(.08,.08,.09)]]
func viste(i: int) -> void: ropa=i%ROPA.size(); jug.cuerpo.color(ROPA[ropa][1],ROPA[ropa][2],Color(.78,.55,.43),Color(.13,.08,.05))
func carga_partida() -> void:
	var c:=ConfigFile.new(); if c.load("user://ajustes.cfg")!=OK: return
	poli_on=c.get_value("juego","policia",true); calidad=c.get_value("juego","calidad",1); emisora=c.get_value("juego","emisora",0)
	if not c.has_section("partida") or prueba!="": return
	for k in["dinero","tengo","muni","en_carg","escudo","hora","bajas","pos_g","ropa"]: set(k,c.get_value("partida",k,get(k)))
	jug.vida=maxf(30,c.get_value("partida","vida",100.0)); viste(ropa); trama.recupera(c.get_value("partida","trama",{}))
	if pos_g.size()==2: jug.global_position=acera(Vector3(pos_g[0],1,pos_g[1]))
func nueva_partida() -> void:
	dinero=120; tengo={puno=true,pistola=true}; muni={pistola=48}; en_carg={pistola=12}; escudo=40; bajas=0; hora=10; jug.vida=100; viste(0); trama.recupera({}); sin_buscar(); coge("puno"); viaja(SITIOS[0]); guarda(); hud.aviso("Partida nueva",3)
## Radio del coche
var emisora:=0; var rad: AudioStreamPlayer
const EMI:=["Radio Portazgo  ·  tranquila","La Villa 28031  ·  ritmo","Ensanche FM  ·  nocturna","Radio apagada"]
func radio() -> void: emisora=(emisora+1)%4; pon_radio()
func pon_radio() -> void:
	if rad==null: rad=AudioStreamPlayer.new(); rad.process_mode=PROCESS_MODE_PAUSABLE; add_child(rad)
	hud.radio_t=3.0 if coche else 0.0
	if coche==null or emisora==3: rad.stop()
	else: rad.stream=Sonido.de("radio%d"%(emisora+1),true); rad.volume_db=-13; rad.play(randf()*rad.stream.get_length())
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
## Pasa al arma siguiente de las que llevas
func cambia_arma(s: int) -> void:
	var i:=ORDEN.find(mano)
	for k in ORDEN.size():
		i=wrapi(i+s,0,ORDEN.size()); if tengo.has(ORDEN[i]): break
	coge(ORDEN[i])
func coge(a: String) -> void:
	mano=a; jug.arma=ARMAS[a].has("carg"); recarga=0; blanco=null
	if a!="puno": jug.cuerpo.empuna(a)
	jug.cuerpo.arma.visible=a!="puno"; Sonido.suena(self,"tecla",jug.global_position,-10)
func recarga_ya() -> void:
	if recarga>0 or not jug.arma or coche or not ARMAS[mano].has("carg"): return
	var C: int=ARMAS[mano].carg; if cargador>=C: return
	if balas<=0: hud.aviso("Sin balas: busca una armería",1.4); Sonido.suena(self,"sinbala",jug.global_position,-4); jug.enfria=.4; return
	var a:=mano; recarga=1.15; jug.cuerpo.gesto("recarga",1.45); Sonido.suena(self,"recarga",jug.global_position,-3)
	get_tree().create_timer(1.15,false).timeout.connect(func():
		if mano!=a or recarga<=0: return
		var n:=mini(C-int(en_carg.get(a,0)),muni.get(a,0)); en_carg[a]=int(en_carg.get(a,0))+n; muni[a]-=n; recarga=0)
func disparo() -> bool:
	if not ARMAS[mano].has("carg"): return false
	var A: Dictionary=ARMAS[mano]
	if recarga>0 or (gatillo and not A.auto and hud.mando): return false
	if cargador<=0: recarga_ya(); return false
	gatillo=true; en_carg[mano]-=1; jug.cuerpo.gesto("dispara",1.7 if not A.auto else 3.2); var boca: Vector3=jug.cuerpo.arma.global_position; Sonido.suena(self,A.son,boca,3); destello(boca); tiembla=maxf(tiembla,.12 if mano!="escopeta" else .30); cam_x=minf(.5,cam_x+(.006 if A.auto else .012)); gente.asustar(boca,45)
	if testigos(55): delito(.30 if not A.auto else .10)
	var o:=cam.global_position; var fr:=-cam.global_basis.z; var ini:=o+fr*cam_l; var suma:={}
	for z in A.per:
		var s: float=A.disp*(1.0 if ent.apunta else 2.2); var d:=(fr+cam.global_basis.x*randfn(0,s)+cam.global_basis.y*randfn(0,s)).normalized()
		var r:=rayo(ini,o+d*A.alc,1|4); var lim: float=A.alc if r.is_empty() else o.distance_to(r.position); var tp:=ciudad.tapa(ini,ini+d*(lim-cam_l),1.0); var ob=null
		if tp.size() and (r.is_empty() or cam_l+(lim-cam_l)*tp[0]<lim): lim=cam_l+(lim-cam_l)*tp[0]; ob=tp[1]; r={}
		var mejor=null; var cab:=false
		for p in gente.lista:
			if not p.vivo: continue
			var bajo: bool=p.cae>0; var c: Vector3=p.n.global_position+Vector3(0,.35 if bajo else .92,0); var t: float=(c-o).dot(d); if t<cam_l*.8 or t>lim: continue
			var q: Vector3=o+d*t-c; if Vector2(q.x,q.z).length()<(.7 if bajo else .34) and absf(q.y)<(.35 if bajo else .92): lim=t; mejor=p; cab=q.y>.60 and not bajo
		var pto:=o+d*lim
		if mejor!=null:
			var h: float=A.dan*(2.6 if cab else 1.0)*(clampf(1.4-lim/A.alc,.35,1) if A.per>1 else 1.0); suma[mejor]=suma.get(mejor,0.0)+h; chispa(pto,Color(.45,.02,.02),6); marca_t=.18; marca_c=cab
		elif ob!=null:
			chispa(pto,Color(1,.8,.4),7); Sonido.suena(self,"metal",pto,-12,1.6)
			if ob[2] in["coche","taxi","patrulla"]:
				var ap:=ciudad.de_poste(ob); if ap.size(): var c:=trafico.de_aparcado(ap); c.dano(A.dan*.28); c.alarma=8.0
		elif r:
			chispa(r.position,Color(1,.8,.4),7); if r.collider is Coche: r.collider.dano(A.dan*.28); Sonido.suena(self,"metal",r.position,-12,1.6)
			else: agujero(r.position,r.normal)
	for p in suma:
		var pol: bool=p.poli; var civ: bool=p.rol==""; gente.herir(p,suma[p],fr*(6.0 if mano=="escopeta" and suma[p]>50 else 2.0)+Vector3(0,1.2,0)); if civ or pol: delito(1.2 if civ else 1.8)
	if cargador<=0 and balas>0: get_tree().create_timer(.35,false).timeout.connect(recarga_ya)
	return true
var marca_t:=0.0; var marca_c:=false; var agu: MultiMesh; var agu_i:=0
func agujero(p: Vector3, n: Vector3) -> void:
	if agu==null:
		agu=MultiMesh.new(); agu.transform_format=MultiMesh.TRANSFORM_3D; var q:=PlaneMesh.new(); q.size=Vector2(.09,.09); var m:=StandardMaterial3D.new(); m.albedo_texture=Sonido.suave(); m.albedo_color=Color(.02,.02,.02,1); m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; q.material=m; agu.mesh=q; agu.instance_count=70
		for i in 70: agu.set_instance_transform(i,Transform3D(Basis(),Vector3(0,-900,0)))
		var mi:=MultiMeshInstance3D.new(); mi.multimesh=agu; mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb=AABB(Vector3(-9000,-1000,-9000),Vector3(18000,2000,18000)); add_child(mi)
	agu.set_instance_transform(agu_i,Transform3D(Basis(Quaternion(Vector3.UP,n)) if absf(n.y)<.999 else Basis(),p+n*.02)); agu_i=(agu_i+1)%70
func punetazo() -> void:
	var A: Dictionary=ARMAS[mano]; var f:=-jug.cuerpo.global_basis.z; var ob=null; var m:=A.alc as float
	for p in gente.lista:      # se encara solo con el más cercano que tengas delante
		var o: Vector3=p.n.global_position-jug.global_position; if p.vivo and p.cae<=0 and o.length()<m+.5 and o.normalized().dot(f)>.1: m=o.length(); ob=p
	if ob!=null: var o: Vector3=ob.n.global_position-jug.global_position; jug.cuerpo.rotation.y=atan2(-o.x,-o.z)
	Sonido.suena(self,"paso",jug.global_position,-4,.8); var ar:=mano
	get_tree().create_timer(.20,false).timeout.connect(func():
		if muerto_t>0 or coche: return
		var g:=-jug.cuerpo.global_basis.z
		for p in gente.lista:
			var o: Vector3=p.n.global_position-jug.global_position
			if p.vivo and p.cae<=0 and o.length()<A.alc and o.normalized().dot(g)>.35:
				var civ: bool=p.rol==""; var fuerte: bool=ar=="bate" or jug.cuerpo.puno%3==0; gente.herir(p,A.dan,g*(5.0 if fuerte else 2.4)+Vector3(0,1.8,0)); Sonido.suena(self,"golpe",jug.global_position,2); tiembla=maxf(tiembla,.10); marca_t=.15; marca_c=false; gente.provoca(p)
				if p.poli: delito(1.5)
				elif civ and testigos(25): delito(.6)
				return
		var q:=jug.global_position+g*1.0; var c:=ciudad.choque_poste(Vector2(q.x,q.z),.35)      # también sirve contra las cosas
		if c.size():
			Sonido.suena(self,"metal",q,-8,1.2); chispa(q+Vector3(0,1,0),Color(1,.8,.4),5)
			if c[2] in["coche","taxi","patrulla"]: var ap:=ciudad.de_poste(c[3]); if ap.size(): var k:=trafico.de_aparcado(ap); k.dano(6 if ar=="bate" else 2); k.alarma=9.0)
func dispara_npc(p: Dictionary, d: float) -> void:
	var w: Vector3=p.n.arma.global_position; Sonido.suena(self,ARMAS[p.arma].son,w,0); destello(w); var mueve: float=clampf((absf(coche.vel) if coche else jug.v)*.02,0,.3)
	if randf()<clampf(.70-d*.017-mueve,.08,.62)*(.55 if p.arma=="subfusil" else 1.0):
		if coche and randf()<.65: coche.dano(4)
		else: hiere(7 if p.arma!="subfusil" else 5)
	else: chispa(foco()+Vector3(randf_range(-1.5,1.5),randf_range(.1,1.5),randf_range(-1.5,1.5)),Color(1,.85,.5),4)
## Avisos al morir alguien, para las misiones y las cuentas
var bajas:=0
func baja(p: Dictionary) -> void: bajas+=1; trama.baja(p)
func gana(n: int) -> void: dinero+=n; hud.aviso("+%d €"%n,1.5); Sonido.suena(self,"dinero",foco(),-4)
func suelta_arma(p: Vector3, a: String) -> void: tira(p,a,int(ARMAS[a].carg*randf_range(.8,1.6)))
func dinero_en(p: Vector3) -> void: tira(p,"euros",randi_range(8,60))
func tira(p: Vector3, k: String, c: int) -> void:
	var b:=MeshInstance3D.new(); var s:=StandardMaterial3D.new(); s.emission_enabled=true
	if k=="euros": var m:=BoxMesh.new(); m.size=Vector3(.32,.03,.16); b.mesh=m; s.albedo_color=Color(.25,.6,.3); s.emission=Color(.1,.6,.2)
	else: b.mesh=Ciudad.malla(k); b.scale=Vector3.ONE*1.5; s.albedo_color=Color(.12,.12,.13); s.emission=Color(1,.6,.1); s.emission_energy_multiplier=.5
	b.material_override=s; add_child(b); b.global_position=Vector3(p.x,.55+Red.alt3(p),p.z); tirados.append({n=b,k=k,c=c,t=60.0})
## Mobiliario roto: solo te denuncian si alguien lo ve y es gordo
func destrozo(m: float) -> void:
	if m>=30 and testigos(30): delito(.18)
func surtidor(p: Vector3) -> void:
	var c:=CPUParticles3D.new(); var q:=QuadMesh.new(); q.size=Vector2(.5,.5); var m:=ShaderMaterial.new(); m.shader=load("res://shaders/humo.gdshader"); q.material=m; c.mesh=q; c.amount=70; c.lifetime=1.3; c.direction=Vector3.UP; c.spread=9; c.initial_velocity_min=7.5; c.initial_velocity_max=9.5; c.gravity=Vector3(0,-11,0); c.color=Color(.80,.88,.95,.55); add_child(c); c.global_position=p; get_tree().create_timer(16,false).timeout.connect(c.queue_free)
func hiere(n: float, chal:=true) -> void:
	if muerto_t>0 or acto.size() and acto.get("baja",false): return
	var pa:=minf(escudo,n*.7) if chal else 0.0; escudo-=pa; n-=pa; hud.dolor=.5; if n>3 and not coche: jug.cuerpo.gesto("impacto",1.3)
	jug.vida-=n; tiembla=.3; if jug.vida<=0 and acto.size(): acaba_acto()
	if jug.vida<=0: jug.vida=0; hud.gran="HAS CAÍDO"; muerto_t=2.2; trama.pierde("Has caído"); if not coche: jug.cuerpo.entero("muere")
func detener(dt: float) -> void:
	arresto+=dt*1.5; hud.aviso("¡Te están deteniendo, corre!",.4); if arresto>2.4 and muerto_t<=0: hud.gran="DETENIDO"; muerto_t=2.0; trama.pierde("Te han detenido")
func revivir() -> void:
	var pres: bool=hud.gran=="DETENIDO"; var m:=1e9; var o: Vector3=SITIOS[0]; var nom:=""; var f:=foco()      # al hospital o a la comisaría más cercana
	for s in hud.sitios:
		if s[0]==("policia" if pres else "hospital"): var d:=Vector2(s[2]-f.x,s[3]-f.z).length(); if d<m: m=d; o=Vector3(s[2],1,s[3]); nom=s[1]
	var pago:=mini(dinero,clampi(int(dinero*.10),40,600)); hud.gran=""; jug.vida=100; dinero-=pago; arresto=0; escudo=0; tac.clear(); jug.cuerpo.entero(""); jug.caida=0; coge("puno")
	if pres: for a in muni: muni[a]=int(muni[a]*.5)
	hora=fmod(hora+(6 if pres else 3),24); viaja(o); hud.aviso("%s: −%d €"%[nom,pago],4); guarda()
func choque(c: Coche, i: float) -> void:
	Sonido.suena(self,"choque",c.global_position,clampf(i-14,-12,4)); chispa(c.global_position-c.global_basis.z*c.larg*.5+Vector3(0,.6,0),Color(1,.75,.35),14); if c==coche: tiembla=clampf(i*.05,0,.8)
func explota(c: Coche) -> void:
	Sonido.suena(self,"explosion",c.global_position,12); chispa(c.global_position+Vector3(0,1,0),Color(1,.5,.1),60); var l:=OmniLight3D.new(); l.omni_range=20; l.light_energy=3.6; l.light_color=Color(1,.5,.15); add_child(l); l.global_position=c.global_position+Vector3(0,2,0); var tw:=create_tween(); tw.tween_property(l,"light_energy",0.0,.9); tw.tween_callback(l.queue_free); tiembla=.9
	var h:=CPUParticles3D.new(); var q:=QuadMesh.new(); q.size=Vector2(3,3); var m:=ShaderMaterial.new(); m.shader=load("res://shaders/humo.gdshader"); q.material=m; h.mesh=q; h.amount=40; h.lifetime=2.6; h.explosiveness=.55; h.emission_shape=CPUParticles3D.EMISSION_SHAPE_SPHERE; h.emission_sphere_radius=1.2; h.direction=Vector3.UP; h.spread=35; h.initial_velocity_min=2; h.initial_velocity_max=6; h.gravity=Vector3(0,1.2,0); var gr:=Gradient.new(); gr.offsets=PackedFloat32Array([0,.12,.3,1]); gr.colors=PackedColorArray([Color(1,.85,.4,.95),Color(1,.45,.1,.85),Color(.12,.11,.11,.6),Color(.1,.1,.1,0)]); h.color_ramp=gr; add_child(h); h.global_position=c.global_position+Vector3(0,.8,0); get_tree().create_timer(9,false).timeout.connect(h.queue_free)
	for o in trafico.get_children():      # la onda empuja y daña a los coches de al lado
		if o is Coche and o!=c and not o.quemado and o.global_position.distance_to(c.global_position)<7: var d: Vector3=(o.global_position-c.global_position).normalized(); d.y=0; o.golpeado(d*6,3); o.dano.call_deferred(38)
	if c!=coche and not coche and jug.global_position.distance_to(c.global_position)<6.5: hiere(75-jug.global_position.distance_to(c.global_position)*9); jug.velocity=(jug.global_position-c.global_position).normalized()*7+Vector3(0,4,0)
	if c==coche: subir_bajar(true); hiere(70)
	for p in gente.lista: if p.vivo and p.n.global_position.distance_to(c.global_position)<6: gente.herir(p,80,(p.n.global_position-c.global_position).normalized()*7+Vector3(0,5,0))
	gente.asustar(c.global_position,60)
