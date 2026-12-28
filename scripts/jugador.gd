class_name Jugador extends CharacterBody3D
var juego; var cuerpo: Humano; var coche: Coche=null; var vida:=100.0; var arma:=false; var enfria:=0.0; var paso:=0.0; var v:=0.0
func crear(j) -> Jugador:
	juego=j; collision_layer=2; collision_mask=1|4; floor_max_angle=deg_to_rad(65); floor_snap_length=.35
	var s:=CollisionShape3D.new(); var c:=CapsuleShape3D.new(); c.radius=.3; c.height=1.78; s.shape=c; s.position.y=.9; add_child(s)
	cuerpo=Humano.new().crear("jugador"); add_child(cuerpo); cuerpo.armar(); cuerpo.color(Color(.30,.33,.30),Color(.17,.24,.40),Color(.78,.55,.43),Color(.13,.08,.05)); return self
func andar(dt: float) -> void:
	enfria=maxf(0,enfria-dt); var e: Dictionary=juego.ent
	var m: Vector2=e.mov; var yaw: float=juego.cam_y; var d:=Vector3(m.x,0,m.y).rotated(Vector3.UP,yaw); var ap: bool=arma and e.apunta
	var vm:=(6.9 if e.corre else 3.6)*(.5 if ap else 1.0); var h:=Vector3(velocity.x,0,velocity.z).lerp(d*vm,minf(1,dt*(10.0 if is_on_floor() else 2.5)))
	velocity.x=h.x; velocity.z=h.z; velocity.y-=18*dt
	if is_on_floor():
		velocity.y=-1.0
		if e.salta: velocity.y=6.3; cuerpo.aire=1
		else: cuerpo.aire=0
	move_and_slide()
	if global_position.y<Red.alt3(global_position)-1.5: global_position.y=Red.alt3(global_position)+1.0
	var c: Array=juego.ciudad.choque_poste(Vector2(global_position.x,global_position.z),.28)
	if c.size() and global_position.y<Red.alt3(global_position)+1.0: var n: Vector2=(Vector2(global_position.x,global_position.z)-c[0]).normalized(); global_position+=Vector3(n.x,0,n.y)*c[1]
	v=Vector2(velocity.x,velocity.z).length()
	if ap: cuerpo.rotation.y=lerp_angle(cuerpo.rotation.y,yaw,minf(1,dt*16))
	elif m.length()>.1: cuerpo.rotation.y=lerp_angle(cuerpo.rotation.y,atan2(-d.x,-d.z),minf(1,dt*11))
	cuerpo.apunta=lerpf(cuerpo.apunta,1.0 if ap or (arma and enfria>0) else 0.0,minf(1,dt*12)); cuerpo.arma.visible=arma; cuerpo.animar(dt,v)
	if is_on_floor() and v>.5:
		paso+=dt*(1.3+v*.38)
		if paso>1: paso=0; Sonido.suena(juego,"paso",global_position,-12)
	if e.ataca and enfria<=0:
		if arma: cuerpo.rotation.y=yaw; enfria=.24; juego.disparo()
		else: enfria=.5; cuerpo.golpe=1; juego.punetazo()
