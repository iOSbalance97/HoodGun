class_name Hud extends Control
var juego; var red: Red; var f: Font; var dedos:={}; var palo:=Vector2.ZERO; var palo0:=Vector2.ZERO; var bot:={}; var msj:=""; var msj_t:=0.0; var calle:=""; var barrio:=""; var calle_t:=0.0; var mapa:=false; var menu:=false; var mz:=.35; var mc:=Vector2.ZERO; var mando:=false; var gran:=""; var arr:=0.0; var rep:=0.0; var cache:=[]; var cpos:=Vector2(1e9,0); var ops:=[]
const AM:=Color(1,.78,.25)
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter=MOUSE_FILTER_IGNORE; f=ThemeDB.fallback_font
func aviso(s: String, t:=3.0) -> void: msj=s; msj_t=t
func _process(dt: float) -> void:
	msj_t-=dt; calle_t-=dt; rep-=dt
	if rep<=0:
		rep=.35; if red and juego.listo:
			var p: Vector3=juego.foco(); var c:=red.cerca(Vector2(p.x,p.z),1); var n: String=red.nombres[red.ar[c[0]][8]] if c[0]>=0 and c[3]<30 else ""
			if n!="" and n!=calle: calle=n; calle_t=6
			barrio=red.barrio(Vector2(p.x,p.z))
			if Vector2(p.x,p.z).distance_to(cpos)>40: cpos=Vector2(p.x,p.z); cache=red.aristas_en(cpos,3)
	queue_redraw()
func ins() -> Vector4:
	var s:=DisplayServer.get_display_safe_area(); var w:=DisplayServer.window_get_size(); if w.x<=0 or OS.get_name()!="iOS": return Vector4(24,16,24,16)
	var k:=size.x/w.x; return Vector4(maxf(24,s.position.x*k),16,maxf(24,(w.x-s.end.x)*k),18)
func botones() -> void:
	bot.clear(); var m:=ins(); var R:=size.x-m.z; var B:=size.y-m.w
	if menu or mapa: return
	bot.pausa=[Vector2(R-24,30),22,"II"]; bot.mapa=[Vector2(m.x+108,m.y+84),84,""]
	if mando: return
	if juego.en_coche():
		bot.gas=[Vector2(R-62,B-82),56,"GAS"]; bot.freno=[Vector2(R-186,B-58),46,"FRENO"]; bot.mano=[Vector2(R-60,B-206),36,"MANO"]; bot.coche=[Vector2(R-160,B-168),36,"SALIR"]; bot.claxon=[Vector2(R-250,B-140),28,"PITA"]
	else:
		bot.ataca=[Vector2(R-66,B-84),54,"FUEGO" if juego.jug.arma else "GOLPE"]; bot.salta=[Vector2(R-186,B-52),40,"SALTO"]; bot.corre=[Vector2(R-176,B-150),36,"CORRER"]; bot.arma=[Vector2(R-60,B-204),34,"ARMA"]
		if juego.jug.arma: bot.apunta=[Vector2(R-266,B-98),34,"APUNTA"]
		if juego.hay_coche: bot.coche=[Vector2(R-150,B-240),38,"SUBIR"]
func _input(e: InputEvent) -> void:
	if juego==null or not juego.listo: return
	if e is InputEventScreenTouch:
		mando=false
		if e.pressed:
			if menu: toca_menu(e.position); return
			for b in bot:
				if e.position.distance_to(bot[b][0])<bot[b][1]*1.2:
					if b=="pausa": menu=true; juego.pausa(true); return
					if b=="mapa": mapa=true; var p: Vector3=juego.foco(); mc=Vector2(p.x,p.z); return
					dedos[e.index]=b; juego.pulsa(b,true); return
			if mapa: dedos[e.index]=["mapa",e.position]; return
			if e.position.x<size.x*.42 and e.position.y>size.y*.3: dedos[e.index]="palo"; palo0=e.position; palo=Vector2.ZERO
			else: dedos[e.index]="cam"
		elif dedos.has(e.index):
			var b=dedos[e.index]; dedos.erase(e.index)
			if b is Array:
				if e.position.distance_to(b[1])<12:
					if e.position.x>size.x-90 and e.position.y<80: mapa=false
					elif e.position.x>size.x-90 and e.position.y>size.y-170: mz=clampf(mz*(1.5 if e.position.y<size.y-90 else 1/1.5),.06,2.5)
					else: juego.destino(mc+(e.position-size*.5)/mz)
			elif b=="palo": palo=Vector2.ZERO
			elif b!="cam": juego.pulsa(b,false)
	elif e is InputEventScreenDrag and dedos.has(e.index):
		var b=dedos[e.index]
		if b is Array:
			mc-=e.relative/mz
			if e.position.distance_to(b[1])>12: b[1]=Vector2(-999,0)
		elif b=="palo": palo=((e.position-palo0)/62.0).limit_length(1)
		elif b=="cam" or b=="ataca" or b=="apunta": juego.mira(e.relative*.0052)
func toca_menu(p: Vector2) -> void:
	for o in ops: if o[0].has_point(p): juego.opcion(o[1]); return
func txt(p: Vector2, s: String, t: int, c:=Color.WHITE, al:=HORIZONTAL_ALIGNMENT_LEFT, w:=-1.0) -> void:
	draw_string_outline(f,p,s,al,w,t,maxi(3,t/6),Color(0,0,0,.75)); draw_string(f,p,s,al,w,t,c)
func _draw() -> void:
	if juego==null: return
	if not juego.listo:
		draw_rect(Rect2(Vector2.ZERO,size),Color(.03,.03,.05)); txt(Vector2(0,size.y*.45),"HOODGUN",84,AM,HORIZONTAL_ALIGNMENT_CENTER,size.x); txt(Vector2(0,size.y*.45+44),"VILLA DE VALLECAS · SANTA EUGENIA · ENSANCHE",20,Color(.8,.8,.8),HORIZONTAL_ALIGNMENT_CENTER,size.x)
		var w:=size.x*.36; draw_rect(Rect2(size.x*.5-w/2,size.y*.68,w,6),Color(1,1,1,.15)); draw_rect(Rect2(size.x*.5-w/2,size.y*.68,w*juego.carga,6),AM); return
	botones(); var m:=ins(); var R:=size.x-m.z
	if mapa: dibuja_mapa(); return
	minimapa(Rect2(m.x,m.y,216,168))
	# vida, dinero, estrellas
	var jv: float=juego.jug.vida; draw_rect(Rect2(m.x,m.y+172,216,8),Color(0,0,0,.6)); draw_rect(Rect2(m.x+1,m.y+173,214*jv/100,6),Color(.3,.75,.35) if jv>30 else Color(.9,.2,.15))
	txt(Vector2(R-330,40),"%d €"%juego.dinero,28,Color(.55,.9,.5),HORIZONTAL_ALIGNMENT_RIGHT,270)
	if juego.poli_on: for i in 5: estrella(Vector2(R-190+i*28,64),12,AM if i<int(ceil(juego.estrellas)) and (not juego.pierde or fmod(Time.get_ticks_msec()*.004,1)<.5) else Color(0,0,0,.45))
	if juego.jug.arma and not juego.en_coche(): txt(Vector2(R-330,100),"%d"%juego.balas,22,Color.WHITE,HORIZONTAL_ALIGNMENT_RIGHT,270); var c:=size*.5; draw_circle(c,2.2,Color.WHITE); draw_arc(c,9,0,TAU,24,Color(1,1,1,.55),1.5,true)
	if calle!="": var al:=clampf(calle_t,0,1)*.4+.6; txt(Vector2(m.x+226,m.y+148),calle,21,Color(1,1,1,al)); txt(Vector2(m.x+226,m.y+168),barrio,15,Color(AM,al))
	txt(Vector2(m.x+226,m.y+20),"%02d:%02d"%[int(juego.hora),int(fmod(juego.hora,1)*60)],20)
	if juego.en_coche():
		var k:=int(absf(juego.coche.vel)*3.6); var y:=size.y-(150 if mando else 300); txt(Vector2(R-260,y if mando else size.y-30),"%d"%k,46,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,-1 if mando else -1) if mando else txt(Vector2(size.x*.5-60,size.y-30),"%d km/h"%k,34,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,120)
	if msj_t>0: txt(Vector2(0,size.y*.82),msj,22,Color(1,1,1,clampf(msj_t,0,1)),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if gran!="": draw_rect(Rect2(Vector2.ZERO,size),Color(0,0,0,.5)); txt(Vector2(0,size.y*.55),gran,78,Color(.9,.15,.1) if gran!="DETENIDO" else Color(.35,.6,1),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if not mando:
		for b in bot:
			if b=="mapa": continue
			var q: Array=bot[b]; var on: bool=dedos.values().has(b) or (b=="apunta" and juego.ent.apunta) or (b=="corre" and juego.ent.corre); draw_circle(q[0],q[1],Color(1,1,1,.32) if on else Color(.05,.05,.07,.38)); draw_arc(q[0],q[1],0,TAU,40,Color(1,1,1,.5),2,true); var ts:=13 if q[1]<60 else 16; txt(q[0]+Vector2(-60,5),q[2],ts,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,120)
		var o:=palo0 if dedos.values().has("palo") else Vector2(m.x+110,size.y-m.w-92); draw_circle(o,66,Color(.05,.05,.07,.25)); draw_arc(o,66,0,TAU,48,Color(1,1,1,.35),2,true); draw_circle(o+palo*50,28,Color(1,1,1,.4))
	if menu: dibuja_menu()
func estrella(c: Vector2, r: float, col: Color) -> void:
	var p:=PackedVector2Array()
	for i in 10: var a:=-PI/2+i*PI/5; p.append(c+Vector2(cos(a),sin(a))*(r if i%2==0 else r*.44))
	draw_colored_polygon(p,col)
const CC:=[Color(.95,.62,.25),Color(.95,.85,.5),Color(.95,.95,.9),Color(.85,.86,.88),Color(.7,.71,.74),Color(.45,.46,.5)]
const CW:=[6.0,5.0,4.0,3.2,2.4,1.4]
func calles(l: Array, tr: Transform2D, k: float, r: Rect2) -> void:
	for i in l:
		var v: PackedVector2Array=tr*red.pts[i]; var dentro:=false
		for q in v: if r.has_point(q): dentro=true; break
		if not dentro: continue
		var c: int=red.ar[i][10]
		for j in range(1,v.size()):
			var a:=recorta(v[j-1],v[j],r)
			if a.size(): draw_line(a[0],a[1],CC[c],CW[c]*k)
func recorta(a: Vector2, b: Vector2, r: Rect2) -> Array:
	var t0:=0.0; var t1:=1.0; var d:=b-a
	for q in[[-d.x,a.x-r.position.x],[d.x,r.end.x-a.x],[-d.y,a.y-r.position.y],[d.y,r.end.y-a.y]]:
		if absf(q[0])<1e-6: 
			if q[1]<0: return []
			continue
		var t: float=q[1]/q[0]
		if q[0]<0: t0=maxf(t0,t)
		else: t1=minf(t1,t)
	return [a+d*t0,a+d*t1] if t0<t1 else []
func minimapa(r: Rect2) -> void:
	draw_rect(r,Color(.10,.115,.13,.82)); var p3: Vector3=juego.foco(); var p:=Vector2(p3.x,p3.z); var esc:=.62 if not juego.en_coche() else .42; var c:=r.get_center(); var g: float=juego.cam_y; var tr:=Transform2D(g,Vector2(esc,esc),0,c)*Transform2D(0,-p)
	calles(cache,tr,1.0,r); ruta(tr,r)
	if juego.estrellas>0: for a in juego.trafico.autos: if a.pol: punto(tr*Vector2(a.c.global_position.x,a.c.global_position.z),r,Color(.2,.45,1) if fmod(Time.get_ticks_msec()*.004,1)<.5 else Color(1,.15,.1))
	if juego.meta!=Vector2.INF: punto(tr*juego.meta,r,Color(.8,.3,1))
	flecha(c,(juego.rumbo()-g)*-1.0,9); var n:=c+Vector2(0,-1).rotated(g)*78; n=n.clamp(r.position+Vector2(9,9),r.end-Vector2(9,9)); txt(n+Vector2(-5,6),"N",14); draw_rect(r,Color(0,0,0,.7),false,3)
func punto(q: Vector2, r: Rect2, c: Color) -> void: draw_circle(q.clamp(r.position+Vector2(5,5),r.end-Vector2(5,5)),5,c)
func flecha(c: Vector2, a: float, s: float) -> void: draw_colored_polygon(PackedVector2Array([c+Vector2(0,-s*1.2).rotated(a),c+Vector2(s*.8,s).rotated(a),c+Vector2(0,s*.5).rotated(a),c+Vector2(-s*.8,s).rotated(a)]),Color.WHITE)
func ruta(tr: Transform2D, r: Rect2) -> void:
	var v: PackedVector2Array=tr*juego.camino
	for j in range(1,v.size()): var a:=recorta(v[j-1],v[j],r); if a.size(): draw_line(a[0],a[1],Color(.8,.3,1),4)
func dibuja_mapa() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.09,.10,.115)); var tr:=Transform2D(0,Vector2(mz,mz),0,size*.5)*Transform2D(0,-mc); var r:=Rect2(Vector2.ZERO,size)
	for q in red.parques:
		var v: PackedVector2Array=tr*q; if r.has_point(v[0]) or r.has_point(v[v.size()/2]): if Geometry2D.triangulate_polygon(v).size(): draw_colored_polygon(v,Color(.13,.24,.15))
	calles(range(red.pts.size()),tr,clampf(mz*1.3,.4,2.2),r); ruta(tr,r)
	if mz>.55:
		var u:={}
		for i in red.pts.size():
			var a: Array=red.ar[i]; var n: String=red.nombres[a[8]]; if n=="" or u.has(n) or red.lon[i]<70: continue
			var q: Vector2=tr*red.pts[i][red.pts[i].size()/2]; if r.has_point(q): u[n]=1; txt(q+Vector2(-120,0),n,13,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,240)
	else: for b in Red.BARRIOS: if b[0]!="Ensanche de Vallecas" or b[1]==1858: txt(tr*Vector2(b[1],b[2])+Vector2(-150,0),b[0],17,AM,HORIZONTAL_ALIGNMENT_CENTER,300)
	var p: Vector3=juego.foco(); flecha(tr*Vector2(p.x,p.z),-juego.rumbo(),12); if juego.meta!=Vector2.INF: draw_circle(tr*juego.meta,8,Color(.8,.3,1))
	draw_circle(Vector2(size.x-46,40),24,Color(1,1,1,.2)); txt(Vector2(size.x-76,47),"X",20,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,60); draw_circle(Vector2(size.x-46,size.y-126),24,Color(1,1,1,.2)); txt(Vector2(size.x-76,size.y-118),"+",26,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,60); draw_circle(Vector2(size.x-46,size.y-50),24,Color(1,1,1,.2)); txt(Vector2(size.x-76,size.y-42),"-",26,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,60)
	txt(Vector2(0,size.y-14),"Toca el mapa para marcar destino  ·  © OpenStreetMap  ·  © Dirección General del Catastro",13,Color(.75,.75,.75),HORIZONTAL_ALIGNMENT_CENTER,size.x)
func dibuja_menu() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.02,.02,.04,.78)); txt(Vector2(0,66),"PAUSA",42,AM,HORIZONTAL_ALIGNMENT_CENTER,size.x); txt(Vector2(0,size.y-30),"Barrio real: %s   ·   %d fps"%[Engine.get_meta("barrio","—"),Engine.get_frames_per_second()],16,Color(1,1,1,.75),HORIZONTAL_ALIGNMENT_CENTER,size.x); ops.clear()
	var l:=[["seguir","Seguir jugando"],["calidad","Calidad: "+["Baja","Media","Alta"][juego.calidad]],["hora","Adelantar 3 horas"],["lluvia","Suelo mojado: "+("sí" if juego.moj_q>.5 else "no")],["reflejos","Reflejos planares: "+("sí" if juego.refl_on else "no")],["pend","Marcar fachadas sin foto: "+("sí" if juego.pend_on else "no")],["poli","Policía: "+("sí" if juego.poli_on else "no, modo libre")],["estre","Quitar estrellas"],["ir0","Ir al metro Villa de Vallecas"],["ir1","Ir a Santa Eugenia"],["ir2","Ir al Ensanche"]]
	for i in l.size():
		var r:=Rect2(size.x*.5-(400 if i%2==0 else -10),84+(i/2)*minf(76,(size.y-134)/6.0),390,minf(62,(size.y-134)/6.0-10)); if i==l.size()-1 and i%2==0: r.position.x=size.x*.5-195
		draw_rect(r,Color(1,1,1,.16) if juego.sel==i and mando else Color(1,1,1,.07)); draw_rect(r,Color(1,1,1,.25),false,1.5); txt(r.position+Vector2(0,r.size.y*.5+7),l[i][1],20,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,390); ops.append([r,l[i][0]])
	txt(Vector2(0,size.y-8),"© OpenStreetMap · Catastro · Ayuntamiento de Madrid (malla 3D, arbolado, locales y terrazas) · Poly Haven · MakeHuman",13,Color(.7,.7,.7),HORIZONTAL_ALIGNMENT_CENTER,size.x)
