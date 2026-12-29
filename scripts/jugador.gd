class_name Jugador extends CharacterBody3D
var juego; var cuerpo: Humano; var coche: Coche=null; var vida:=100.0; var arma:=false; var enfria:=0.0; var paso:=0.0; var v:=0.0; var caida:=0.0; var trepa_t:=0.0; var tr_a: Vector3; var tr_b: Vector3; var salto_p:=false
func crear(j) -> Jugador:
	juego=j; collision_layer=2; collision_mask=1|4; floor_max_angle=deg_to_rad(65); floor_snap_length=.35
	var s:=CollisionShape3D.new(); var c:=CapsuleShape3D.new(); c.radius=.3; c.height=1.78; s.shape=c; s.position.y=.9; add_child(s)
	cuerpo=Humano.new().crear("jugador"); add_child(cuerpo); cuerpo.armar(); cuerpo.color(Color(.30,.33,.30),Color(.17,.24,.40),Color(.78,.55,.43),Color(.13,.08,.05)); return self
## Valla, muro bajo o bordillo alto delante: se encarama en vez de saltar contra él
func trepar(f: Vector3) -> bool:
	var o:=global_position; var r: Dictionary=juego.rayo(o+Vector3(0,.55,0),o+Vector3(0,.55,0)+f*.95)
	if not r: return false
	var h: Vector3=r.position+f*.28; var a: Dictionary=juego.rayo(Vector3(h.x,o.y+2.1,h.z),Vector3(h.x,o.y+.35,h.z))
	if not a: a=juego.rayo(r.position+f*.03+Vector3(0,1.7,0),r.position+f*.03)
	if not a: return false
	var y: float=a.position.y-o.y; if y<.45 or y>1.65 or juego.rayo(o+Vector3(0,1.9,0),o+Vector3(0,1.9,0)+f*.9): return false
	tr_a=o; tr_b=Vector3(h.x,a.position.y+.03,h.z)+f*.12; trepa_t=.62; velocity=Vector3.ZERO; cuerpo.entero("trepa"); return true
func andar(dt: float) -> void:
	enfria=maxf(0,enfria-dt); var e: Dictionary=juego.ent
	if trepa_t>0:
		trepa_t-=dt; var k:=1.0-clampf(trepa_t/.62,0,1); global_position=Vector3(lerpf(tr_a.x,tr_b.x,smoothstep(.35,1,k)),lerpf(tr_a.y,tr_b.y,smoothstep(0,.72,k)),lerpf(tr_a.z,tr_b.z,smoothstep(.35,1,k))); cuerpo.animar(dt,0)
		if trepa_t<=0: cuerpo.entero(""); velocity=(tr_b-tr_a)*Vector3(2,0,2)
		return
	var m: Vector2=e.mov; var yaw: float=juego.cam_y; var d:=Vector3(m.x,0,m.y).rotated(Vector3.UP,yaw); var ap: bool=arma and e.apunta
	var vm:=(6.9 if e.corre else 3.6)*(.5 if ap else 1.0); var h:=Vector3(velocity.x,0,velocity.z).lerp(d*vm,minf(1,dt*(10.0 if is_on_floor() else 2.5)))
	velocity.x=h.x; velocity.z=h.z; velocity.y-=18*dt; var nuevo: bool=e.salta and not salto_p; salto_p=e.salta
	if is_on_floor():
		if caida<-11.5: juego.hiere((-caida-11.5)*7.0,false); Sonido.suena(juego,"golpe",global_position)
		velocity.y=-1.0; caida=0
		if nuevo:
			var f:=d.normalized() if d.length()>.2 else -cuerpo.global_basis.z
			if trepar(f): cuerpo.rotation.y=atan2(-f.x,-f.z); return
			velocity.y=6.3; cuerpo.aire=1
		else: cuerpo.aire=0
	else: caida=minf(caida,velocity.y)
	if velocity.y<-5: cuerpo.aire=1
	move_and_slide()
	if global_position.y<Red.alt3(global_position)-1.5: global_position.y=Red.alt3(global_position)+1.0; caida=0
	for i in 2:
		var c: Array=juego.ciudad.choque_poste(Vector2(global_position.x,global_position.z),.28)
		if c.size() and global_position.y<c[3][6]+c[3][5]*.92: var n: Vector2=(Vector2(global_position.x,global_position.z)-c[0]).normalized(); global_position+=Vector3(n.x,0,n.y)*c[1]
	v=Vector2(velocity.x,velocity.z).length()
	if ap: cuerpo.rotation.y=lerp_angle(cuerpo.rotation.y,yaw,minf(1,dt*16))
	elif m.length()>.1: cuerpo.rotation.y=lerp_angle(cuerpo.rotation.y,atan2(-d.x,-d.z),minf(1,dt*11))
	cuerpo.apunta=lerpf(cuerpo.apunta,1.0 if ap or (arma and enfria>0) else 0.0,minf(1,dt*12)); cuerpo.arma.visible=juego.mano!="puno"; cuerpo.animar(dt,v)
	if is_on_floor() and v>.5:
		paso+=dt*(1.3+v*.38)
		if paso>1: paso=0; Sonido.suena(juego,"paso",global_position,-12)
	if e.ataca and enfria<=0:
		var A: Dictionary=juego.ARMAS[juego.mano]
		if arma:
			if juego.disparo(): enfria=A.cad
			if not ap: cuerpo.rotation.y=yaw
		else: enfria=A.cad; cuerpo.golpe=1; juego.punetazo()
