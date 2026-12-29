extends Node
var juego; var modo:=""; var t:=0.0; var n:=0
var oculta:=false
func foto(nom: String) -> void:
	if DisplayServer.get_name()=="headless": return
	juego.hud.visible=true; RenderingServer.render_loop_enabled=true   # solo se dibuja lo que se guarda
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/fotos/%s.jpg"%nom,.9); print("foto ",nom," fps ",Engine.get_frames_per_second()," tris ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," llamadas ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); RenderingServer.render_loop_enabled=false; juego.hud.visible=not oculta
func espera(s: float) -> void: await get_tree().create_timer(s).timeout
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("/tmp/fotos")
	RenderingServer.render_loop_enabled=false
	if OS.has_environment("SOLO"): juego.jug.global_position=juego.acera(juego.SITIOS[int(OS.get_environment("SOLO"))])
	while not juego.listo: await get_tree().process_frame
	print("LISTO en ",Time.get_ticks_msec()/1000.0)
	if modo=="fotos": await fotos()
	elif modo=="tactil": await tactil(); await tactil_coche(); await tactil_mapa()
	elif modo=="plaza": await plaza()
	elif modo=="vistas": await vistas()
	elif modo=="pantalla": await pantalla()
	elif modo=="sube": await sube()
	elif modo=="audita": await audita()
	elif modo=="mecanicas": await mecanicas()
	elif modo=="mide": await mide()
	elif modo=="historia": await historia()
	elif modo=="gente": await vecinos()
	elif modo=="puente": await puente()
	elif modo=="menu": juego.hud.menu=true; juego.pausa(true); juego.hud.queue_redraw(); await foto("menu"); juego.opcion("estre"); await espera(.3); juego.hud.queue_redraw(); await foto("menu2")
	elif modo=="apunta": await apunta()
	elif modo=="patrulla": await patrulla()
	else: await juega()
	get_tree().quit()
func vista(nom: String, p: Vector3, y: float, x: float, h: float, moj:=0.0) -> void:
	juego.hora=h; juego.moj_q=moj; juego.mojado=moj; juego.reflejos(); if Vector2(juego.foco().x-p.x,juego.foco().z-p.z).length()>60:
		juego.viaja(p); while not juego.listo: await get_tree().process_frame
	juego.cam_y=y; juego.cam_x=x; juego.cielo_t=0; for i in 9: await get_tree().process_frame
	await foto(nom)
func fotos() -> void:
	if OS.has_environment("SOLO"): await vista("x",juego.SITIOS[int(OS.get_environment("SOLO"))],float(OS.get_environment("GY")),-.06,float(OS.get_environment("HH")),float(OS.get_environment("MJ"))); return
	await vista("1_metro_dia",Vector3(8,1,14),2.4,-.1,12)
	await vista("2_metro_tarde",Vector3(8,1,14),.4,-.08,19.6)
	await vista("3_metro_noche",Vector3(8,1,14),2.4,-.1,23,1.0)
	await vista("4_eugenia",juego.SITIOS[1],1.2,-.06,10)
	await vista("5_ensanche",juego.SITIOS[2],-.6,-.06,17)
	juego.hud.mapa=true; juego.hud.mc=Vector2(700,400); juego.hud.mz=.11; await get_tree().process_frame; await get_tree().process_frame; await foto("6_mapa")
func juega() -> void:
	var j: Vector3=juego.foco(); juego.guion={mov=Vector2(0,-1),corre=true}; await espera(4); print("ANDADO ",j.distance_to(juego.foco())," y ",juego.foco().y); await foto("j1")
	juego.guion={}; print("trafico ",juego.trafico.autos.size()," gente ",juego.gente.lista.size())
	await espera(1)
	var a: Array=juego.ciudad.aparcado(juego.foco(),200); if a.size(): juego.jug.global_position=a[3].origin+Vector3(0,.5,0)+a[3].basis.x*1.7
	await espera(.4); juego.subir_bajar(); await espera(6); print("EN COCHE ",juego.en_coche()); await espera(.3); await foto("j2")
	if juego.en_coche():
		var e: Array=juego.red.cerca(Vector2(juego.foco().x,juego.foco().z),2); var q: Array=juego.red.en(e[0],1,e[1],0); juego.coche.global_position=Vector3(q[0].x,Red.alt(q[0].x,q[0].y)+.3,q[0].y); juego.coche.rotation.y=atan2(-q[1].x,-q[1].y)
		j=juego.foco(); juego.guion={gas=1.0}; await espera(3); print("KMH ",juego.coche.vel*3.6," recorrido ",j.distance_to(juego.foco())," vida ",juego.coche.vida); await foto("j3"); juego.guion={gas=.6,dir=.7}; await espera(3); print("giro vel ",juego.coche.vel," vida ",juego.coche.vida); juego.guion={freno=1.0}; await espera(3); juego.guion={}
		juego.subir_bajar(true)
	await espera(.5); juego.delito(4); juego.jug.arma=true; juego.guion={apunta=true}; juego.hora=21.5
	for i in 6: await espera(2); juego.jug.vida=100; print("estrellas ",juego.estrellas," patrullas ",juego.trafico.autos.filter(func(x): return x.pol).map(func(x): return int(x.c.global_position.distance_to(juego.foco())))," agentes ",juego.gente.lista.filter(func(x): return x.poli).size())
	await foto("j4"); juego.disparo(); await get_tree().process_frame; await foto("j5"); juego.jug.vida=5; juego.hiere(10); await espera(3); print("REVIVE ",juego.jug.vida," listo ",juego.listo)
	var q0:=0; for x in juego.trafico.autos: if x.v>1: q0+=1
	print("en marcha ",q0,"/",juego.trafico.autos.size())
func patrulla() -> void:
	juego.delito(4); juego.jug.arma=false
	for i in 14:
		await espera(1); juego.jug.vida=100
		for x in juego.trafico.autos: if x.pol: print(i," d=",int(x.c.global_position.distance_to(juego.foco()))," v=%.1f gas=%.1f freno=%.1f dir=%.1f par=%.1f mz=%.1f ruta=%d ir=%d"%[x.c.vel,x.c.gas,x.c.freno,x.c.dir,x.par,x.mz,x.ruta.size(),x.ir],x.c.get_slide_collision_count()); break
func apunta() -> void:
	juego.hora=12; juego.jug.arma=true; juego.guion={apunta=true}; juego.cam_y=.4; juego.cam_x=-.05; await espera(1.5); await foto("a1")
	juego.jug.cuerpo.rotation.y=juego.cam_y; juego.guion={}; juego.jug.arma=false; var a: Array=juego.ciudad.aparcado(juego.foco(),200); juego.jug.global_position=a[3].origin+Vector3(0,.5,0)+a[3].basis.x*1.7; await espera(.3); juego.subir_bajar(); juego.guion={gas=1.0}; await espera(.8); await foto("a2")
	juego.hud.mapa=true; juego.hud.mc=Vector2(700,400); juego.hud.mz=.11; juego.destino(Vector2(1700,1500)); await foto("a3"); juego.hud.mapa=false; juego.hud.menu=true; await foto("a4")
func dedo(i: int, p: Vector2, si: bool) -> void:
	var e:=InputEventScreenTouch.new(); e.index=i; e.position=get_viewport().get_screen_transform()*p; e.pressed=si; Input.parse_input_event(e)
func arrastra(i: int, a: Vector2, b: Vector2) -> void:
	var t:=get_viewport().get_screen_transform(); var e:=InputEventScreenDrag.new(); e.index=i; e.position=t*b; e.relative=t.basis_xform(b-a); Input.parse_input_event(e)
func tactil() -> void:
	var s: Vector2=juego.hud.size; print("hud ",s," ventana ",DisplayServer.window_get_size()," mandos ",Input.get_connected_joypads())
	var p0: Vector3=juego.foco(); var y0: float=juego.cam_y; var a:=Vector2(130,s.y-110)
	dedo(0,a,true); await espera(.1); arrastra(0,a,a+Vector2(0,-60)); await espera(1.5)
	print("palo ",juego.hud.palo," dedos ",juego.hud.dedos," mov ",juego.ent.mov," anda ",p0.distance_to(juego.foco()))
	var c:=Vector2(s.x*.6,s.y*.4); dedo(1,c,true); await espera(.1); arrastra(1,c,c+Vector2(80,0)); await espera(.2)
	print("camara ",y0," -> ",juego.cam_y," dedos ",juego.hud.dedos); p0=juego.foco(); await espera(.8); print("a la vez anda ",p0.distance_to(juego.foco()))
	dedo(1,c,false); dedo(0,a,false); await espera(.6); p0=juego.foco(); await espera(.5); print("suelta ",juego.hud.palo," quieto ",p0.distance_to(juego.foco()))
	juego.hud.botones(); var b: Vector2=juego.hud.bot.arma[0]; dedo(2,b,true); await espera(.1); dedo(2,b,false); await espera(.1); print("arma ",juego.jug.arma)
	b=juego.hud.bot.pausa[0]; dedo(2,b,true); await espera(.1); dedo(2,b,false); await espera(.2); print("menu ",juego.hud.menu," pausado ",get_tree().paused)
	b=juego.hud.ops[0][0].get_center() if juego.hud.ops.size() else Vector2(s.x*.5-205,123); dedo(2,b,true); await espera(.1); dedo(2,b,false); await espera(.2); print("menu cerrado ",not juego.hud.menu)
func tactil_coche() -> void:
	var W: Vector3=juego.trama.siguiente().w; juego.jug.global_position=W+Vector3(.7,.3,0); await espera(.6); juego.hud.botones(); var z: Array=juego.hud.bot.get("accion",[]); print("arma accion ",z.size()>0)
	if z.size(): dedo(6,z[0],true); await espera(.1); dedo(6,z[0],false); await espera(.5); print("arma mision ",juego.trama.act.get("t","no")); juego.hud.queue_redraw(); await foto("j9"); juego.trama.pierde("prueba")
	var a: Array=juego.ciudad.aparcado(juego.foco(),200); juego.jug.global_position=a[3].origin+Vector3(0,.5,0)+a[3].basis.x*1.7; await espera(.6)
	juego.hud.botones(); var b: Vector2=juego.hud.bot.coche[0]; dedo(3,b,true); await espera(.1); dedo(3,b,false); await espera(7); print("sube ",juego.en_coche()); juego.hud.botones()
	var e: Array=juego.red.cerca(Vector2(juego.foco().x,juego.foco().z),2); var q: Array=juego.red.en(e[0],1,e[1],0); juego.coche.global_position=Vector3(q[0].x,0,q[0].y); juego.coche.rotation.y=atan2(-q[1].x,-q[1].y)
	var p: Vector3=juego.foco(); b=juego.hud.bot.gas[0]; dedo(3,b,true); await espera(1.5); var o:=Vector2(130,juego.hud.size.y-110); dedo(4,o,true); await espera(.05); arrastra(4,o,o+Vector2(50,0)); await espera(.4); print("gas ",juego.ent.gas," dir ",juego.ent.dir," recorre ",p.distance_to(juego.foco())); dedo(3,b,false); dedo(4,o,false); await espera(.2); print("suelta gas ",juego.ent.gas," dir ",juego.ent.dir)
func tactil_mapa() -> void:
	juego.hud.botones(); var b: Vector2=juego.hud.bot.mapa[0]; dedo(5,b,true); await espera(.1); dedo(5,b,false); await espera(.1); var m: Vector2=juego.hud.mc; var c: Vector2=juego.hud.size*.5
	dedo(5,c,true); await espera(.05); arrastra(5,c,c+Vector2(90,30)); await espera(.1); dedo(5,c+Vector2(90,30),false); await espera(.1); print("mapa ",juego.hud.mapa," movido ",m.distance_to(juego.hud.mc)," sin destino ",juego.meta==Vector2.INF)
	dedo(5,c,true); await espera(.05); dedo(5,c,false); await espera(.1); print("destino puesto ",juego.meta!=Vector2.INF," ruta ",juego.camino.size()); b=Vector2(juego.hud.size.x-46,40); dedo(5,b,true); await espera(.05); dedo(5,b,false); await espera(.1); print("mapa cerrado ",not juego.hud.mapa)
func plaza() -> void:
	var L:=[["p1",Vector3(8,1,14),2.4,-.02,12.0,0.0],["p2",Vector3(8,1,14),-.8,.02,17.5,0.0],["p3",Vector3(8,1,14),.4,0.0,11.0,0.0],["p4",Vector3(60,1,60),1.2,.05,13.0,0.0],["p5",Vector3(8,1,14),2.4,0.0,22.5,1.0]]
	for v in L:
		juego.jug.global_position=juego.acera(v[1])+Vector3(0,.4,0); await espera(.6); await vista(v[0],juego.foco(),v[2],v[3],v[4],v[5])
	juego.set_process(false); juego.hora=11.0; juego.moj_q=0; juego.mojado=0; juego.luz(); juego.hud.visible=false; juego.jug.visible=false
	for v in[["q0",Vector3(2,3.5,8),Vector3(38,5,-12)],["q1",Vector3(2,3.5,8),Vector3(38,5,-12)],["q2",Vector3(1100,45,-600),Vector3(1100,0,-480)],["q3",Vector3(1000,40,-420),Vector3(1100,0,-500)],["q4",Vector3(1800,45,1620),Vector3(1900,0,1720)],["q5",Vector3(-130,3,40),Vector3(-100,5,90)],["q6",Vector3(70,3,-60),Vector3(110,6,-20)]]:
		juego.cam.global_position=v[1]+Vector3(0,Red.alt3(v[1]),0); juego.cam.look_at(v[2]+Vector3(0,Red.alt3(v[2]),0)); await foto(v[0])
	juego.hud.visible=true; juego.jug.visible=true
	juego.set_process(false); juego.hora=12; juego.moj_q=0; juego.mojado=0; juego.luz(); juego.cam.global_position=Vector3(8,70,110); juego.cam.look_at(Vector3(8,0,0)); await foto("p6")
func vistas() -> void:       # VIS="nombre:x,alto,z:x,alto,z;..."
	await espera(.5); juego.set_process(false); juego.hora=float(OS.get_environment("HORA")) if OS.has_environment("HORA") else 11.0; juego.moj_q=0; juego.mojado=0; juego.luz(); juego.hud.visible=false; juego.jug.visible=false
	for t in OS.get_environment("VIS").split(";"):
		var q:=t.split(":"); var a:=q[1].split_floats(","); var b:=q[2].split_floats(","); var p:=Vector3(a[0],a[1],a[2]); var o:=Vector3(b[0],b[1],b[2])
		var t0:=Time.get_ticks_msec(); var i:=0; juego.jug.set_physics_process(false); juego.jug.global_position=Vector3(p.x,Red.alt3(p)+1,p.z)
		while Time.get_ticks_msec()-t0<40000:
			i+=1; juego.ciudad.actualizar(p); await espera(.02)
			if i>4 and juego.ciudad.pend.is_empty() and juego.ciudad.lista(p):
				var f:=true
				for k in juego.ciudad.zonas: if juego.ciudad.zonas[k]!=null and juego.ciudad.zonas[k].pide: f=false
				if f: break
		var nn:=0
		for k in juego.ciudad.zonas: if juego.ciudad.zonas[k]!=null: nn+=1
		pass
		juego.cam.global_position=p+Vector3(0,Red.alt3(p),0); juego.cam.look_at(o+Vector3(0,Red.alt3(o),0)); juego.luz(); await foto(q[0])
func puente() -> void:       # conducir por encima de una calzada elevada y ver el tráfico subir
	var red: Red=juego.red; var mej:=-1; var alto:=0.0
	for i in red.ar.size():
		if red.ar[i].size()<13 or red.lon[i]<110 or red.ar[i][3]==0: continue
		var ok:=true; var m:=99.0
		for k in red.ar[i][12].size():
			var y=red.ar[i][12][k]
			if y==null: ok=false; break
			m=minf(m,y-Red.alt(red.pts[i][k].x,red.pts[i][k].y))
		if ok and m>alto: alto=m; mej=i
	print("PUENTE arista ",mej," altura minima ",alto," largo ",red.lon[mej])
	var q:=red.en(mej,1,6,0); var y0:=red.cota(mej,1,6,q[0]); juego.jug.global_position=Vector3(q[0].x,y0+.6,q[0].y); juego.jug.set_physics_process(false); juego.listo=false
	for i in 1500: 
		await espera(.02); juego.jug.global_position=Vector3(q[0].x,y0+.6,q[0].y)
		if juego.listo: break
	juego.jug.global_position=Vector3(q[0].x,y0+.6,q[0].y); juego.jug.set_physics_process(true); await espera(.8); print("a pie sobre el puente: ",snappedf(juego.jug.global_position.y-y0,.01))
	var c: Coche=juego.trafico.nuevo("berlina",Color.RED,0); juego.trafico.sueltos.append(c); c.global_position=Vector3(q[0].x,y0,q[0].y); c.rotation.y=atan2(-q[1].x,-q[1].y); c.suelo_n=y0; juego.jug.global_position=c.global_position+c.global_basis.x*1.6+Vector3(0,.6,0); await espera(.3); juego.subir_bajar(); await espera(.6); print("en coche ",juego.en_coche())
	juego.hud.botones(); dedo(3,juego.hud.bot.gas[0],true)
	var peor:=0.0
	for i in 60:
		var r: Array=red.cerca(Vector2(juego.foco().x,juego.foco().z),1); if r[0]!=mej: break
		var o:=red.en(mej,1,r[1]+9,0); var f:=Vector2(-c.global_basis.z.x,-c.global_basis.z.z); var yo:=Vector2(c.global_position.x,c.global_position.z); c.rotation.y+=clampf(wrapf(atan2(-(o[0]-yo).x,-(o[0]-yo).y)-c.rotation.y,-PI,PI),-.12,.12)
		await espera(.1); peor=maxf(peor,absf(c.global_position.y-red.cota(mej,1,r[1],yo)))
	dedo(3,juego.hud.bot.gas[0],false); print("diferencia maxima con el tablero ",snappedf(peor,.01)," vel ",snappedf(c.vel*3.6,.1)); var arr:=0; var n:=0
	for a in juego.trafico.autos:
		if red.ar[a.a].size()>12: n+=1; var yy:=red.cota(a.a,a.s,a.d,Vector2(a.c.global_position.x,a.c.global_position.z)); if absf(a.c.global_position.y-yy)<.6: arr+=1
	print("trafico en calzadas elevadas ",n," bien apoyado ",arr)
	juego.poli_on=true; juego.delito(4); var e1: float=juego.estrellas; juego.opcion("poli"); var e2: float=juego.estrellas; juego.delito(6); print("policia: con ",e1," al quitarla ",e2," tras delinquir ",juego.estrellas); juego.opcion("poli")

func pantalla() -> void:       # marcador, coche, GPS, mapa, menú y carga
	juego.hora=14.5; await espera(1); juego.jug.arma=true; juego.dinero=42850; juego.poli_on=true; juego.estrellas=0; await espera(2); await foto("h0")
	var c=juego.trafico.nuevo(OS.get_environment("CO") if OS.has_environment("CO") else "berlina",Color(.85,.28,.03),0); var a: int=juego.red.cerca(Vector2(juego.foco().x,juego.foco().z),1)[0]; var v: PackedVector2Array=juego.red.pts[a]; var d:=(v[1]-v[0]).normalized(); c.global_position=Vector3(v[0].x,.2+Red.alt(v[0].x,v[0].y),v[0].y); c.rotation.y=atan2(-d.x,-d.y); juego.trafico.sueltos.append(c); juego.jug.global_position=c.global_position+Vector3(1.5,.5,0); await espera(.5); juego.coche=null; juego.jug.visible=false; juego.coche=c; juego.jug.coche=c; c.ocupar(juego.jug); juego.cam_y=c.rotation.y+.5; juego.estrellas=3; juego.calor=4; juego.destino(Vector2(594,53),"Comisaría de Vallecas"); juego.estrellas=3; juego.guion={gas=1.0,dir=.5,mano=true}; await espera(2.2); await foto("h1"); juego.guion={}
	juego.estrellas=0; juego.hud.gps=true; await espera(.3); await foto("h2"); juego.hud.gps=false; juego.hud.mapa=true; juego.hud.mc=Vector2(200,200); juego.hud.mz=.5; await espera(.3); await foto("h3"); juego.hud.mapa=false; juego.hud.menu=true; juego.pausa(true); await foto("h4"); juego.hud.menu=false; juego.pausa(false); juego.listo=false; juego.carga=.6; juego.hud.queue_redraw(); await foto("h5"); juego.listo=true

func vecinos() -> void:       # posturas y golpes de la gente en la plaza
	juego.hora=15; await espera(1); var G=juego.gente; var f: Vector3=juego.foco(); var P:=["telefono","cruzado","habla","anda","corre","muere","apunta"]
	for i in 7:
		var n=G.toma("policia" if i==6 else ["hombre","mujer","mayor","mujer_verano","hombre_verano","hombre"][i]); n.azar(); var w:=f+Vector3(-4.5+i*1.5,0,-6); w.y=Red.alt(w.x,w.z)+.14; n.global_position=w; n.rotation.y=PI+.4
		if i==6: n.armar(); n.arma.visible=true
		if i<3: n.postura=P[i]
		for k in 40: n.animar(.03,1.3 if i==3 else (5.5 if i==4 else 0.0))
		if i==5: n.entero("muere"); n.animar(2.4,0)
		if i==6: n.apunta=1; n.animar(.03,0)
	juego.cam_y=0; juego.cam_x=-.08; await espera(.6); await foto("g0")
	juego.guion={mov=Vector2(0,-1),corre=true}; await espera(1.5); await foto("g1"); juego.guion={}

func sube() -> void:       # secuencia de entrar y salir, fotograma a fotograma
	juego.hora=15; await espera(1); var t: String=OS.get_environment("CO") if OS.has_environment("CO") else "berlina"; var c=juego.trafico.nuevo(t,Color(.75,.2,.05),0); var f: Vector3=juego.foco()+Vector3(0,0,-5); f.y=Red.alt(f.x,f.z)+.14; c.global_position=f
	if not OS.has_environment("ROBA"): juego.trafico.sueltos.append(c)
	juego.jug.global_position=f+Vector3(-2.2,.2,2.6); juego.cam_y=-1.9; juego.cam_x=-.12; await espera(.5); juego.subir_bajar(); juego.set_physics_process(false); var n:=0
	for i in 260:
		if juego.acto.is_empty(): break
		juego.paso_acto(1.0/60)
		if i%2==0: await get_tree().physics_frame
		if not juego.acto.get("anda",false) and juego.acto.size() and int(juego.acto.t*60)%24==12 and n<6: await foto("s%d"%n); n+=1
	print("DENTRO ",juego.en_coche()); juego.subir_bajar(); n=0
	for i in 200:
		if juego.acto.is_empty(): break
		juego.paso_acto(1.0/60)
		if int(juego.acto.get("t",0)*60)%36==18 and n<4: await foto("t%d"%n); n+=1
	print("FUERA ",not juego.en_coche()," y ",juego.jug.global_position.y-Red.alt3(juego.jug.global_position)); juego.set_physics_process(true)

## Mide sin dibujar: dónde están vecinos y coches y si algo se atraviesa
func audita() -> void:
	Engine.time_scale=1.0; var L:=[["Plaza",Vector3(8,1,14)],["Mercado",Vector3(-240,1,90)],["Comisaria",Vector3(570,1,60)],["Eugenia",Vector3(1020,1,-500)],["Ensanche",Vector3(1960,1,1790)],["Congosto",Vector3(220,1,760)]]
	for l in L:
		juego.viaja(l[1]); while not juego.listo: await get_tree().physics_frame
		var es=juego.get_world_3d().direct_space_state; var m:={gente=0,edif=0,calz=0,solap=0,poste=0,flota=0,autos=0,csol=0,cedif=0,capar=0,parados=0,quietos=0}; var pr:={}; var salto:=0; var qu:={}
		for s in 1800:
			await get_tree().physics_frame
			for a in juego.trafico.autos:
				var id=a.c.get_instance_id(); var w: Vector3=a.c.global_position
				if pr.has(id) and pr[id].distance_to(w)>1.6 and w.x<9000: salto+=1
				if pr.has(id) and pr[id].distance_to(w)<.003: qu[id]=qu.get(id,0)+1
				pr[id]=w
			if s%60!=0 or s<240: continue
			var N: Array=juego.gente.lista
			for i in N.size():
				var p: Dictionary=N[i]; if not p.vivo or p.cae>0: continue
				var w: Vector3=p.n.global_position; if w.distance_to(juego.foco())>90: continue
				m.gente+=1; var r=es.intersect_ray(PhysicsRayQueryParameters3D.create(w+Vector3(0,40,0),w+Vector3(0,.6,0),1)); if r and r.position.y>w.y+2.3: m.edif+=1
				var c=juego.red.cerca(Vector2(w.x,w.z),1); if c[0]>=0 and juego.red.ar[c[0]][10]<5 and c[3]<juego.red.ar[c[0]][7]*.5-.3 and p.cruce==0: m.calz+=1
				var g=es.intersect_ray(PhysicsRayQueryParameters3D.create(w+Vector3(0,1,0),w-Vector3(0,2,0),1)); if g and absf(g.position.y-w.y)>.22: m.flota+=1
				if juego.ciudad.choque_poste(Vector2(w.x,w.z),.1).size(): m.poste+=1
				if p.para>0: m.quietos+=1
				for k in range(i+1,N.size()): if N[k].vivo and N[k].n.global_position.distance_to(w)<.45: m.solap+=1
			var A: Array=juego.trafico.autos
			for i in A.size():
				var w: Vector3=A[i].c.global_position; if w.distance_to(juego.foco())>150: continue
				m.autos+=1; var fr: Vector3=-A[i].c.global_basis.z
				for k in range(i+1,A.size()): if A[k].c.global_position.distance_to(w)<3.2: m.csol+=1; if m.csol%5==1: print("BIEN csol ",w," v ",A[i].v," ",A[k].v," a ",A[i].a," ",A[k].a," s ",A[i].s," ",A[k].s," d ",A[i].d," ",A[k].d," lon ",juego.red.lon[A[i].a]," ",juego.red.lon[A[k].a]," par ",A[i].par," ",A[k].par," sal ",A[i].sal," ",A[k].sal)
				var r=es.intersect_ray(PhysicsRayQueryParameters3D.create(w+Vector3(0,30,0),w+Vector3(0,1.9,0),1)); if r and r.position.y>w.y+2.5:
					m.cedif+=1; if m.cedif%8==1: print("BIEN cedif ",w," v ",A[i].v," a ",A[i].a," tipo ",juego.red.ar[A[i].a]," d ",A[i].d," par ",A[i].par," alto ",r.position.y-w.y)
				for q in[-1.5,0,1.5]: if juego.ciudad.choque_poste(Vector2(w.x+fr.x*q,w.z+fr.z*q),.75).size(): m.capar+=1; break
		var at:=0; for q in qu: if qu[q]>1200: at+=1
		print("AUDITA ",l[0]," ",m," saltos ",salto," atascados>20s ",at)

func ok(n: String, b: bool, x="") -> void: print("BIEN " if b else "MAL ",n,"  ",x)
func listo() -> void:
	await get_tree().physics_frame
	while not juego.listo: await get_tree().physics_frame
func a_sitio(k: String) -> bool:
	for q in juego.trama.puntos: if q.k==k: juego.viaja(q.p); await listo(); juego.jug.global_position=q.p+Vector3(0,.3,0); await espera(.6); return true
	return false
func mecanicas() -> void:
	oculta=true; juego.hud.visible=false; var J=juego; var g=J.gente; J.hora=12.0
	# armas
	for a in J.ORDEN: J.tengo[a]=true; if J.ARMAS[a].has("carg"): J.muni[a]=200; J.en_carg[a]=J.ARMAS[a].carg
	for a in J.ORDEN:
		J.coge(a); J.sin_buscar(); J.jug.vida=100; J.cam_y=0.0; J.jug.cuerpo.rotation.y=0; await espera(.3)
		var e: Dictionary=g.enemigo(J.jug.global_position+Vector3(0,0,-1.3 if not J.jug.arma else -11.0),"",80.0); e.para=1e9; e.alerta=0.0; e.n.global_position.y=Red.alt3(e.n.global_position)+.14; await espera(.2)
		J.guion={apunta=J.jug.arma,ataca=true}; J.blanco=e if J.jug.arma else null; var t:=0.0; var c0: int=J.cargador
		while e.vivo and t<14: await espera(.1); t+=.1; J.jug.vida=100
		J.guion={}; ok("arma "+a,not e.vivo,"tarda %.1f s, gasta %d"%[t,c0-J.cargador]); await espera(.4); if a in["escopeta","bate","puno"]: await foto("arma_"+a)
	J.coge("pistola"); J.en_carg.pistola=2; J.recarga_ya(); await espera(1.6); ok("recarga",J.cargador==12)
	# te disparan
	J.sin_buscar(); J.jug.vida=100; J.escudo=0; var e2: Dictionary=g.enemigo(J.jug.global_position+Vector3(0,0,-12),"pistola",60); e2.para=0.0; await espera(7); ok("enemigo dispara",J.jug.vida<100 or J.muerto_t>0,J.jug.vida); e2.mision=false; g.herir(e2,999,Vector3.UP)
	# muerte y hospital
	J.dinero=1000; J.jug.vida=5; J.hiere(50); await espera(4); await listo(); var h:=1e9; for s in J.hud.sitios: if s[0]=="hospital": h=minf(h,Vector2(s[2]-J.foco().x,s[3]-J.foco().z).length())
	ok("hospital",h<60 and J.dinero==900 and J.jug.vida==100,"a %.0f m, %d €"%[h,J.dinero])
	# salto y trepar
	J.viaja(J.SITIOS[0]); await listo(); await espera(.5); var y0: float=J.jug.global_position.y; J.guion={salta=true}; var alto:=0.0; for i in 40: await get_tree().physics_frame; alto=maxf(alto,J.jug.global_position.y-y0)
	J.guion={}; await espera(1); ok("salto",alto>.6 and alto<1.6,"%.2f m"%alto)
	# caída
	J.jug.vida=100; J.escudo=0; J.jug.global_position.y+=9; await espera(2.5); ok("caida",J.jug.vida<100 and J.jug.vida>20,J.jug.vida)
	# tiendas
	J.dinero=5000; J.jug.vida=40; J.escudo=0; J.tengo={puno=true}; J.muni={}; J.en_carg={}
	await a_sitio("armeria"); ok("armería cerca",J.trama.cerca.get("k","")=="armeria",J.trama.cerca); J.trama.accion(); J.hud.queue_redraw(); await foto("armeria"); J.trama.compra("arma:escopeta"); J.trama.compra("muni:escopeta"); J.trama.compra("chaleco"); J.trama.compra("cerrar"); ok("compra",J.tengo.has("escopeta") and J.muni.escopeta==30 and J.escudo==100 and J.dinero==5000-950-70-200,J.dinero)
	await a_sitio("bar"); J.trama.accion(); J.hud.queue_redraw(); J.trama.compra("come:100"); J.trama.compra("cerrar"); ok("bar",J.jug.vida==100)
	await a_sitio("ropa"); J.trama.accion(); J.hud.queue_redraw(); await foto("ropa"); J.trama.compra("ropa:4"); J.trama.compra("cerrar"); ok("ropa",J.ropa==4)
	await a_sitio("piso"); var h0: float=J.hora; J.trama.accion(); await espera(2.4); ok("piso",absf(fmod(J.hora-h0+24,24)-8)<.3,J.hora)
	var T; for q in J.trama.puntos: if q.k=="taller": T=q; break
	J.viaja(T.p); await listo(); var c=J.trafico.nuevo("berlina",Color.RED,0); c.global_position=T.p; c.suelo_n=T.p.y; J.trafico.sueltos.append(c); J.jug.global_position=T.p+Vector3(0,.3,0)-c.global_basis.x*1.7; await espera(.4); J.subir_bajar(); await espera(6); c.dano(50); await espera(.4)
	ok("taller cerca",J.trama.cerca.get("k","")=="taller",str(J.trama.cerca)+str(J.en_coche())); J.trama.accion(); J.hud.queue_redraw(); await foto("taller"); J.trama.compra("repara"); J.trama.compra("motor"); J.trama.compra("pinta"); J.trama.compra("cerrar"); ok("taller",c.vida==100 and c.has_meta("motor"),c.vida)
	J.emisora=0; J.radio(); await espera(.2); ok("radio",J.rad!=null and J.rad.stream!=null,str(J.EMI[J.emisora])+str(J.rad.stream.get_length())); await foto("radio")
	# choques: farola, coche aparcado, valla
	J.sin_buscar(); var rot:=0; var par:=0; var P: Array=[]; for k in J.ciudad.postes: P+=J.ciudad.postes[k]
	var hechos:=0
	for x in P:
		if hechos>=14: break
		if Vector2(J.foco().x,J.foco().z).distance_to(x[0])>150 or not J.ciudad.ROMPE.has(x[2]) or not J.ciudad.postes.get(Vector2i((x[0]/20.0).floor()),[]).has(x): continue
		hechos+=1; var an:=randf()*TAU; c.global_position=Vector3(x[0].x+sin(an)*6,0,x[0].y+cos(an)*6); c.global_position.y=Red.alt3(c.global_position); c.suelo_n=c.global_position.y; c.rotation.y=an; c.vel=15; c.vida=100; var n0:=0; for k in J.ciudad.postes: n0+=J.ciudad.postes[k].size()
		J.guion={gas=1.0}; await espera(.6); var n1:=0; for k in J.ciudad.postes: n1+=J.ciudad.postes[k].size()
		if not J.ciudad.postes.get(Vector2i((x[0]/20.0).floor()),[]).has(x): rot+=1
		else: par+=1; print("BIEN no rompe ",x[2]," ",J.ciudad.ROMPE[x[2]]," vel ",c.vel," dist ",Vector2(c.global_position.x,c.global_position.z).distance_to(x[0])," quemado ",c.quemado)
	J.guion={}; ok("romper mobiliario",rot>=hechos*.6,"%d de %d"%[rot,hechos]); J.sin_buscar(); await foto("choque"); await espera(1)
	J.subir_bajar(true); await espera(.3)
	# coche aparcado golpeado
	J.viaja(J.SITIOS[0]); await listo(); await espera(.5); if not is_instance_valid(c): c=J.trafico.nuevo("berlina",Color.RED,0); J.trafico.sueltos.append(c)
	var ap: Array=J.ciudad.aparcado(J.foco(),200); ok("hay aparcados",ap.size()>0)
	if ap.size():
		var s0: int=J.trafico.sueltos.size(); var w: Vector3=ap[3].origin; var fr: Vector3=ap[3].basis.z.normalized(); c.global_position=w+fr*9; c.suelo_n=c.global_position.y; c.rotation.y=atan2(fr.x,fr.z); J.coche=c; c.vel=16; c.conductor=J.jug; J.guion={gas=1.0}; for z in 9: await espera(.1); print("BIEN pos ",c.global_position-w," fr ",fr," cp ",J.ciudad.choque_poste(Vector2(w.x,w.z),.8).slice(1,3)," y ",w.y," ",ap[1])
		J.guion={}; ok("aparcado se mueve",J.trafico.sueltos.size()>s0 or c.vel<9,"sueltos %d→%d vel %.1f"%[s0,J.trafico.sueltos.size(),c.vel]); await foto("choque2"); J.subir_bajar(true)
	# explosión
	c.dano(400); await espera(.35); await foto("explosion"); await espera(1); ok("explota",c.quemado)
	# policía detiene
	J.viaja(J.SITIOS[0]); await listo(); J.jug.vida=100; J.dinero=1000; J.delito(1.2); var td:=0.0; while J.muerto_t<=0 and td<90: await espera(.5); td+=.5; J.jug.vida=100; J.estrellas=1 if J.estrellas>1 else J.estrellas; if J.estrellas==0: J.delito(1.2)
	ok("detenido",J.hud.gran=="DETENIDO","en %.0f s"%td); await espera(4); await listo(); ok("sale de comisaría",J.muerto_t<=0,J.foco())
	# guardar
	J.dinero=777; J.hora=5.5; J.trama.hechas=3; J.prueba="x"; J.guarda(); J.dinero=0; J.hora=1; J.trama.hechas=0; J.prueba=""; J.carga_partida(); ok("guardar",J.dinero==777 and J.trama.hechas==3 and absf(J.hora-5.5)<.01); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://ajustes.cfg"))
func historia() -> void:
	oculta=true; juego.hud.visible=false; var J=juego; var T=J.trama; J.hora=12.0; J.tengo={puno=true,pistola=true,subfusil=true}; J.muni={pistola=900,subfusil=2000}; J.en_carg={pistola=12,subfusil=30}
	while T.hechas<T.M.size():
		var m: Dictionary=T.siguiente(); var n0: int=T.hechas; J.viaja(m.w); await listo(); J.jug.global_position=m.w+Vector3(.6,.2,0); J.sin_buscar(); await espera(.5)
		if T.cerca.get("k","")!="mision": ok(m.t+" inicio",false,str(T.cerca)+str(J.jug.global_position)+str(m.w)); T.hechas+=1; continue
		T.accion(); await espera(.8); if n0<3: await foto("mision%d"%n0)
		var t:=0.0; var ult:=-1; var tp:=0.0
		while T.act.size() and t<400:
			await espera(.25); t+=.25; J.jug.vida=100; J.escudo=100; if T.act.is_empty(): break
			var s: Array=T.act.s[T.paso]; if T.paso!=ult: ult=T.paso; tp=0.0
			tp+=.25; if tp>90: ok(m.t+" paso %d %s"%[T.paso,s[0]],false,"atascado "+str(T.est)); break
			match s[0]:
				"habla": T.dial_t=0
				"ir","recoge","carrera","lleva":
					var q: Vector3=T.est.get("p2",T.est.get("p",J.foco())); if J.en_coche(): J.coche.global_position=q+Vector3(0,.1,0); J.coche.vel=3.0 if s[0]=="carrera" else 0.0; J.coche.suelo_n=q.y; await listo()
					elif s[0] in["carrera","lleva"]: var c=J.trafico.nuevo("deportivo",Color.RED,0); c.global_position=J.foco(); J.trafico.sueltos.append(c); J.subir_bajar(); await espera(5)
					else: J.viaja(q); await listo(); J.jug.global_position=q+Vector3(0,.3,0)
				"coche": if not J.en_coche() and J.acto.is_empty(): J.jug.global_position=T.est.coche.global_position-T.est.coche.global_basis.x*1.7+Vector3(0,.2,0); await listo(); await espera(.4); J.subir_bajar()
				"mata":
					if not T.est.creados: J.viaja(T.est.p); await listo(); J.jug.global_position=T.est.p+Vector3(3,.3,3)
					J.coge("puno" if s[2]=="" else "subfusil"); J.guion={apunta=J.jug.arma,ataca=true}
					var e=null; for x in T.est.get("mal",[]): if x.vivo: e=x; break
					if e!=null and (tp>12 or not J.jug.arma):
						var w: Vector3=e.n.global_position+Vector3(sin(e.n.rotation.y),0,cos(e.n.rotation.y))*-1.1; J.jug.global_position=w+Vector3(0,.2,0); J.cam_y=e.n.rotation.y+PI; J.jug.cuerpo.rotation.y=J.cam_y; J.blanco=e if J.jug.arma else null
					elif e!=null: J.blanco=e
					if fmod(tp,5)<.2 and n0==5: await foto("almacen")
				"huye": await espera(1); J.sin_buscar()
				"para": J.jug.global_position=T.est.coche.global_position+Vector3(5,.3,0); T.est.coche.dano(8)
			if s[0]!="mata": J.guion={}
		J.guion={}; ok(m.t,T.hechas==n0+1,"%.0f s"%t); if n0==0: await foto("superada")
		if T.hechas==n0: T.pierde("prueba"); T.hechas+=1
		if J.en_coche(): J.subir_bajar(true)
	for k in["taxi","reparto","ronda"]:
		J.viaja(J.SITIOS[0]); await listo(); J.sin_buscar(); await espera(.3); T.call(k); var t:=0.0
		var c=J.trafico.nuevo("familiar",Color.WHITE,1); c.global_position=J.foco(); J.trafico.sueltos.append(c); if k!="ronda": J.subir_bajar(); await espera(5)
		while T.act.size() and t<120:
			await espera(.25); t+=.25; if T.act.is_empty(): break
			if T.act.s[T.paso][0]=="habla": T.dial_t=0
			elif T.est.has("p"):
				if J.en_coche(): J.coche.global_position=T.est.p; J.coche.vel=0; J.coche.suelo_n=T.est.p.y; await listo()
				else:
					for x in T.est.get("mal",[]): J.gente.herir(x,999,Vector3.UP)
					if not T.est.get("creados",true): J.viaja(T.est.p); await listo()
		ok("trabajo "+k,T.fama[k]==1,"%.0f s, %d €"%[t,J.dinero]); if J.en_coche(): J.subir_bajar(true)

func mide() -> void:
	for x in ["nada","trama","gente","trafico","jug","hud","ciudad","todo"]:
		if x=="todo": juego.process_mode=PROCESS_MODE_DISABLED
		elif x!="nada": var o=juego.get(x); if o is Node: o.process_mode=PROCESS_MODE_DISABLED; if o is CanvasItem: o.visible=false
		var s:=0; for i in 8: var t:=Time.get_ticks_msec(); await get_tree().process_frame; s+=Time.get_ticks_msec()-t
		print("BIEN sin ",x," ",s/8)
