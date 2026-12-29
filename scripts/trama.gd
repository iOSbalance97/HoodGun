extends Node3D
## Historia, trabajos, tiendas y sitios donde se puede hacer algo.
var juego; var hechas:=0; var act:={}; var paso:=-1; var est:={}; var tiempo:=0.0; var txt_obj:=""; var dial:=[]; var dial_t:=0.0; var puntos:=[]; var cerca:={}; var faros:=[]; var cad:=0.0; var final_t:=0.0; var final_a:=""; var final_b:=""; var carreras:=0; var fama:={taxi=0,reparto=0,ronda=0}; var repite:=0.0
const CO:=Color(1,.78,.25)
## Cada misión: de quién es, dónde empieza, lo que paga y sus pasos
const M:=[
	{t="Bienvenido al barrio",de="Nico",p=Vector2(-34,38),e=250,s=[
		["habla",[["Nico","¡Hombre, por fin! Cuánto tiempo sin verte por Villa."],["Nico","Hazme un favor: el Rubén del Mercado me debe un paquete."]]],
		["ir",Vector2(-235,92),"Ve al Mercado de Villa",9],
		["habla",[["Rubén","Toma. Y dile a Nico que la próxima venga él."]]],
		["coche","compacto",Vector2(-215,110),"Coge el coche de Rubén"],
		["lleva",Vector2(-30,60),"Lleva el coche a Nico, en la plaza",11],
		["habla",[["Nico","Ni un rasguño. Tú y yo vamos a hacer cosas grandes."]]]]},
	{t="Cuentas pendientes",de="Nico",p=Vector2(-34,38),e=400,s=[
		["habla",[["Nico","Tres listos están pidiendo dinero a los del bar de la estación."],["Nico","Ve y explícales que aquí no se hace eso. Con las manos vale."]]],
		["mata",3,"",Vector2(-262,-255),"Echa a los tres de la estación"],
		["habla",[["Nico","Me han dicho que han salido cojeando. Bien hecho."]]]]},
	{t="El deportivo de Castilla",de="La Mari",p=Vector2(168,-150),e=700,s=[
		["habla",[["La Mari","Me llaman La Mari. Compro coches. No pregunto de quién son."],["La Mari","Hay un deportivo naranja junto a la comisaría. Sí, junto a la comisaría."]]],
		["coche","deportivo",Vector2(560,30),"Roba el deportivo naranja",Color(.85,.24,.02)],
		["huye",2,"Despista a la policía"],
		["lleva",Vector2(420,250),"Llévalo al taller sin destrozarlo",12],
		["habla",[["La Mari","Huele a nuevo. Te llamaré más veces."]]]]},
	{t="Reparto exprés",de="Rubén",p=Vector2(-235,92),e=550,s=[
		["habla",[["Rubén","Cinco pedidos y el repartidor con fiebre. ¿Te haces la ruta?"]]],
		["coche","furgoneta",Vector2(-215,110),"Sube a la furgoneta"],
		["recoge",[Vector2(60,190),Vector2(225,400),Vector2(250,740),Vector2(-30,560),Vector2(-300,300)],"Entrega los pedidos",250.0],
		["habla",[["Rubén","Todos a tiempo. Hasta el del quinto sin ascensor."]]]]},
	{t="Sin frenos en Congosto",de="Jony",p=Vector2(215,770),e=900,s=[
		["habla",[["Jony","¿Tú corres o solo conduces? Una vuelta por Congosto."],["Jony","Si llegas a tiempo, el premio es tuyo."]]],
		["carrera",[Vector2(300,880),Vector2(120,1010),Vector2(-160,900),Vector2(-280,640),Vector2(-60,430),Vector2(220,420),Vector2(330,620),Vector2(230,770)],"Pasa por todos los puntos",165.0],
		["habla",[["Jony","Vale, vale. Corres."]]]]},
	{t="El almacén",de="La Mari",p=Vector2(168,-150),e=1300,s=[
		["habla",[["La Mari","Unos de fuera guardan mercancía detrás del polígono."],["La Mari","Van armados. Pásate antes por la armería, hazme caso."]]],
		["mata",5,"pistola",Vector2(-690,330),"Limpia el almacén"],
		["recoge",[Vector2(-690,330)],"Coge la bolsa",0.0],
		["huye",2,"Despista a la policía"],
		["ir",Vector2(168,-150),"Lleva la bolsa a La Mari",9],
		["habla",[["La Mari","Está todo. Eres de fiar, y eso aquí vale más que el dinero."]]]]},
	{t="Que no se escape",de="Nico",p=Vector2(-34,38),e=1500,s=[
		["habla",[["Nico","El que me vendió anda en un todocamino negro por el Ensanche."],["Nico","Párale el coche. Lo que haya dentro es nuestro."]]],
		["ir",Vector2(1700,1420),"Ve al Ensanche de Vallecas",40],
		["para","todocamino","Destroza el todocamino hasta que pare",Color(.015,.015,.018)],
		["huye",1,"Despista a la policía"],
		["habla",[["Nico","Con esto empezamos a hablar en serio."]]]]},
	{t="Rebajas en La Gavia",de="Jony",p=Vector2(215,770),e=1800,s=[
		["habla",[["Jony","Me han prometido tres maletines en La Gavia y me los quieren colar."],["Jony","Entra, coge los tres y sal cagando leches."]]],
		["mata",4,"pistola",Vector2(2085,1085),"Quítate de en medio a los vigilantes"],
		["recoge",[Vector2(2085,1085),Vector2(1990,1090),Vector2(1935,1000)],"Coge los tres maletines",0.0],
		["huye",3,"Despista a la policía"],
		["lleva",Vector2(215,780),"Vuelve a Congosto en coche",14],
		["habla",[["Jony","Uno para ti. No lo abras en la calle."]]]]},
	{t="La última noche",de="La Mari",p=Vector2(168,-150),e=4000,s=[
		["habla",[["La Mari","Vienen a por el barrio. A por Nico, a por mí y a por ti."],["La Mari","Están juntándose en Santa Eugenia. Esta noche se acaba."]]],
		["ir",Vector2(1020,-490),"Ve a Santa Eugenia",35],
		["mata",6,"subfusil",Vector2(1035,-470),"Acaba con la primera tanda"],
		["mata",5,"escopeta",Vector2(1090,-420),"Llegan más: acaba con ellos"],
		["huye",4,"Despista a la policía"],
		["ir",Vector2(-34,38),"Vuelve a la plaza",12],
		["habla",[["Nico","Se acabó. El barrio vuelve a ser del barrio."],["La Mari","Y tú, lo que quieras que seas. Descansa."]]]]}]
## Sitios fijos con servicio: tipo, nombre, punto
const T:=[["armeria","Armería El Gatillo",Vector2(-118,150)],["armeria","Armería Ensanche",Vector2(1742,1512)],["armeria","Armería Santa Eugenia",Vector2(1105,-392)],
	["taller","Taller Hermanos Pérez",Vector2(420,250)],["taller","Chapa y Pintura La Gavia",Vector2(1880,1330)],["taller","Taller del Puente",Vector2(-520,-120)],
	["ropa","Modas Villa",Vector2(58,-62)],["ropa","Percha Ensanche",Vector2(1600,1330)],
	["piso","Tu piso",Vector2(-72,112)],["piso","Ático del Ensanche",Vector2(1890,1660)],
	["bar","Bar El Chotis",Vector2(120,58)],["bar","Kebab Congosto",Vector2(190,700)],["bar","Bar La Estación",Vector2(-300,-240)]]
func _ready() -> void:
	for x in T: var c: bool=x[0]=="taller"; puntos.append({k=x[0],n=x[1],p=calle(x[2]) if c else juego.acera(Vector3(x[2].x,1,x[2].y)),r=4.5 if c else 2.2,c=c})
	for x in puntos: juego.hud.sitios.append([x.k,x.n,x.p.x,x.p.z])
func calle(p: Vector2) -> Vector3:
	var c: Array=juego.red.cerca(p,2)
	if c[0]<0: return Vector3(p.x,Red.alt(p.x,p.y),p.y)
	var q: Array=juego.red.en(c[0],1,c[1],0); return Vector3(q[0].x,Red.alt(q[0].x,q[0].y),q[0].y)
func pie(p: Vector2) -> Vector3: var a: Vector3=juego.acera(Vector3(p.x,1,p.y)); a.y=Red.alt3(a)+.14; return a
func guarda() -> Dictionary: return {hechas=hechas,carreras=carreras,fama=fama}
func recupera(d: Dictionary) -> void:
	if act.size(): limpia(); act={}; paso=-1
	hechas=d.get("hechas",0); carreras=d.get("carreras",0); fama=d.get("fama",{taxi=0,reparto=0,ronda=0})
var _w:=[]
## Misión que toca (const no se puede tocar: copia con el punto ya puesto en la acera)
func siguiente() -> Dictionary:
	if hechas>=M.size(): return {}
	while _w.size()<=hechas: var m: Dictionary=M[_w.size()].duplicate(); m.w=pie(m.p); m.hist=true; _w.append(m)
	return _w[hechas]
## ------------------------------------------------ bucle
func _physics_process(dt: float) -> void:
	if juego==null or not juego.listo: return
	final_t-=dt; repite-=dt
	if dial.size():
		dial_t-=dt; if dial_t<=0: dial.pop_front(); dial_t=dura(dial[0][1]) if dial.size() else 0.0
	cad-=dt; if cad<=0: cad=.15; busca(); balizas(); contacto()
	if act.size(): sigue(dt)
	if saluda>0 and act.is_empty() and juego.prueba=="":
		saluda-=dt; if saluda<=0 and siguiente().size(): var m:=siguiente(); juego.hud.aviso("%s quiere hablar contigo: busca la ! en el mapa"%m.de,6); if juego.meta==Vector2.INF: marca_meta(m.w,m.de)
func dura(s: String) -> float: return 1.6+s.length()*.048
func busca() -> void:
	cerca={}; var f: Vector3=juego.foco(); var ec: bool=juego.en_coche()
	if juego.muerto_t>0 or juego.acto.size(): return
	if act.is_empty() and not ec and juego.estrellas==0:
		var m:=siguiente(); if m.size() and plano(f,m.w)<2.4: cerca={k="mision",t="Hablar con %s"%m.de}; return
	for p in puntos:
		if p.c==ec and plano(f,p.p)<p.r+(1.5 if ec else 0.0):
			cerca={k=p.k,n=p.n,t={armeria="Comprar armas",taller="Reparar y pintar",ropa="Cambiar de ropa",piso="Dormir y guardar",bar="Comer algo"}[p.k]}; return
	if ec and act.is_empty() and absf(juego.coche.vel)<4 and juego.estrellas==0:
		if juego.coche.clase==1: cerca={k="taxi",t="Hacer de taxista"}
		elif juego.coche.clase==2: cerca={k="ronda",t="Hacer una ronda"}
		elif juego.coche.tipo=="furgoneta": cerca={k="reparto",t="Repartir paquetes"}
func plano(a: Vector3, b: Vector3) -> float: return Vector2(a.x-b.x,a.z-b.z).length()
func accion() -> void:
	if cerca.is_empty(): return
	match cerca.k:
		"mision": empieza(siguiente())
		"armeria": abre("armeria",cerca.n)
		"ropa": abre("ropa",cerca.n)
		"bar": abre("bar",cerca.n)
		"piso": duerme()
		"taller": abre("taller",cerca.n)
		"taxi": taxi()
		"reparto": reparto()
		"ronda": ronda()
## ------------------------------------------------ misiones
func empieza(m: Dictionary) -> void:
	act=m; paso=-1; est={}; juego.sin_buscar(); final_a=m.t; final_b="Misión"; final_t=3.2; Sonido.suena(self,"punto",juego.foco(),-2); juego.hud.msj_t=0
	if con.size():      # os miráis y la cámara os coge de lado
		var o: Vector3=con.n.global_position-juego.jug.global_position; var g:=atan2(-o.x,-o.z); juego.jug.cuerpo.rotation.y=g; juego.jug.velocity=Vector3.ZERO; con.gira=g+PI; var tw:=create_tween(); tw.tween_property(juego,"cam_y",juego.cam_y+wrapf(g+.75-juego.cam_y,-PI,PI),.6).set_trans(Tween.TRANS_SINE); juego.cam_quieta=5.0
	avanza()
func di(l: Array) -> void: dial=l.duplicate(true); dial_t=dura(dial[0][1]) if dial.size() else 0.0
func marca_meta(p: Vector3, n: String) -> void: juego.meta_n=n; juego.meta=Vector2(p.x,p.z); juego.camino=juego.red.ruta(Vector2(juego.foco().x,juego.foco().z),juego.meta)
func quita_meta() -> void: juego.meta=Vector2.INF; juego.camino.clear(); juego.meta_n=""
func avanza() -> void:
	paso+=1; quita_meta(); tiempo=0.0; est.erase("p"); txt_obj=""
	if paso>=act.s.size(): gana(); return
	if paso>0 and act.s[paso-1][0]!="habla": Sonido.suena(self,"punto",juego.foco(),-4)
	var s: Array=act.s[paso]; est.ini=true
	match s[0]:
		"habla": di(s[1])
		"ir": est.p=pie(s[1]); txt_obj=s[2]; est.r=s[3]; marca_meta(est.p,s[2])
		"coche":
			var w:=calle(s[2]); var c: Coche=juego.trafico.nuevo(s[1],s[4] if s.size()>4 else Color(.62,.66,.70),0); var q: Array=juego.red.cerca(s[2],2); var d: Array=juego.red.en(q[0],1,q[1],0); var de:=Vector2(-d[1].y,d[1].x)
			w=Vector3(d[0].x+de.x*1.2,0,d[0].y+de.y*1.2); w.y=Red.alt3(w); c.global_position=w; c.rotation.y=atan2(-d[1].x,-d[1].y); c.suelo_n=w.y; juego.trafico.sueltos.append(c); c.set_meta("mision",true); est.coche=c; est.p=w; txt_obj=s[3]; marca_meta(w,s[3])
		"lleva":
			est.p=calle(s[1]); est.r=s[3]; txt_obj=s[2]; marca_meta(est.p,s[2])
			if not is_instance_valid(est.get("coche")) : est.coche=null
		"mata":
			est.p=pie(s[3]); est.mal=[]; txt_obj=s[4]; marca_meta(est.p,s[4]); est.creados=false
		"recoge","carrera":
			est.l=[]; for x in s[1]: est.l.append(calle(x) if s[0]=="carrera" or s[1].size()>3 else pie(x))
			txt_obj=s[2]; tiempo=s[3]; est.reloj=s[3]>0; est.tot=est.l.size(); est.p=est.l[0]; marca_meta(est.p,s[2])
			if s[0]=="carrera": est.sale=false
		"huye": txt_obj=s[2]; if juego.poli_on: juego.calor=[0,1.0,2.4,3.8,5.0][s[1]]; juego.estrellas=s[1]; juego.sin_ver=0
		"para": prepara_huida(s)
func prepara_huida(s: Array) -> void:
	txt_obj=s[2]; var f: Vector3=juego.foco(); var l: Array=juego.red.aristas_en(Vector2(f.x,f.z),2); var m:=1e9; var o:=-1
	for a in l:
		if juego.red.lon[a]<60 or juego.red.ar[a][10]>=5: continue
		var q: Vector2=juego.red.en(a,1,20,0)[0]; var d:=absf(q.distance_to(Vector2(f.x,f.z))-75); if d<m: m=d; o=a
	if o<0: avanza(); return
	var q: Array=juego.red.en(o,1,20,0); var c: Coche=juego.trafico.nuevo(s[1],s[3],0); c.global_position=Vector3(q[0].x,Red.alt(q[0].x,q[0].y),q[0].y); c.rotation.y=atan2(-q[1].x,-q[1].y); c.suelo_n=c.global_position.y; c.set_meta("mision",true)
	juego.trafico.autos.append({c=c,a=o,s=1,d=20.0,ca=0,v=9.0,pol=false,ruta=PackedVector2Array(),ir=0,tr=0.0,par=0.0,sal=Vector2.ZERO,mz=0.0,susto=1e9,bajado=false,huido=true}); est.coche=c; est.lejos=0.0
func sigue(dt: float) -> void:
	var s: Array=act.s[paso]; var f: Vector3=juego.foco()
	if est.get("reloj",false) and tiempo>0 and (s[0]!="carrera" or est.sale):
		tiempo-=dt; if tiempo<=0: pierde("Se acabó el tiempo"); return
	match s[0]:
		"habla": if dial.is_empty(): avanza()
		"ir": if plano(f,est.p)<est.r and (est.r>20 or not juego.en_coche() or absf(juego.coche.vel)<3): avanza()
		"coche":
			if not is_instance_valid(est.coche) or est.coche.quemado: pierde("El coche ha quedado destrozado"); return
			est.p=est.coche.global_position; if juego.coche==est.coche: avanza()
		"lleva":
			var c=est.get("coche")
			if c!=null:
				if not is_instance_valid(c) or c.quemado: pierde("El coche ha quedado destrozado"); return
				if juego.coche!=c: est.p2=c.global_position; txt_obj="Vuelve al coche"; return
			est.erase("p2"); txt_obj=s[2] if juego.en_coche() else "Consigue un coche"
			if juego.en_coche() and plano(f,est.p)<est.r*.5 and absf(juego.coche.vel)<1.5:
				if juego.estrellas>0: txt_obj="Quítate antes a la policía"; return
				if c!=null: juego.subir_bajar(); c.remove_meta("mision"); est.coche=null
				avanza()
		"mata":
			if not est.creados:
				if plano(f,est.p)<75: crea_malos(s)
				return
			var v:=0; for p in est.mal: if p.vivo: v+=1
			txt_obj="%s  ·  quedan %d"%[s[4],v]; if v==0: avanza()
		"recoge","carrera":
			if s[0]=="carrera":
				if not juego.en_coche(): txt_obj="Súbete a un coche para correr"; return
				txt_obj="%s  ·  %d/%d"%[s[2],est.tot-est.l.size(),est.tot]; if not est.sale and absf(juego.coche.vel)>2: est.sale=true
			else: txt_obj="%s  ·  %d/%d"%[s[2],est.tot-est.l.size(),est.tot] if est.tot>1 else s[2]
			if plano(f,est.l[0])<(9.0 if s[0]=="carrera" else (6.5 if juego.en_coche() else 2.2)) and (s[0]=="carrera" or not juego.en_coche() or absf(juego.coche.vel)<4):
				est.l.pop_front(); Sonido.suena(self,"punto",f,-3)
				if est.l.is_empty(): avanza()
				else: est.p=est.l[0]; marca_meta(est.p,s[2])
		"huye": if juego.estrellas<=0: avanza()
		"para":
			var c=est.coche; if not is_instance_valid(c): pierde("Se ha escapado"); return
			est.p=c.global_position; est.lejos=est.lejos+dt if plano(f,c.global_position)>190 else 0.0
			if est.lejos>12: pierde("Se ha escapado"); return
			if fmod(juego.reloj_s,1.0)<dt: marca_meta(est.p,s[2])
			if c.quemado or c.vida<45:
				if not c.quemado: juego.gente.conductor(c); juego.trafico.sacar(c)
				c.remove_meta("mision"); avanza()
func crea_malos(s: Array) -> void:
	est.creados=true; var l: Array=juego.red.prej.get(Vector2i((Vector2(est.p.x,est.p.z)/Red.C).floor()),[]).duplicate(); l.shuffle(); var pu:=[]
	for a in l: var q: Vector2=juego.red.pn[a]; if q.distance_to(Vector2(est.p.x,est.p.z))<26: pu.append(q)
	for i in s[1]:
		var b: Vector2=pu[i%pu.size()] if pu.size() else Vector2(est.p.x,est.p.z); b+=Vector2(randf_range(.5,1.6),0).rotated(randf()*TAU); var ar: String=s[2]
		if ar=="escopeta" and i%2==1: ar="pistola"
		if ar=="subfusil" and i%3!=0: ar="pistola"
		est.mal.append(juego.gente.enemigo(Vector3(b.x,Red.alt(b.x,b.y)+.14,b.y),ar,45.0 if ar=="" else 70.0))
func baja(_p: Dictionary) -> void: pass
func limpia() -> void:
	for p in est.get("mal",[]): if p.vivo: p.mision=false; p.rol=""; p.huye=8.0; if p.n.arma: p.n.arma.visible=false
	for a in juego.trafico.autos: if a.get("huido",false): a.susto=0.0; a.huido=false
	var c=est.get("coche"); if c!=null and is_instance_valid(c) and c.has_meta("mision"): c.remove_meta("mision")
	est={}; quita_meta(); txt_obj=""; tiempo=0
func gana() -> void:
	var e: int=act.e; var hist: bool=act.has("hist"); limpia(); if hist: hechas+=1; final_a="MISIÓN SUPERADA"
	else: final_a="TRABAJO HECHO"
	if act.has("al"): fama[act.al]=int(fama.get(act.al,0))+1
	final_b="%s   +%d €"%[act.t,e]; final_t=5.0; act={}; paso=-1; juego.dinero+=e; Sonido.suena(self,"logro",juego.foco(),2); juego.guarda()
	if hist and hechas<M.size(): var m:=siguiente(); juego.hud.aviso("%s quiere hablar contigo"%m.de,6)
func pierde(por: String) -> void:
	if act.is_empty(): return
	final_a="MISIÓN FALLIDA" if act.has("hist") else "TRABAJO PERDIDO"; final_b=por; final_t=4.5; limpia(); act={}; paso=-1; dial.clear(); Sonido.suena(self,"fallo",juego.foco(),0)
## ------------------------------------------------ trabajos que se repiten
func punto_azar(a: float, b: float) -> Vector2:
	var f: Vector3=juego.foco()
	for i in 60:
		var q:=Vector2(f.x,f.z)+Vector2(randf_range(a,b),0).rotated(randf()*TAU); var c: Array=juego.red.cerca(q,1); if c[0]>=0 and juego.red.ar[c[0]][10]<5 and c[3]<60 and juego.red.ar[c[0]][10]>0: return c[2]
	return Vector2(f.x,f.z)+Vector2(a,0)
func taxi() -> void:
	var a:=punto_azar(120,320); var b:=a; for i in 20: b=punto_azar(350,1100); if a.distance_to(b)>300: break
	var d:=a.distance_to(b); act={t="Carrera de taxi",e=int(35+d*.16+fama.taxi*4),al="taxi",s=[["recoge",[a],"Recoge al cliente",0.0],["habla",[["Cliente",["Buenas, con prisa pero sin matarnos.","¿Tiene cambio de cincuenta?","Al barrio, que llego tarde.","Por la avenida, que hay menos semáforos."].pick_random()]]],["recoge",[b],"Lleva al cliente a su destino",35.0+d*.17]]}; arranca_trabajo()
func reparto() -> void:
	var l:=[]; var d:=0.0; var u:=Vector2(juego.foco().x,juego.foco().z)
	for i in 4+mini(3,int(fama.reparto)): var q:=punto_azar(120,520); l.append(q); d+=q.distance_to(u); u=q
	act={t="Reparto de paquetes",e=60+l.size()*28,al="reparto",s=[["recoge",l,"Entrega los paquetes",40.0+d*.19]]}; arranca_trabajo()
func ronda() -> void:
	act={t="Ronda de barrio",e=260+int(fama.ronda)*40,al="ronda",s=[["mata",mini(6,2+int(fama.ronda)),"" if fama.ronda<2 else "pistola",punto_azar(160,420),"Pon orden"]]}; arranca_trabajo()
func arranca_trabajo() -> void: paso=-1; est={}; final_a=act.t; final_b="Trabajo"; final_t=2.6; Sonido.suena(self,"punto",juego.foco(),-2); avanza()
## ------------------------------------------------ tiendas
func abre(k: String, n: String) -> void:
	if juego.estrellas>0 and k!="taller": juego.hud.aviso("Con la policía detrás no te abren",2); return
	juego.hud.tienda={k=k,n=n}; juego.sel=0; juego.pausa(true); filas()
func cierra() -> void: juego.hud.tienda={}; juego.pausa(false); juego.guarda()
func filas() -> void:
	var o:=[]; var A: Dictionary=juego.ARMAS
	match juego.hud.tienda.k:
		"armeria":
			for a in juego.ORDEN:
				if a=="puno": continue
				if not juego.tengo.has(a): o.append([A[a].n,A[a].pre,"arma:"+a,a])
				elif A[a].has("mpre"): o.append(["%s  ·  %d balas"%[A[a].n,A[a].mcan],A[a].mpre,"muni:"+a,a])
			o.append(["Chaleco antibalas",200 if juego.escudo<99 else -1,"chaleco","escudo"])
		"bar": o=[["Caña y tapa",4,"come:15","corazon"],["Bocata de calamares",8,"come:45","corazon"],["Menú del día",13,"come:100","corazon"]]
		"ropa": for i in juego.ROPA.size(): o.append([juego.ROPA[i][0],35 if i!=juego.ropa else -1,"ropa:%d"%i,"corazon"])
		"taller":
			var c: Coche=juego.coche; if c==null: cierra(); return
			o=[["Reparar",int(30+(100-c.vida)*3.2) if c.vida<99 else -1,"repara","subir"],["Pintar y cambiar matrícula",90,"pinta","subir"],["Ajustar el motor  ·  corre más",650 if not c.has_meta("motor") else -1,"motor","subir"]]
	juego.hud.tienda.f=o
func compra(id: String) -> void:
	if id=="cerrar": cierra(); return
	for x in juego.hud.tienda.f:
		if x[2]!=id: continue
		if x[1]<0: return
		if juego.dinero<x[1]: juego.hud.aviso("No te llega el dinero",1.5); Sonido.suena(self,"sinbala",juego.foco(),0); return
		juego.dinero-=x[1]; Sonido.suena(self,"dinero",juego.foco(),0); var v:=id.get_slice(":",1)
		match id.get_slice(":",0):
			"arma": juego.tengo[v]=true; if juego.ARMAS[v].has("carg"): juego.muni[v]=int(juego.muni.get(v,0))+int(juego.ARMAS[v].carg)*2; juego.en_carg[v]=juego.ARMAS[v].carg
			"muni": juego.muni[v]=int(juego.muni.get(v,0))+int(juego.ARMAS[v].mcan)
			"chaleco": juego.escudo=100.0
			"come": juego.jug.vida=minf(100,juego.jug.vida+float(v))
			"ropa": juego.viste(int(v)); if juego.estrellas>0 and juego.estrellas<=2 and juego.pierde: juego.sin_buscar()
			"repara": juego.coche.arregla()
			"pinta":
				juego.coche.pinta(Ciudad.PINT.pick_random())
				if juego.estrellas>0 and juego.sin_ver>1.5: juego.sin_buscar(); juego.hud.aviso("Ya no buscan este coche",3)
			"motor": juego.coche.set_meta("motor",true)
		if id.begins_with("arma:") and juego.mano=="puno": juego.coge(v)
		filas(); return
func duerme() -> void:
	if juego.estrellas>0: juego.hud.aviso("Con la policía detrás, no",2); return
	if act.size(): juego.hud.aviso("Termina antes lo que tienes entre manos",2); return
	juego.hud.funde(); await get_tree().create_timer(.55).timeout
	juego.hora=fmod(juego.hora+8,24); juego.jug.vida=100; juego.guarda(); juego.hud.aviso("Has descansado. Partida guardada",3)
## La persona con la que se habla: está en su sitio de verdad y te mira
var con:={}; var con_de:=""; var saluda:=4.0
const PINTA:={"Nico":["hombre",Color(.08,.16,.30),Color(.05,.05,.06),Color(.72,.50,.38),Color(.04,.03,.02)],"La Mari":["mujer",Color(.42,.05,.10),Color(.03,.03,.035),Color(.76,.55,.44),Color(.20,.05,.03)],"Rubén":["hombre_verano",Color(.60,.58,.54),Color(.12,.16,.24),Color(.60,.38,.26),Color(.02,.02,.02)],"Jony":["hombre_verano",Color(.55,.30,.02),Color(.05,.05,.06),Color(.70,.48,.36),Color(.35,.22,.08)]}
func contacto() -> void:
	var quien:=""; var w:=Vector3.ZERO; var f: Vector3=juego.foco()
	if act.is_empty():
		var m:=siguiente(); if m.size(): quien=m.de; w=m.w
	elif act.has("de") and act.s[paso][0]=="habla": quien=act.s[paso][1][0][0]; w=f if con.is_empty() else con.n.global_position
	if con.size() and (con_de!=quien or not con.vivo or con.cae>0 or con.n.global_position.distance_to(f)>95 or con.huye>0):
		if quien!="" or con.n.global_position.distance_to(f)>25 or not con.vivo or con.huye>0: con.mision=false; con.para=minf(con.para,.2); con.n.postura="quieto"; con={}
	if con.is_empty() and quien!="" and PINTA.has(quien) and plano(w,f)<80 and juego.estrellas==0 and act.is_empty():
		var c: Array=PINTA[quien]; con=juego.gente.nace(c[0],w); con_de=quien; con.a=0; con.mision=true; con.para=1e9; con.n.postura="cruzado"; con.gira=randf()*TAU; con.n.color(c[1],c[2],c[3],c[4])
	if con.size():
		var o: Vector3=f-con.n.global_position; if o.length()<9: con.gira=atan2(-o.x,-o.z)
		con.n.postura="habla" if act.size() and dial.size() and dial[0][0]==con_de else "cruzado"
## ------------------------------------------------ balizas de luz
func balizas() -> void:
	var q:=[]; var f: Vector3=juego.foco()
	if act.size():
		if est.has("p2"): q.append([est.p2,Color(.35,.75,1),1.6])
		elif est.has("p") and act.s[paso][0]!="para": q.append([est.p,CO,4.5 if act.s[paso][0] in["lleva","carrera"] or juego.en_coche() else 1.3])
		elif est.has("p"): q.append([est.p+Vector3(0,2.2,0),Color(1,.3,.2),.5])
	else:
		var m:=siguiente(); if m.size() and juego.estrellas==0: q.append([m.w,CO,1.2])
	for p in puntos: if plano(p.p,f)<90: q.append([p.p,{armeria=Color(1,.35,.25),taller=Color(.4,.8,1),ropa=Color(.9,.5,1),piso=Color(.4,1,.55),bar=Color(1,.65,.3)}[p.k],3.2 if p.c else .85])
	while faros.size()<q.size():
		var b:=MeshInstance3D.new(); var c:=CylinderMesh.new(); c.top_radius=1; c.bottom_radius=1; c.height=1; c.cap_top=false; c.cap_bottom=false; c.radial_segments=28; b.mesh=c; var s:=ShaderMaterial.new(); s.shader=load("res://shaders/baliza.gdshader"); b.material_override=s; b.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(b); faros.append(b)
	for i in faros.size():
		faros[i].visible=i<q.size() and plano(q[mini(i,q.size()-1)][0],f)<260 if q.size() else false
		if faros[i].visible: var w: Vector3=q[i][0]; faros[i].global_position=Vector3(w.x,maxf(w.y,Red.alt3(w))+1.1,w.z); faros[i].scale=Vector3(q[i][2],2.2,q[i][2]); faros[i].material_override.set_shader_parameter("color",q[i][1])
