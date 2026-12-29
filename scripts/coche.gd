class_name Coche extends CharacterBody3D
## Coche conducible. También lo usa el tráfico, que lo mueve por carriles.
const DAT:={compacto=[4.18,1.78,.325,.84,.76,44.0,8.5],berlina=[4.72,1.84,.335,.90,.96,52.0,10.0],todocamino=[4.48,1.88,.37,.88,.92,48.0,9.4],furgoneta=[4.98,1.94,.335,.88,1.0,38.0,7.0],familiar=[4.68,1.82,.33,.89,.98,48.0,9.2],deportivo=[4.46,1.88,.335,.90,1.02,66.0,14.5]}
var tipo:="compacto"; var clase:=0  # 0 normal 1 taxi 2 policía
var ruedas:=[]; var cuerpo: Node3D; var caja: MeshInstance3D; var vel:=0.0; var lat:=0.0; var giro:=0.0; var vida:=100.0; var conductor=null
var gas:=0.0; var freno:=0.0; var dir:=0.0; var mano:=false; var rueda_a:=0.0; var faros:=[]; var luz_t:=0.0
var motor: AudioStreamPlayer3D; var chirrido: AudioStreamPlayer3D; var sir: AudioStreamPlayer3D; var humo: CPUParticles3D; var puente: Array=[]
var ciudad: Ciudad; var juego; var color: Color; var larg:=4.0; var anc:=1.8; var incl:=Vector2.ZERO; var suelo_n:=0.0; var quemado:=false; var fantasma:=false
static var mats:={}; static var cache:={}
## Material de carrocería: atlas del modelo o rotulación de taxi/policía
static func material(t: String, k: int, multi: bool) -> ShaderMaterial:
	var n:=t if k==0 else ("taxi" if k==1 else "policia"); var c:=n+str(multi)
	if not mats.has(c):
		var m:=ShaderMaterial.new(); m.shader=load("res://shaders/coche.gdshader"); m.set_shader_parameter("ac",load("res://texturas/%s_c.png"%n)); m.set_shader_parameter("am",load("res://texturas/%s_m.png"%n)); m.set_shader_parameter("multi",multi)
		if k>0: m.set_shader_parameter("librea",1.0); m.set_shader_parameter("espejo",Vector4(.320,.140,.402,.168) if k==1 else Vector4(.4590,.186,.6440,.2265)); m.set_shader_parameter("espejo2",Vector4(.556,.140,.638,.160) if k==1 else Vector4())
		mats[c]=m
	return mats[c]
func crear(t: String, c: Color, k: int, ci: Ciudad, j) -> Coche:
	tipo=t; clase=k; ciudad=ci; juego=j; color=c; var d: Array=DAT[t]; larg=d[0]; anc=d[1]
	if k==1: t="familiar"; tipo=t; d=DAT[t]; larg=d[0]; anc=d[1]
	if k==2: t="todocamino"; tipo=t; d=DAT[t]; larg=d[0]; anc=d[1]
	var mat:=material(t,k,false)
	if not cache.has(t): cache[t]=[Ciudad.malla(t,"Carroceria"),Ciudad.malla(t,"Rueda")]
	collision_layer=4; collision_mask=1|4; motion_mode=MOTION_MODE_FLOATING
	var s:=CollisionShape3D.new(); var b:=BoxShape3D.new(); b.size=Vector3(anc-.06,.85,larg-.1); s.shape=b; s.position.y=.82; add_child(s)
	cuerpo=Node3D.new(); add_child(cuerpo); caja=MeshInstance3D.new(); caja.mesh=cache[t][0]; caja.material_override=mat; caja.layers=3; cuerpo.add_child(caja)
	caja.set_instance_shader_parameter("pintura",c); luces(0,0)
	for i in 4:
		var e:=Node3D.new(); var r:=MeshInstance3D.new(); r.mesh=cache[t][1]; r.material_override=mat; r.layers=3; var sx:=1.0 if i%2==0 else -1.0
		e.position=Vector3(sx*(anc/2-.13),d[2],-larg/2+d[3] if i<2 else larg/2-d[4]); add_child(e); e.add_child(r); r.scale.x=sx; r.set_instance_shader_parameter("pintura",c); ruedas.append([e,r])
	if k==1: techo(Vector3(.5,.12,.16),Color(.1,1,.2) ,1.6)
	if k==2:
		for i in 2:
			var m:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=Vector3(.5,.1,.24); m.mesh=bm; var sm:=StandardMaterial3D.new(); sm.albedo_color=Color(.02,.05,.3); sm.emission_enabled=true; sm.emission=Color(.05,.2,1); sm.emission_energy_multiplier=0; m.material_override=sm; m.position=Vector3(-.28+i*.56,alto()+.05,.1); m.layers=3; cuerpo.add_child(m); puente.append(sm)
	return self
func alto() -> float: return {compacto=1.46,berlina=1.45,todocamino=1.67,furgoneta=1.94,familiar=1.48,deportivo=1.29}[tipo]
func techo(s: Vector3, c: Color, e: float) -> void:
	var m:=MeshInstance3D.new(); var b:=BoxMesh.new(); b.size=s; m.mesh=b; var sm:=StandardMaterial3D.new(); sm.albedo_color=c*.3; sm.emission_enabled=true; sm.emission=c; sm.emission_energy_multiplier=e; m.material_override=sm; m.position=Vector3(0,alto()+.06,.1); cuerpo.add_child(m)
## Puerta del conductor: se recorta de la propia carrocería y gira sobre su bisagra. a: 0 cerrada, 1 abierta
const PUERTA:={compacto=[1.33,2.68,.33,1.35],berlina=[1.40,2.94,.33,1.33],familiar=[1.38,2.88,.33,1.355],todocamino=[1.41,2.66,.47,1.555],furgoneta=[1.38,2.45,.36,1.80],deportivo=[1.40,3.00,.265,1.075]}
var hoja: Node3D=null; var hueco: Node3D=null
func puerta(a: float) -> void:
	if a<=.01:
		if hoja: hoja.queue_free(); hoja=null; hueco.queue_free(); hueco=null; caja.set_instance_shader_parameter("puerta",Vector4())
		return
	var P: Array=PUERTA[tipo]; var z0: float=P[0]-larg/2
	if hoja==null:
		caja.set_instance_shader_parameter("puerta",Vector4(P[3],z0,P[1]-larg/2,P[2])); hoja=Node3D.new(); hoja.position=Vector3(-anc/2+.04,0,z0); cuerpo.add_child(hoja)
		var m:=MeshInstance3D.new(); m.mesh=caja.mesh; m.material_override=caja.material_override; m.layers=3; m.position=-hoja.position; hoja.add_child(m); m.set_instance_shader_parameter("pintura",caja.get_instance_shader_parameter("pintura")); m.set_instance_shader_parameter("puerta",Vector4(-P[3],z0,P[1]-larg/2,P[2]))
		hueco=Node3D.new(); cuerpo.add_child(hueco); var sm:=StandardMaterial3D.new(); sm.albedo_color=Color(.055,.053,.055); sm.roughness=.85; var s:=asiento(); var top: float=P[3]
		for q in[[Vector3(.50,.16,.52),Vector3(s.x,s.y-.10,s.z),0.0],[Vector3(.48,.56,.13),Vector3(s.x,s.y+.24,s.z+.29),.20],[Vector3(.26,.15,.09),Vector3(s.x,minf(s.y+.60,top-.12),s.z+.40),.15],[Vector3(anc-.3,.26,.34),Vector3(0,s.y+.27,z0+.22),0.0],[Vector3(anc-.3,.05,1.9),Vector3(0,.27,s.z-.1),0.0]]:
			var b:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=q[0]; b.mesh=bm; b.material_override=sm; b.position=q[1]; b.rotation.x=q[2]; b.layers=3; hueco.add_child(b)
		var v:=MeshInstance3D.new(); var tm:=TorusMesh.new(); tm.inner_radius=.155; tm.outer_radius=.185; tm.rings=20; tm.ring_segments=8; v.mesh=tm; v.material_override=sm; v.position=Vector3(s.x,s.y+.36,z0+.47); v.rotation.x=1.15; v.layers=3; hueco.add_child(v)
	hoja.rotation.y=-1.15*a
func asiento() -> Vector3: return Vector3(-.38,{compacto=.52,berlina=.50,familiar=.51,todocamino=.68,furgoneta=.78,deportivo=.38}[tipo],PUERTA[tipo][1]-larg/2-.42)
func luces(f: float, fr: float) -> void: caja.set_instance_shader_parameter("luces",Vector4(f,fr,clase,1.0-vida/100.0))
func sonido(n: String, bucle: bool, db: float) -> AudioStreamPlayer3D:
	var a:=AudioStreamPlayer3D.new(); a.stream=Sonido.de(n,bucle); a.volume_db=db; a.unit_size=7; a.max_distance=90; add_child(a); return a
func ocupar(q) -> void:
	conductor=q
	if motor==null: motor=sonido("motor",true,-6); chirrido=sonido("derrape",true,-80)
	motor.play(); chirrido.play()
	if faros.is_empty():
		for x in[-.6,.6]:
			var l:=SpotLight3D.new(); l.position=Vector3(x,.72,-larg/2+.15); l.rotation.x=-.07; l.spot_range=34; l.spot_angle=27; l.light_energy=0; l.light_color=Color(1,.93,.8); l.light_cull_mask=0xFFFFF; add_child(l); faros.append(l)
func vaciar() -> void:
	conductor=null; gas=0; freno=0; dir=0
	if motor: motor.stop(); chirrido.stop()
	for l in faros: l.queue_free()
	faros.clear(); luces(0,0)
func sirena(si: bool) -> void:
	if si and sir==null: sir=sonido("sirena",true,-4); sir.play()
	elif not si and sir: sir.queue_free(); sir=null
	if not si: for m in puente: m.emission_energy_multiplier=0
func parpadeo() -> void:
	var t:=Time.get_ticks_msec()/110
	for i in puente.size(): puente[i].emission_energy_multiplier=9.0 if (t/2+i)%2==0 and t%2==0 else .3
func dano(n: float) -> void:
	vida=maxf(0,vida-n); luces(1.0 if juego.noche>.4 and conductor else 0.0,0)
	if vida<35 and humo==null:
		humo=CPUParticles3D.new(); var q:=QuadMesh.new(); q.size=Vector2(.9,.9); var m:=ShaderMaterial.new(); m.shader=load("res://shaders/humo.gdshader"); q.material=m; humo.mesh=q
		humo.amount=22; humo.lifetime=1.6; humo.direction=Vector3.UP; humo.spread=18; humo.initial_velocity_min=1; humo.initial_velocity_max=2.4; humo.gravity=Vector3(0,.8,0); humo.color=Color(.12,.12,.12,.45); humo.position=Vector3(0,1,-larg/2+.6); add_child(humo)
	if vida<=0 and not quemado: quemado=true; caja.set_instance_shader_parameter("pintura",Color(.02,.02,.02)); juego.explota(self)
## Inclina el coche y apoya cada rueda en el terreno (tráfico: sin rayos)
## Suelo bajo un punto, esté en la calle o encima de un puente
func piso(w: Vector3) -> float:
	var r:=get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(w+Vector3(0,1.2,0),w-Vector3(0,2.5,0),1)); return r.position.y if r else Red.alt3(w)
func postura(dt: float, del:=NAN, det:=NAN) -> void:
	if not is_nan(del): apoya([del,del,det,det],dt,Vector2.ZERO); return
	var hs:=[]
	for i in 4: var w: Vector3=to_global(Vector3(ruedas[i][0].position.x,0,ruedas[i][0].position.z)); hs.append(piso(w))
	apoya(hs,dt,Vector2.ZERO)
func apoya(hs: Array, dt: float, ex: Vector2) -> void:
	suelo_n=(hs[0]+hs[1]+hs[2]+hs[3])/4; var pit: float=((hs[0]+hs[1])-(hs[2]+hs[3]))/2/2.7; var rol: float=((hs[0]+hs[2])-(hs[1]+hs[3]))/2/1.5
	incl=incl.lerp(Vector2(pit+ex.x,rol+ex.y),minf(1,dt*7)); cuerpo.rotation.x=incl.x; cuerpo.rotation.z=incl.y
	for i in 4: ruedas[i][0].position.y=lerpf(ruedas[i][0].position.y,DAT[tipo][2]+clampf(hs[i]-suelo_n,-.45,.45),minf(1,dt*14))
func conducir(dt: float) -> void:
	var d: Array=DAT[tipo]; var mj:=1.14 if has_meta("motor") else 1.0; var vmax: float=d[5]*mj; var ac: float=d[6]*mj*(1.0 if vida>30 else .7)
	if quemado: gas=0;freno=0
	var f:=0.0
	if gas>.02: f+=ac*gas*(1.0-pow(clampf(vel/vmax,0,1),1.6)) if vel>=-.5 else 16.0*gas
	if freno>.02: f-=(19.0 if vel>.5 else 5.0*(1.0-clampf(-vel/9.0,0,1)))*freno
	vel+=f*dt; vel-=signf(vel)*minf(absf(vel),(.5+vel*vel*.0011+(1.4 if gas<.05 else 0.0))*dt)
	if mano: vel=move_toward(vel,0,7.5*dt)
	giro=lerpf(giro,dir,minf(1,dt*(6.0 if absf(vel)<16 else 4.2)))
	var tope:=lerpf(.60,.085,clampf(absf(vel)/40.0,0,1)); var ag:=clampf(absf(vel)/5.0,0,1); var om:=-vel*tan(giro*tope)/2.6*ag
	om=clampf(om,-1.9,1.9)*(1.45 if mano and absf(vel)>5 else 1.0); rotate_y(om*dt)
	var agarre=(2.2 if mano else 9.5)*(1.0-.35*juego.mojado); lat+=om*vel*dt*(1.0 if mano else .55); lat=lerpf(lat,0,minf(1,agarre*dt))
	var fr:=-global_basis.z; var de:=global_basis.x; velocity=fr*vel+de*lat; velocity.y=0
	var va:=velocity; move_and_slide(); global_position.y=lerpf(global_position.y,suelo_n,minf(1,dt*14))
	if get_slide_collision_count()>0:
		var n:=get_slide_collision(0).get_normal(); var imp:=absf(va.dot(n)); var otro=get_slide_collision(0).get_collider()
		if otro is Coche and imp>2: otro.golpeado(va*.55,imp)
		var ve:=va-n*va.dot(n)*1.25; vel=ve.dot(fr); lat=ve.dot(de)*.6
		if imp>4.0: juego.choque(self,imp); dano(imp*imp*.055)
	var p2:=Vector2(global_position.x,global_position.z)
	for s in[-.33,.33]:
		var q=p2+Vector2(fr.x,fr.z)*larg*s; var c:=ciudad.choque_poste(q,anc*.46)
		if c.size() and not fantasma:
			var vv:=Vector3(velocity.x,0,velocity.z); var rm: Array=Ciudad.ROMPE.get(c[2],[])
			if rm.size() and vv.length()>rm[0]:      # lo arranca y sigue
				ciudad.rompe(c[3],vv); vel*=rm[2]; dano(rm[1]*.03+vv.length()*.05); Sonido.suena(juego,"metal",global_position,clampf(vv.length()-14,-14,3))
				if self==juego.coche: juego.tiembla=maxf(juego.tiembla,.18); juego.destrozo(rm[1])
				if c[2]=="hidrante": juego.surtidor(Vector3(c[3][0].x,c[3][6],c[3][0].y))
				continue
			if c[2] in["coche","taxi","patrulla"] and vv.length()>3.2:      # aparcado: pasa a ser un coche de verdad y sale empujado
				var ap:=ciudad.de_poste(c[3])
				if ap.size(): var o: Coche=juego.trafico.de_aparcado(ap); o.golpeado(vv*.55,vv.length()*.8); o.alarma=9.0
			var n=(q-c[0]).normalized(); global_position+=Vector3(n.x,0,n.y)*c[1]; var im=-(velocity.x*n.x+velocity.z*n.y)
			if im>1: vel*=.12 if im>4 else .6; lat*=.3
			if im>4: juego.choque(self,im); dano(im*im*.05)
	var hs:=[]
	var es:=get_world_3d().direct_space_state
	for i in 4:
		var w: Vector3=to_global(Vector3(ruedas[i][0].position.x,0,ruedas[i][0].position.z)); var ry:=PhysicsRayQueryParameters3D.create(w+Vector3(0,1.3,0),w-Vector3(0,2.0,0),1); var r:=es.intersect_ray(ry); var y: float=r.position.y if r and r.normal.y>.6 and r.position.y<global_position.y+.8 else Red.alt3(w)
		hs.append(y)
	apoya(hs,dt,Vector2(clampf(f*.0032,-.05,.04),clampf(om*vel*.0042,-.07,.07)))
	rodar(dt,vel,-giro*.5)
	if motor:
		var mr:=fmod(absf(vel),13.0)/13.0; motor.pitch_scale=lerpf(motor.pitch_scale,.7+mr*1.15+gas*.25,minf(1,dt*9)); motor.volume_db=-9+gas*5
		var ch:=absf(lat)>2.6 or (freno>.7 and vel>9); if ch and not quemado: juego.derrape(self,dt)
		chirrido.volume_db=lerpf(chirrido.volume_db,-10.0 if ch else -70.0,minf(1,dt*12))
	var no: float=1.0 if juego.noche>.35 else 0.0; luces(no,1.0 if freno>.05 and vel>.3 or mano else 0.0)
	for l in faros: l.light_energy=no*4.5
func rodar(dt: float, v: float, g: float) -> void:
	rueda_a=fmod(rueda_a-v/.34*dt,TAU)
	for i in 4:
		ruedas[i][1].rotation.x=rueda_a
		if i<2: ruedas[i][0].rotation.y=g
var empuje:=Vector3.ZERO; var giro_e:=0.0; var alarma:=0.0; var al_t:=0.0
func golpeado(v: Vector3, imp: float) -> void: empuje=v; giro_e=clampf(v.dot(global_basis.x)*.16,-1.6,1.6)*(1.0 if randf()<.5 else -1.0); dano(imp*imp*.04)
func inercia(dt: float) -> bool:
	if empuje.length()<.3: return false
	rotate_y(giro_e*dt); giro_e=lerpf(giro_e,0,minf(1,dt*2.2)); velocity=empuje; velocity.y=0; var va:=empuje; move_and_slide(); global_position.y=piso(global_position)
	if get_slide_collision_count()>0:
		var n:=get_slide_collision(0).get_normal(); var o=get_slide_collision(0).get_collider(); empuje=va.bounce(n)*.35
		if o is Coche and va.length()>3 and o!=juego.coche: o.golpeado(va*.5,va.length()*.5)
	for s in[-.33,.33]:
		var q: Vector2=Vector2(global_position.x,global_position.z)-Vector2(global_basis.z.x,global_basis.z.z)*larg*s; var c:=ciudad.choque_poste(q,anc*.44)
		if c.size():
			var n: Vector2=(q-Vector2(c[0])).normalized(); global_position+=Vector3(n.x,0,n.y)*c[1]; var n3:=Vector3(n.x,0,n.y)
			if empuje.dot(n3)<0: empuje=empuje.bounce(n3)*.3
	postura(dt); empuje=empuje.lerp(Vector3.ZERO,minf(1,dt*2.4)); return true

## Alarma de un aparcado al que han dado un golpe
func pita(dt: float) -> void:
	if alarma<=0: return
	alarma-=dt; al_t-=dt
	if al_t<=0: al_t=.75; Sonido.suena(juego,"claxon",global_position,-9,1.25)
	luces(1.0 if fmod(alarma,.75)<.38 and alarma>0 else 0.0,0)
func arregla() -> void:
	vida=100; if humo: humo.queue_free(); humo=null
	luces(0,0)
func pinta(c: Color) -> void: color=c; caja.set_instance_shader_parameter("pintura",c)
