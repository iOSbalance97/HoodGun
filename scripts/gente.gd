class_name Gente extends Node3D
## Vecinos que andan por las aceras reales y agentes de policía a pie.
var red: Red; var juego; var lista:=[]; var tope:=26; var t:=0.0; var guardados:={}
const MOD:=["hombre","hombre_verano","mujer","mujer_verano","mayor"]
func toma(m: String) -> Humano:
	if guardados.get(m,[]).size(): var h: Humano=guardados[m].pop_back(); h.visible=true; h.rotation=Vector3.ZERO; h.todo=""; h.alto=""; h.apunta=0; h.postura="quieto"; h.fun=1; return h
	var h:=Humano.new().crear(m); add_child(h); return h
func suelta(p: Dictionary) -> void:
	p.n.visible=false
	if not guardados.has(p.m): guardados[p.m]=[]
	guardados[p.m].append(p.n)
func base(n: Humano, m: String) -> Dictionary: return {n=n,m=m,vivo=true,esc=.14,vida=40.0,a=-1,b=-1,k=0.0,v=randf_range(1.1,1.55),huye=0.0,vel=Vector3.ZERO,cae=0.0,poli=false,tiro=0.0,cruce=0,lado=randf_range(-.7,.7),ac=0.0,muerto=0.0,para=0.0,gira=0.0,suelo="muere"}
func _physics_process(dt: float) -> void:
	if juego==null or not juego.listo: return
	var pj: Vector3=juego.foco(); t-=dt
	if t<0:
		t=.2; var civ:=0
		for i in range(lista.size()-1,-1,-1):
			var p: Dictionary=lista[i]; var d: float=p.n.global_position.distance_to(pj)
			if d>(120.0 if p.vivo else 70.0) or (p.muerto>25 and not juego.ve(p.n.global_position)) or (p.poli and juego.estrellas==0 and d>45): suelta(p); lista.remove_at(i); continue
			if not p.poli: civ+=1
		for i in 8: if lista.size()<tope: sembrar(pj)
	for p in lista: mover(p,dt,pj)
func sembrar(pj: Vector3) -> void:
	var c:=Vector2i((Vector2(pj.x,pj.z)/Red.C).floor())+Vector2i(randi_range(-1,1),randi_range(-1,1)); var l: Array=red.prej.get(c,[])
	if l.is_empty(): return
	var a: int=l.pick_random(); if red.psal[a].is_empty(): return
	var w:=Vector3(red.pn[a].x,.14+Red.alt(red.pn[a].x,red.pn[a].y),red.pn[a].y); var d:=w.distance_to(pj)
	if d<22 or d>105 or (d<60 and juego.ve(w)): return
	var m: String=MOD.pick_random(); var n:=toma(m); n.azar(); n.global_position=w; var p:=base(n,m); p.a=a; elige(p,-1); n.puno=randi_range(-1,0); if randf()<.30: parar(p)
	lista.append(p)
## Un vecino que se queda un rato: con el móvil, de brazos cruzados, de charla…
func parar(p: Dictionary) -> void:
	p.para=randf_range(8,30); p.n.postura=["telefono","telefono","cruzado","quieto","habla","come" if randf()<.3 else "habla"].pick_random(); p.gira=randf_range(-PI,PI)
func elige(p: Dictionary, de: int) -> void:
	var o: Array=red.psal[p.a]; var c:=o.filter(func(x): return x[0]!=de)
	var s: Array=(c if c.size() else o).pick_random(); p.b=s[0]; p.cruce=s[1]; p.k=0.0
func agente(w: Vector3) -> void:
	var n:=toma("policia"); n.color(Color(.03,.05,.12),Color(.02,.03,.07),Color(.74,.52,.4),Color(.03,.03,.03),1.0)
	if n.arma==null: n.armar()
	n.arma.visible=true; n.global_position=w; var p:=base(n,"policia"); p.poli=true; p.vida=70.0; p.tiro=1.2; lista.append(p)
func mover(p: Dictionary, dt: float, pj: Vector3) -> void:
	var n: Humano=p.n; var d:=n.global_position.distance_to(pj)
	if p.cae>0 or not p.vivo:
		p.muerto+=dt if not p.vivo else 0.0; p.vel.y-=16*dt; n.global_position+=p.vel*dt
		var sy:=Red.alt3(n.global_position)
		if n.global_position.y<sy+.14: n.global_position.y=sy+.14; p.vel=p.vel.lerp(Vector3.ZERO,minf(1,dt*5)); p.vel.y=0
		if p.vivo and p.cae<1.55: n.entero("levanta")
		else: n.entero("tumba" if p.vivo else "muere")
		n.animar(dt,0)
		if p.vivo:
			p.cae-=dt
			if p.cae<=0: n.entero(""); n.global_position.y=sy+.14; p.huye=9.0
		return
	var q:=Vector2(n.global_position.x,n.global_position.z); var v:=0.0; var dirv:=Vector2.ZERO
	if p.poli:
		var pv:=Vector2(pj.x,pj.z); dirv=(pv-q).normalized(); var ver: bool=juego.despejado(n.global_position+Vector3(0,1.5,0),pj+Vector3(0,1.1,0)); v=4.6 if d>11 or not ver else 0.0
		if juego.estrellas==0: v=0
		n.apunta=lerpf(n.apunta,1.0 if ver and d<34 and juego.estrellas>1 else 0.0,minf(1,dt*7)); p.tiro-=dt
		if p.tiro<0 and ver and d<34 and juego.estrellas>1: p.tiro=randf_range(.7,1.5); n.gesto("dispara",1.6); juego.dispara_poli(p,d)
		if d<1.9 and juego.estrellas==1 and not juego.en_coche(): juego.detener(dt)
	elif p.huye>0:
		p.huye-=dt; v=4.9; dirv=(q-Vector2(pj.x,pj.z)).normalized().rotated(p.lado)
		if p.huye<=0:
			var m:=1e9
			for c in red.prej.get(Vector2i((q/Red.C).floor()),[]): if red.pn[c].distance_to(q)<m: m=red.pn[c].distance_to(q);p.a=c
			elige(p,-1)
	else:
		if p.a<0: suelta(p); p.vivo=false; p.muerto=99; return
		if p.para>0:
			p.para-=dt; n.rotation.y=lerp_angle(n.rotation.y,p.gira,minf(1,dt*2)); p.ac+=dt
			if p.ac>=(0.0 if d<30 else (.05 if d<60 else .2)): n.animar(p.ac,0); p.ac=0
			if p.para<=0: n.postura="quieto"
			return
		var A:=red.pn[p.a]; var B:=red.pn[p.b]; var L:=maxf(.2,A.distance_to(B)); var dr:=(B-A)/L; var obj=B+Vector2(-dr.y,dr.x)*p.lado
		if q.distance_to(obj)<.5:
			var de: int=p.a; p.a=p.b; elige(p,de)
			if p.cruce==0 and randf()<.10: parar(p)
			return
		dirv=(obj-q).normalized(); v=p.v
		for a in juego.trafico.autos:   # no se echa encima de los coches
			if p.cruce==1 and a.v>3 and a.c.global_position.distance_to(n.global_position)<9: v=0
	if v>0 and dirv.length()>.1:
		var np:=q+dirv*v*dt
		if (p.poli or p.huye>0) and juego.pared(n.global_position+Vector3(0,.9,0),Vector3(dirv.x,0,dirv.y)*.7): p.lado=-p.lado+randf_range(-1.2,1.2); var g:=dirv.rotated(PI/2*signf(p.lado+.01)); np=q+g*v*dt*.8
		p.esc=lerpf(p.esc,0.0 if p.cruce==1 and p.huye<=0 and not p.poli else .14,minf(1,dt*8)); n.global_position=Vector3(np.x,Red.alt(np.x,np.y)+p.esc,np.y)
	if dirv.length()>.1: n.rotation.y=lerp_angle(n.rotation.y,atan2(-dirv.x,-dirv.y),minf(1,dt*8))
	p.ac+=dt; var paso:=0.0 if d<30 else (.05 if d<60 else .12)
	if p.ac>=paso: n.animar(p.ac,v); p.ac=0.0
func atropello(w: Vector3, fr: Vector3, v: float, an: float, la: float) -> void:
	for p in lista:
		if p.cae>0 or not p.vivo: continue
		var o: Vector3=p.n.global_position-w; var f:=o.dot(fr); var l:=o.dot(fr.cross(Vector3.UP))
		if absf(f)<la*.5+.35 and absf(l)<an*.5+.25: herir(p,v*v*.32,fr*v*.75+Vector3(0,minf(5,v*.28),0)); juego.delito(1.0 if p.vivo else 1.6); Sonido.suena(self,"golpe",w,2)
func herir(p: Dictionary, n: float, imp: Vector3) -> void:
	p.vida-=n; p.vel=imp; p.cae=3.2 if imp.length()>2 or p.vida<=0 else 0.0
	if p.vida<=0:
		p.vivo=false; p.cae=1.0
		if not p.poli: juego.dinero_en(p.n.global_position)
	elif not p.poli: p.huye=12.0; p.para=0.0; p.n.postura="quieto"; p.n.gesto(["impacto","impacto2"].pick_random())
	else: p.n.gesto("impacto")
func asustar(w: Vector3, r: float) -> void:
	for p in lista: if p.vivo and not p.poli and p.n.global_position.distance_to(w)<r: p.huye=randf_range(7,13); p.para=0.0; p.n.postura="quieto"
	for a in juego.trafico.autos: if a.c.global_position.distance_to(w)<r: a.susto=8.0
