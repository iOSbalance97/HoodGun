class_name Gente extends Node3D
## Vecinos que andan por las aceras reales, policías a pie, enemigos y gente con mal genio.
var red: Red; var juego; var lista:=[]; var tope:=26; var t:=0.0; var guardados:={}; var arranca:=0.0
const MOD:=["hombre","hombre_verano","mujer","mujer_verano","mayor"]
func toma(m: String) -> Humano:
	if guardados.get(m,[]).size(): var h: Humano=guardados[m].pop_back(); h.visible=true; h.rotation=Vector3.ZERO; h.todo=""; h.alto=""; h.apunta=0; h.postura="quieto"; h.fun=1; return h
	var h:=Humano.new().crear(m); add_child(h); return h
func suelta(p: Dictionary) -> void:
	p.n.visible=false
	if p.n.arma: p.n.arma.visible=false
	if not guardados.has(p.m): guardados[p.m]=[]
	guardados[p.m].append(p.n)
func base(n: Humano, m: String) -> Dictionary: return {n=n,m=m,vivo=true,esc=.14,vida=40.0,a=-1,b=-1,k=0.0,v=randf_range(1.1,1.55),huye=0.0,vel=Vector3.ZERO,cae=0.0,poli=false,tiro=0.0,cruce=0,lado=randf_range(-.7,.7),ac=0.0,muerto=0.0,para=0.0,gira=0.0,rol="",arma="",golpe=0.0,golpe_t=-1.0,desv=Vector2.ZERO,desv_t=randf()*.6,via=PackedVector2Array(),via_t=0.0,ver=false,ver_t=randf()*.2,fijo=false,mision=false,rodeo=0.0}
## Cuánta gente hay en la calle según la hora
func densidad() -> float:
	var h: float=juego.hora
	if h<6: return .22
	if h<8 or h>23: return .45
	if h>21.5: return .7
	return 1.0
func _physics_process(dt: float) -> void:
	if juego==null or not juego.listo: arranca=1.2; return
	var pj: Vector3=juego.foco(); t-=dt; arranca-=dt
	if t<0:
		t=.2; var civ:=0
		for i in range(lista.size()-1,-1,-1):
			var p: Dictionary=lista[i]; var d: float=p.n.global_position.distance_to(pj)
			if p.mision and p.vivo: continue
			if d>(120.0 if p.vivo else 70.0) or (p.muerto>25 and not juego.ve(p.n.global_position)) or (p.poli and juego.estrellas==0 and d>45): suelta(p); lista.remove_at(i); continue
			if p.rol=="": civ+=1
		for i in (14 if arranca>0 else 6): if civ<int(tope*densidad()): civ+=int(sembrar(pj))
	for p in lista: mover(p,dt,pj)
	separa(pj)
func sembrar(pj: Vector3) -> bool:
	var c:=Vector2i((Vector2(pj.x,pj.z)/Red.C).floor())+Vector2i(randi_range(-1,1),randi_range(-1,1)); var l: Array=red.prej.get(c,[])
	if l.is_empty(): return false
	var a: int=l.pick_random(); if red.psal[a].is_empty(): return false
	var e: Array=red.psal[a].pick_random(); var k:=randf(); var q:=red.pn[a].lerp(red.pn[e[0]],k); if e[1]==1: q=red.pn[a]
	var w:=Vector3(q.x,.14+Red.alt(q.x,q.y),q.y); var d:=w.distance_to(pj)
	if arranca>0:
		if d<6 or d>105: return false
	elif d<22 or d>105 or (d<60 and juego.ve(w)): return false
	for p in lista: if p.n.global_position.distance_to(w)<2.2: return false
	if juego.ciudad.choque_poste(q,.35).size(): return false
	var p:=nace(MOD.pick_random(),w); p.a=a
	if e[1]==0: p.b=e[0]; p.cruce=0
	else: elige(p,-1)
	p.n.puno=randi_range(-1,0); p.n.rotation.y=randf()*TAU
	if randf()<.30: parar(p)
	if p.para>0 and p.n.postura=="habla" and randf()<.8:      # charla: aparece el otro delante
		var o:=nace(MOD.pick_random(),w+Vector3(sin(p.gira),0,cos(p.gira))*-1.15); o.a=a; elige(o,-1); parar(o); o.para=p.para; o.gira=p.gira+PI; o.n.postura="habla"; o.n.rotation.y=o.gira; p.n.rotation.y=p.gira
	return true
func nace(m: String, w: Vector3) -> Dictionary:
	var n:=toma(m); n.azar(); n.global_position=w; var p:=base(n,m); lista.append(p); return p
## Un vecino que se queda un rato: con el móvil, de brazos cruzados, de charla…
func parar(p: Dictionary) -> void:
	p.para=randf_range(8,30); p.n.postura=["telefono","telefono","cruzado","quieto","habla","come" if randf()<.3 else "habla"].pick_random(); p.gira=randf_range(-PI,PI)
	var q:=Vector2(p.n.global_position.x,p.n.global_position.z); var c:=red.cerca(q,1); if c[0]>=0 and c[3]<14: p.gira=atan2(-(c[2]-q).x,-(c[2]-q).y)+randf_range(-.7,.7)      # mirando a la calle, no a la pared
func elige(p: Dictionary, de: int) -> void:
	var o: Array=red.psal[p.a]; var c:=o.filter(func(x): return x[0]!=de)
	var s: Array=(c if c.size() else o).pick_random(); p.b=s[0]; p.cruce=s[1]; p.k=0.0
func agente(w: Vector3) -> void:
	var n:=0
	for p in lista: if p.poli and p.vivo: n+=1
	if n>=9: return
	var p:=nace("policia",w); p.n.color(Color(.03,.05,.12),Color(.02,.03,.07),Color(.74,.52,.4),Color(.03,.03,.03),1.0); p.poli=true; p.rol="poli"; p.vida=70.0; p.tiro=1.2; arma(p,"pistola" if juego.estrellas<4 else "subfusil")
func arma(p: Dictionary, a: String) -> void:
	p.arma=a; if a=="" : return
	if p.n.arma==null: p.n.armar()
	p.n.empuna(a); p.n.arma.visible=true
## Enemigo de misión: a = arma ("" a puñetazos)
func enemigo(w: Vector3, a: String, vida:=60.0, m:="") -> Dictionary:
	var p:=nace(m if m!="" else ["hombre","hombre_verano"].pick_random(),w); p.rol="enemigo"; p.mision=true; p.vida=vida; p.tiro=randf_range(.6,1.8); p.para=1e9; p.n.postura="cruzado"; p.gira=randf()*TAU; arma(p,a)
	p.n.color(Color(.32,.03,.03),Color(.03,.03,.035),Color(.74,.5,.37),Color(.05,.03,.02)); return p
## El conductor se baja; si va furioso, a por ti
func conductor(c: Coche, furioso:=false) -> void:
	var w:=c.to_global(Vector3(-c.anc/2-.7,.1,0)); w.y=Red.alt3(w)+.05; var p:=nace(["hombre","hombre_verano","mujer"].pick_random(),w); p.a=0; p.n.rotation.y=c.rotation.y
	if furioso: p.rol="furioso"; p.huye=0; p.vida=55; p.fijo=true; p.k=22.0; Sonido.suena(juego,"puerta",w,-4)
	else: p.huye=12.0
func mover(p: Dictionary, dt: float, pj: Vector3) -> void:
	var n: Humano=p.n; var d:=n.global_position.distance_to(pj)
	if p.cae>0 or not p.vivo:
		p.muerto+=dt if not p.vivo else 0.0; p.vel.y-=16*dt
		if p.vel.length()>.4 and juego.pared(n.global_position+Vector3(0,.6,0),Vector3(p.vel.x,0,p.vel.z).normalized()*.45): p.vel.x*=-.3; p.vel.z*=-.3
		n.global_position+=p.vel*dt; var sy:=Red.alt3(n.global_position)
		if n.global_position.y<sy+.14: n.global_position.y=sy+.14; p.vel=p.vel.lerp(Vector3.ZERO,minf(1,dt*5)); p.vel.y=0
		if p.vivo and p.cae<1.55: n.entero("levanta")
		else: n.entero("tumba" if p.vivo else "muere")
		if p.muerto<4: n.animar(dt,0)
		if p.vivo:
			p.cae-=dt
			if p.cae<=0:
				n.entero(""); n.global_position.y=sy+.14
				if p.rol=="": p.huye=9.0; vuelve(p)
		return
	if p.rol!="": lucha(p,dt,pj,d); return
	var q:=Vector2(n.global_position.x,n.global_position.z); var v:=0.0; var dirv:=Vector2.ZERO
	if p.huye>0:
		p.huye-=dt; v=4.9; dirv=(q-Vector2(pj.x,pj.z)).normalized().rotated(p.lado)
		if p.huye<=0: vuelve(p)
	else:
		if p.a<0: vuelve(p); if p.a<0: suelta(p); p.vivo=false; p.muerto=99; return
		if p.para>0:
			p.para-=dt; n.rotation.y=lerp_angle(n.rotation.y,p.gira,minf(1,dt*2)); p.ac+=dt
			if p.ac>=(0.0 if d<30 else (.05 if d<60 else .2)): n.animar(p.ac,0); p.ac=0
			if p.para<=0: n.postura="quieto"
			return
		var A:=red.pn[p.a]; var B:=red.pn[p.b]; var L:=maxf(.2,A.distance_to(B)); var dr:=(B-A)/L; var obj=B+Vector2(-dr.y,dr.x)*p.lado+p.desv
		if q.distance_to(obj)<.55:
			var de: int=p.a; p.a=p.b; elige(p,de); p.k=0.0
			if p.cruce==0 and randf()<.10: parar(p)
			return
		p.k+=dt; if p.k>L/p.v*2.2+7.0: var de: int=p.a; p.a=p.b; elige(p,de); return      # no llega: cambia de rumbo
		dirv=(obj-q).normalized(); v=p.v; p.desv_t-=dt
		if p.desv_t<0:      # calles sin acera dibujada: se arrima al borde en vez de ir por el centro
			p.desv_t=.6; var c:=red.cerca(q,1); var des:=Vector2.ZERO
			if p.cruce==0 and c[0]>=0 and red.ar[c[0]][10]<5:
				var mu: float=red.ar[c[0]][7]*.5+.45-c[3]
				if mu>0 and mu<4.5:
					var u: Vector2=(q-c[2]).normalized() if c[3]>.15 else Vector2(-dr.y,dr.x)*signf(p.lado+.01)
					if not juego.pared(n.global_position+Vector3(0,.8,0),Vector3(u.x,0,u.y)*(mu+.35)): des=p.desv+u*mu
					else: des=p.desv
			p.desv=p.desv.lerp(des.limit_length(4.0),.6)
		if p.cruce==1:
			for a in juego.trafico.autos:   # no se echa encima de los coches
				if a.v>3 and a.c.global_position.distance_to(n.global_position)<9: v=0
	anda(p,dt,q,dirv,v,d)
func vuelve(p: Dictionary) -> void:
	var q:=Vector2(p.n.global_position.x,p.n.global_position.z); var m:=1e9; var c:=Vector2i((q/Red.C).floor()); p.a=-1
	for x in range(-1,2): for y in range(-1,2):
		for i in red.prej.get(c+Vector2i(x,y),[]): var e: float=red.pn[i].distance_to(q); if e<m and red.psal[i].size(): m=e; p.a=i
	if p.a>=0: p.b=p.a; p.cruce=0; p.k=0.0; p.desv=Vector2.ZERO
## Paso común: esquiva paredes y objetos, pisa el suelo y anima
func anda(p: Dictionary, dt: float, q: Vector2, dirv: Vector2, v: float, d: float) -> void:
	var n: Humano=p.n; p.rodeo=maxf(0,p.rodeo-dt)
	if v>0 and dirv.length()>.1:
		var dv:=dirv
		if p.rol!="" or p.huye>0:
			if p.rodeo>0: dv=dirv.rotated(PI*.5*signf(p.lado+.01))
			elif juego.pared(n.global_position+Vector3(0,.9,0),Vector3(dirv.x,0,dirv.y)*.7): p.lado=-p.lado+randf_range(-.6,.6); p.rodeo=randf_range(.5,1.1); dv=dirv.rotated(PI*.5*signf(p.lado+.01))
			if juego.pared(n.global_position+Vector3(0,.9,0),Vector3(dv.x,0,dv.y)*.55): dv=Vector2.ZERO; p.rodeo=0
		var np:=q+dv*v*dt
		if d<70:
			var c: Array=juego.ciudad.choque_poste(np,.24)
			if c.size(): var u: Vector2=(np-c[0]).normalized(); np+=u*c[1]+Vector2(-u.y,u.x)*signf(Vector2(-u.y,u.x).dot(dirv)+.001)*v*dt*.7
			np=juego.trafico.aparta(np,.24)
		var sube:=0.0 if p.cruce==1 and p.huye<=0 and p.rol=="" else .14
		p.esc=lerpf(p.esc,sube,minf(1,dt*8)); n.global_position=Vector3(np.x,Red.alt(np.x,np.y)+p.esc,np.y); dirv=dv if dv.length()>.1 else dirv
	if dirv.length()>.1: n.rotation.y=lerp_angle(n.rotation.y,atan2(-dirv.x,-dirv.y),minf(1,dt*8))
	p.ac+=dt; var paso:=0.0 if d<30 else (.05 if d<60 else .12)
	if p.ac>=paso: n.animar(p.ac,v); p.ac=0.0
## Policías, enemigos de misión y conductores furiosos
func lucha(p: Dictionary, dt: float, pj: Vector3, d: float) -> void:
	var n: Humano=p.n; var q:=Vector2(n.global_position.x,n.global_position.z); var pv:=Vector2(pj.x,pj.z); var dirv:=(pv-q).normalized(); var v:=0.0
	if p.rol=="furioso":
		p.k-=dt; if p.k<0 or d>28 or juego.muerto_t>0: p.rol=""; p.huye=0.01; n.apunta=0; return
	if p.rol=="enemigo" and p.para>0:      # aún no se ha enterado
		n.animar(dt,0); n.rotation.y=lerp_angle(n.rotation.y,p.gira,minf(1,dt*2))
		if d<p.get("alerta",22.0) and (p.get("ya",false) or juego.despejado(n.global_position+Vector3(0,1.5,0),pj+Vector3(0,1.2,0))): p.para=0.0; n.postura="quieto"; avisa(p)
		return
	if p.poli and juego.estrellas==0: n.apunta=lerpf(n.apunta,0,minf(1,dt*6)); anda(p,dt,q,dirv,0,d); return
	p.ver_t-=dt
	if p.ver_t<0: p.ver_t=.22; p.ver=juego.despejado(n.global_position+Vector3(0,1.5,0),pj+Vector3(0,1.1,0))
	p.golpe=maxf(0,p.golpe-dt); var fuego: bool=p.arma!="" and (not p.poli or juego.estrellas>1)
	var cerca:=(9.0 if fuego else 1.25); var lejos:=34.0
	if fuego and p.ver and d<lejos and d>2.0:
		n.apunta=lerpf(n.apunta,1.0,minf(1,dt*7)); p.tiro-=dt
		if d>cerca+7: v=2.2      # se acerca apuntando
		if p.tiro<0 and n.apunta>.8:
			var A: Dictionary=juego.ARMAS[p.arma]; n.gesto("dispara",1.6); juego.dispara_npc(p,d); p.k+=1
			p.tiro=randf_range(.75,1.5) if p.arma!="subfusil" else (.12 if int(p.k)%4!=0 else randf_range(.9,1.6)); p.golpe=A.cad
	else:
		n.apunta=lerpf(n.apunta,0.0,minf(1,dt*5))
		if d>cerca: v=4.7
		if not p.ver and d>5:      # sin verte: va por las aceras
			p.via_t-=dt
			if p.via_t<0: p.via_t=1.8; p.via=red.apie(q,pv)
			while p.via.size() and p.via[0].distance_to(q)<1.6: p.via.remove_at(0)
			if p.via.size() and d>9: dirv=(p.via[0]-q).normalized()
	if p.poli and juego.estrellas==1 and d<2.0 and not juego.en_coche(): juego.detener(dt)
	elif p.poli and juego.estrellas<=2 and juego.en_coche() and d<3.2 and absf(juego.coche.vel)<1.5: juego.detener(dt*.8)
	elif not fuego and d<1.7 and not juego.en_coche() and not p.poli:
		if p.golpe<=0: p.golpe=randf_range(.9,1.5); p.golpe_t=.30; n.golpe=1
	if p.golpe_t>=0:
		p.golpe_t-=dt; if p.golpe_t<0 and d<1.75 and not juego.en_coche(): juego.hiere(6 if p.rol=="furioso" else 8); Sonido.suena(self,"golpe",pj,-2)
	anda(p,dt,q,dirv,v,d); if v==0 or n.apunta>.3: n.rotation.y=lerp_angle(n.rotation.y,atan2(-(pv-q).x,-(pv-q).y),minf(1,dt*9))
func avisa(p: Dictionary) -> void:
	for o in lista: if o.rol=="enemigo" and o.para>0 and o.n.global_position.distance_to(p.n.global_position)<18: o.para=0.0; o.n.postura="quieto"
## Nadie se mete dentro de nadie
func separa(pj: Vector3) -> void:
	var N:=lista.size(); var ap: bool=not juego.en_coche() and juego.acto.is_empty()
	for i in N:
		var p: Dictionary=lista[i]; if not p.vivo or p.cae>0: continue
		var a: Vector3=p.n.global_position; if absf(a.x-pj.x)+absf(a.z-pj.z)>75: continue
		for k in range(i+1,N):
			var o: Dictionary=lista[k]; if not o.vivo or o.cae>0: continue
			var e: Vector3=a-o.n.global_position; e.y=0; var l:=e.length()
			if l<.62:
				var u:=e/l if l>.02 else Vector3(1,0,0).rotated(Vector3.UP,randf()*TAU); var m:=(.62-l)*.5
				p.n.global_position+=u*m; o.n.global_position-=u*m; a=p.n.global_position
				if p.para<=0 and o.para<=0 and p.rol=="" and o.rol=="": p.n.global_position+=Vector3(-u.z,0,u.x)*.012
		if ap:
			var e:=a-pj; e.y=0; var l:=e.length()
			if l<.58:
				var u:=e/l if l>.02 else Vector3.RIGHT; p.n.global_position+=u*(.58-l)*.8; juego.jug.global_position-=u*(.58-l)*.2
				if juego.jug.v>5.2 and p.golpe<=0 and p.rol=="": p.golpe=1.4; p.n.gesto("impacto"); if p.para>0: p.para=minf(p.para,.6)
func atropello(w: Vector3, fr: Vector3, v: float, an: float, la: float) -> void:
	for p in lista:
		if p.cae>0 or not p.vivo: continue
		var o: Vector3=p.n.global_position-w; var f:=o.dot(fr); var l:=o.dot(fr.cross(Vector3.UP))
		if absf(f)<la*.5+.35 and absf(l)<an*.5+.25: herir(p,v*v*.32,fr*v*.75+Vector3(0,minf(5,v*.28),0)); juego.delito(1.0 if p.vivo else 1.6); Sonido.suena(self,"golpe",w,2); juego.coche.dano(1.5); juego.coche.vel*=.94
func herir(p: Dictionary, n: float, imp: Vector3) -> void:
	if not p.vivo: return
	p.vida-=n; p.para=0.0
	if imp.length()>4.2 or p.vida<=0: p.vel=imp; p.cae=3.2
	if p.vida<=0:
		p.vivo=false; p.cae=1.0; if p.n.arma: p.n.arma.visible=false
		juego.baja(p)
		if p.rol=="": juego.dinero_en(p.n.global_position)
		elif p.arma!="": juego.suelta_arma(p.n.global_position,p.arma)
	else:
		p.n.postura="quieto"; if p.cae<=0: p.n.gesto(["impacto","impacto2"].pick_random())
		if p.rol=="enemigo": avisa(p)
		elif p.rol=="": p.huye=12.0
## Le han dado un puñetazo: unos corren y otros responden
func provoca(p: Dictionary) -> void:
	if p.rol=="" and p.vivo and p.m!="mayor" and randf()<.38: p.rol="furioso"; p.huye=0; p.k=18.0; p.vida=maxf(p.vida,34)
func asustar(w: Vector3, r: float) -> void:
	for p in lista:
		if p.vivo and p.rol=="" and p.n.global_position.distance_to(w)<r: p.huye=randf_range(7,13); p.para=0.0; p.n.postura="quieto"
	for a in juego.trafico.autos: if a.c.global_position.distance_to(w)<r: a.susto=8.0
