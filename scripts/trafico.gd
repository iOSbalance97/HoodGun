class_name Trafico extends Node3D
## Tráfico por los carriles reales, taxis y patrullas.
var red: Red; var ciudad: Ciudad; var juego; var autos:=[]; var tope:=22; var t:=0.0; var sueltos:=[]
func nuevo(tipo: String, col: Color, k: int) -> Coche:
	var c:=Coche.new().crear(tipo,col,k,ciudad,juego); add_child(c); return c
func _physics_process(dt: float) -> void:
	if juego==null or not juego.listo: return
	var pj: Vector3=juego.foco(); t-=dt
	if t<0:
		t=.25; var civ:=0; var pol:=0
		for i in range(autos.size()-1,-1,-1):
			var a: Dictionary=autos[i]; var d: float=a.c.global_position.distance_to(pj)
			if d>(330.0 if not a.pol else 420.0)+(600.0 if a.get("huido",false) else 0.0) or a.c.conductor!=null: 
				if a.c.conductor==null: a.c.queue_free()
				autos.remove_at(i); continue
			if a.get("fuera",false): autos.remove_at(i); sueltos.append(a.c); continue
			if a.pol: pol+=1
			else: civ+=1
		if civ<int(tope*densidad()): sembrar(pj,false)
		if pol<mini(int(juego.estrellas)*2 if juego.estrellas<4 else 8,8): sembrar(pj,true)
		for i in range(sueltos.size()-1,-1,-1):
			var c: Coche=sueltos[i]
			if not is_instance_valid(c): sueltos.remove_at(i)
			elif c.conductor==null and not c.has_meta("mision") and c.global_position.distance_to(pj)>220: c.queue_free(); sueltos.remove_at(i)
	for a in autos: mover(a,dt,pj)
	for c in sueltos: if is_instance_valid(c) and c.conductor==null: c.inercia(dt); c.pita(dt)
## Menos coches de madrugada, más en hora punta
func densidad() -> float:
	var h: float=juego.hora
	if h<6: return .35
	if h<7.5 or h>22.5: return .6
	return 1.15 if (h>7.5 and h<9.5) or (h>17.5 and h<20) else .95
func sembrar(pj: Vector3, pol: bool) -> void:
	var p:=Vector2(pj.x,pj.z); var l:=red.aristas_en(p,3); if l.is_empty(): return
	for n in 10:
		var a: int=l.pick_random(); var e: Array=red.ar[a]
		if red.lon[a]<14 or (e[10]==5 and randf()<.85): continue
		var s:=1 if e[3]==1 or randf()<.5 else -1; var d:=randf()*red.lon[a]; var ca:=randi()%4; var q:=red.en(a,s,d,ca); var w:=Vector3(q[0].x,red.cota(a,s,d,q[0]),q[0].y); var dd:=w.distance_to(pj)
		if dd<(70 if pol else 95) or dd>(170 if pol else 290) or (dd<(90 if pol else 190) and juego.ve(w)): continue
		var libre:=true
		for o in autos: if o.c.global_position.distance_to(w)<11: libre=false; break
		if not libre: continue
		var tx:=not pol and randf()<.09; if pol: 
			var r:=red.ruta(q[0],p,true); if r.size()<2: continue
		var c:=nuevo("berlina" if pol or tx else (Ciudad.COCHES[randi()%5] if randf()<.93 else "deportivo"),Ciudad.PINT.pick_random(),2 if pol else (1 if tx else 0))
		c.global_position=w; c.rotation.y=atan2(-q[1].x,-q[1].y); c.suelo_n=w.y
		if pol and red.ar[a][3]==0 and Vector2(q[1]).dot((p-q[0]).normalized())<0: c.rotation.y+=PI
		autos.append({c=c,a=a,s=s,d=d,ca=ca,v=5.0,pol=pol,ruta=PackedVector2Array(),ir=0,tr=0.0,par=0.0,sal=Vector2.ZERO,mz=0.0,susto=0.0,bajado=false})
		if pol: c.sirena(true)
		return
func mover(a: Dictionary, dt: float, pj: Vector3) -> void:
	var c: Coche=a.c
	if c.quemado or a.get("fuera",false): return
	if c.inercia(dt):      # tras un golpe vuelve a su carril poco a poco; algunos se bajan a pedir explicaciones
		a.par=maxf(a.par,1.6); a.sal=Vector2(c.global_position.x,c.global_position.z); a.mz=1.0; a.v=0.0; a.golpe=true; return
	if a.get("golpe",false):
		a.golpe=false
		if not a.pol and juego.estrellas<2 and c.global_position.distance_to(pj)<30 and randf()<(.45 if c.vida<92 else .15): a.sale=1.0
		else: a.susto=6.0 if c.vida<70 else 0.0
	if a.get("sale",0.0)>0:
		a.sale-=dt
		if a.sale<=0: juego.gente.conductor(c,true); a.fuera=true
		return
	if a.pol and juego.estrellas>0: perseguir(a,dt,pj); return
	if a.pol: c.sirena(false); a.pol=false; var r:=red.cerca(Vector2(c.global_position.x,c.global_position.z),2); if r[0]>=0: a.a=r[0];a.d=r[1];a.s=1
	var e: Array=red.ar[a.a]; var vm: float=e[9]/3.6*(1.35 if a.susto>0 else .92); a.susto=maxf(0,a.susto-dt); a.par=maxf(0,a.par-dt)
	var q:=red.en(a.a,a.s,a.d,a.ca); var fr:=Vector2(-c.global_basis.z.x,-c.global_basis.z.z); var yo:=Vector2(c.global_position.x,c.global_position.z)
	var hueco:=99.0; a.quieto=a.get("quieto",0.0)+dt if a.v<.15 and a.par<=0 else 0.0
	if a.quieto>28 and c.global_position.distance_to(pj)>45 and not juego.ve(c.global_position): c.global_position.x+=9999; return      # nudo sin salida, fuera de la vista
	for o in autos:
		if o==a: continue
		hueco=minf(hueco,delante(yo,fr,o.c.global_position,c.larg*.5+2.6))
	for o in sueltos: if is_instance_valid(o): hueco=minf(hueco,delante(yo,fr,o.global_position,c.larg*.5+2.6))
	hueco=minf(hueco,delante(yo,fr,pj,c.larg*.5+(2.8 if juego.en_coche() else .9)))
	if a.susto<=0: for h in juego.gente.lista: if h.vivo and h.n.visible: hueco=minf(hueco,delante(yo,fr,h.n.global_position,c.larg*.5+.8))
	var fin: float=red.lon[a.a]-a.d
	if e[11]==1 and fin<30 and fin>5 and a.susto<=0:   # semáforos sincronizados con los que se ven
		var az:=atan2(q[1].x,q[1].y); var f:=fmod(juego.reloj_s/36.0+(.5 if absf(sin(az))>.707 else 0.0),1.0)
		if f>.46: hueco=minf(hueco,fin-6.0)
	if fin<14: vm=minf(vm,7.5)
	var ob:=clampf((hueco-.8)*1.1,0,vm) if hueco<vm*2.0 else vm
	if a.par>0: ob=0
	var fren: bool=ob<a.v-.6; a.v=move_toward(a.v,ob,(9.5 if fren else 3.0)*dt)
	if a.v<.05 and hueco<4 and randf()<dt*.12: Sonido.suena(self,"claxon",c.global_position,-8)
	a.d+=a.v*dt
	if a.d>=red.lon[a.a]: siguiente(a)
	q=red.en(a.a,a.s,a.d,a.ca); var obj: Vector2=q[0]
	if a.mz>0: a.mz=maxf(0,a.mz-a.v*dt/9.0); a.sal+=fr*a.v*dt; obj=obj.lerp(a.sal,smoothstep(0,1,a.mz))
	var d2:=obj-yo; var dd:=d2 if d2.length()>.02 else fr*.01
	var ang:=atan2(-lerpf(dd.x,q[1].x,.5),-lerpf(dd.y,q[1].y,.5)) if a.mz>0 else atan2(-q[1].x,-q[1].y)
	var g:=wrapf(ang-c.rotation.y,-PI,PI); if a.v>.2: c.rotation.y+=g*minf(1,dt*(2.2+a.v*.45))
	var y:=red.cota(a.a,a.s,a.d,obj); if red.ar[a.a].size()<13: c.postura(dt,Red.alt(obj.x+fr.x*1.35,obj.y+fr.y*1.35),Red.alt(obj.x-fr.x*1.35,obj.y-fr.y*1.35))
	else: c.postura(dt,red.cota(a.a,a.s,a.d+1.35,obj+fr*1.35),red.cota(a.a,a.s,a.d-1.35,obj-fr*1.35))
	c.global_position=Vector3(obj.x,lerpf(c.global_position.y,y,minf(1,dt*14)),obj.y); c.rodar(dt,a.v,clampf(g*1.5,-.5,.5)); c.vel=a.v; c.velocity=Vector3(fr.x,0,fr.y)*a.v
	a.tr-=dt
	if a.tr<0: a.tr=.3; c.luces(1.0 if juego.noche>.35 else 0.0,1.0 if fren or a.v<.1 else 0.0)
func delante(yo: Vector2, fr: Vector2, o: Vector3, m: float) -> float:
	var d:=Vector2(o.x,o.z)-yo; var f:=d.dot(fr)
	if f<0 or f>45: return 99.0
	return f-m if absf(d.x*fr.y-d.y*fr.x)<1.55 else 99.0
func siguiente(a: Dictionary) -> void:
	var n: int=red.ar[a.a][1] if a.s>0 else red.ar[a.a][0]; var op:=[]; var dv: Vector2=red.en(a.a,a.s,red.lon[a.a],0)[1]
	for s in red.sal[n]:
		if s[0]==a.a: continue
		var dn: Vector2=red.en(s[0],s[1],0,0)[1]; var w:=1.0+maxf(0,dv.dot(dn))*2.5
		if dv.dot(dn)<-.75: w=.05
		if red.ar[s[0]][10]==5: w*=.12
		op.append([s,w])
	a.sal=Vector2(a.c.global_position.x,a.c.global_position.z); a.mz=1.0
	if op.is_empty():
		if red.ar[a.a][3]==1: a.c.global_position.y=-50; a.d=0; a.c.global_position.x+=9999; return
		a.s=-a.s; a.d=0; return
	var tot:=0.0
	for o in op: tot+=o[1]
	var r:=randf()*tot
	for o in op:
		r-=o[1]
		if r<=0: a.d=0.0; a.a=o[0][0]; a.s=o[0][1]; return
	a.d=0.0; a.a=op[0][0][0]; a.s=op[0][0][1]
func perseguir(a: Dictionary, dt: float, pj: Vector3) -> void:
	var c: Coche=a.c; c.sirena(true); c.parpadeo(); var yo:=Vector2(c.global_position.x,c.global_position.z); var p:=Vector2(pj.x,pj.z); var d:=yo.distance_to(p); a.tr-=dt
	if a.tr<=0:
		a.tr=1.6; a.ir=1
		if d>38: a.ruta=red.ruta(yo,p,true)
		var k:=0; var m:=1e9
		for i in mini(a.ruta.size(),14): if a.ruta[i].distance_to(yo)<m: m=a.ruta[i].distance_to(yo);k=i
		a.ir=k+1; if k+1<a.ruta.size() and (a.ruta[k+1]-a.ruta[k]).dot(yo-a.ruta[k])<-2: a.ir=k
	var obj:=p
	if d>38 and a.ir<a.ruta.size():
		obj=a.ruta[a.ir]; while a.ir<a.ruta.size()-1 and yo.distance_to(a.ruta[a.ir])<8: a.ir+=1
	var fr:=Vector2(-c.global_basis.z.x,-c.global_basis.z.z); var ang:=wrapf(atan2(-(obj-yo).x,-(obj-yo).y)-c.rotation.y,-PI,PI)
	c.dir=clampf(-ang*1.8,-1,1); var quiero:=26.0 if absf(ang)<.3 else (12.0 if absf(ang)<.9 else 6.0)
	if d>38 and yo.distance_to(obj)<18: quiero=minf(quiero,13)
	if not juego.en_coche() and d<13: quiero=0
	if a.par>0:
		a.par-=dt; c.gas=0; c.freno=1; c.dir=-c.dir
	else: c.gas=clampf((quiero-c.vel)*.3,0,1); c.freno=clampf((c.vel-quiero)*.2,0,1)
	a.mz+=dt; c.fantasma=d>40
	if a.mz>1.6:
		a.mz=0
		if yo.distance_to(a.sal)<1.6 and quiero>0 and a.par<=0: a.par=1.2; a.susto+=1
		a.sal=yo
		if a.susto>3 and d>45 and not juego.ve(c.global_position): c.global_position.x+=9999
	if c.vel<0 and a.par<=0: c.vel=move_toward(c.vel,0,14*dt)
	c.conducir(dt)
	if d<17 and absf(c.vel)<2 and not a.bajado and (not juego.en_coche() or juego.coche.vel<3): a.bajado=true; juego.gente.agente(c.global_position+c.global_basis.x*-1.6); juego.gente.agente(c.global_position+c.global_basis.x*1.6)
## Convierte un coche aparcado (dibujo) en un coche de verdad
func de_aparcado(ap: Array) -> Coche:
	ciudad.quitar(ap); var q:=String(ap[1]); var k:=1 if q=="taxi" else (2 if q=="patrulla" else 0); var c:=nuevo("familiar" if k==1 else ("todocamino" if k==2 else Ciudad.COCHES[int(q.substr(5))]),Color(ap[4].r,ap[4].g,ap[4].b),k)
	c.global_transform=Transform3D(Basis(Vector3.UP,atan2(ap[3].basis.z.x,ap[3].basis.z.z)),ap[3].origin); c.suelo_n=ap[3].origin.y; sueltos.append(c); return c
func sacar(c: Coche) -> void:
	for i in autos.size(): if autos[i].c==c: autos.remove_at(i); break
	if not sueltos.has(c): sueltos.append(c)
func cercano(p: Vector3, r: float) -> Coche:
	var m:=r; var o: Coche=null
	for c in get_children(): if c is Coche and not c.quemado and c.global_position.distance_to(p)<m: m=c.global_position.distance_to(p); o=c
	return o
## Saca un círculo de dentro de los coches de verdad (parados o en marcha)
func aparta(p: Vector2, r: float) -> Vector2:
	for c in get_children():
		if not (c is Coche): continue
		var o:=Vector2(c.global_position.x,c.global_position.z); if absf(o.x-p.x)+absf(o.y-p.y)>5.5: continue
		var u:=(p-o).rotated(c.rotation.y); var a: float=c.anc*.5; var b: float=c.larg*.5
		if absf(u.x)<a+r and absf(u.y)<b+r:
			if a+r-absf(u.x)<b+r-absf(u.y): u.x=(a+r)*(signf(u.x) if u.x!=0 else 1.0)
			else: u.y=(b+r)*(signf(u.y) if u.y!=0 else 1.0)
			p=o+u.rotated(-c.rotation.y)
	return p
