class_name Hud extends Control
## Pantalla de juego: minimapa redondo, estado, móvil con GPS, mandos táctiles con iconos, mapa y menú.
var juego; var red: Red; var f: Font; var fb: Font; var dedos:={}; var palo:=Vector2.ZERO; var palo0:=Vector2.ZERO; var bot:={}; var msj:=""; var msj_t:=0.0; var calle:=""; var barrio:=""; var calle_t:=0.0; var mapa:=false; var menu:=false; var mz:=.35; var mc:=Vector2.ZERO; var mando:=false; var gran:=""; var arr:=0.0; var rep:=0.0; var cache:=[]; var cpos:=Vector2(1e9,0); var ops:=[]
var gps:=false; var gps_op:=[]; var gps_y:=0.0; var gps_f:="cerca"; var sitios:=[]; var sitio:=""; var sitio_t:=0.0; var din:=0.0; var portada: Texture2D; var mision:=""
var trama; var tienda:={}; var dolor:=0.0; var radio_t:=0.0; var fun:=0.0
const AM:=Color(1,.80,.33); const TI:=Color(.045,.055,.075)
const SC:={"policia":Color(.12,.36,.86),"hospital":Color(.85,.13,.16),"salud":Color(.10,.62,.48),"junta":Color(.45,.32,.72),"centro":Color(.86,.20,.52),"super":Color(.93,.50,.10),"muebles":Color(.90,.70,.05),"mercado":Color(.70,.38,.14),"biblio":Color(.22,.55,.62),"cultura":Color(.55,.35,.75),"teatro":Color(.70,.15,.30),"cine":Color(.70,.15,.30),"cole":Color(.30,.55,.25),"gasolina":Color(.20,.60,.25),"iglesia":Color(.60,.50,.35),"correos":Color(.85,.65,.0),"deporte":Color(.15,.60,.75),"gym":Color(.35,.40,.48),"hotel":Color(.30,.40,.70),"tren":Color(.75,.12,.15),"metro":Color(.10,.30,.75),"armeria":Color(.80,.20,.14),"taller":Color(.12,.50,.70),"ropa":Color(.62,.28,.78),"piso":Color(.16,.62,.32),"bar":Color(.82,.46,.12)}
const SN:={"policia":"Comisaría","hospital":"Hospital","salud":"Centro de salud","junta":"Junta","centro":"Centro comercial","super":"Supermercado","muebles":"Muebles","mercado":"Mercado","biblio":"Biblioteca","cultura":"Centro cultural","teatro":"Teatro","cine":"Cine","cole":"Colegio","gasolina":"Gasolinera","iglesia":"Iglesia","correos":"Correos","deporte":"Deporte","gym":"Gimnasio","hotel":"Hotel","tren":"Cercanías","metro":"Metro","armeria":"Armería","taller":"Taller","ropa":"Ropa","piso":"Tu casa","bar":"Bar"}
const GRANDE:=["policia","hospital","centro","junta","tren","metro","muebles","mercado","deporte","teatro","armeria","taller","piso"]
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter=MOUSE_FILTER_IGNORE; f=ThemeDB.fallback_font; var v:=FontVariation.new(); v.base_font=ThemeDB.fallback_font; v.variation_embolden=.85; v.variation_transform=Transform2D(Vector2(.86,0),Vector2(0,1),Vector2.ZERO); fb=v
	var t=JSON.parse_string(FileAccess.get_file_as_string("res://mapa/sitios.bin")) if FileAccess.file_exists("res://mapa/sitios.bin") else null; if t is Array: sitios=t
	if ResourceLoader.exists("res://texturas/portada.jpg"): portada=load("res://texturas/portada.jpg")
func aviso(s: String, t:=3.0) -> void: msj=s; msj_t=t
func _process(dt: float) -> void:
	msj_t-=dt; dolor-=dt; radio_t-=dt; calle_t-=dt; rep-=dt; sitio_t-=dt; if juego: din=lerpf(din,float(juego.dinero),minf(1,dt*6))
	if rep<=0:
		rep=.35; if red and juego.listo:
			var p: Vector3=juego.foco(); var p2:=Vector2(p.x,p.z); var c:=red.cerca(p2,1); var n: String=red.nombres[red.ar[c[0]][8]] if c[0]>=0 and c[3]<30 else ""
			if n!="" and n!=calle: calle=n; calle_t=6
			barrio=red.barrio(p2)
			if p2.distance_to(cpos)>40: cpos=p2; cache=red.aristas_en(cpos,3)
			var m:=1e9; var q=null
			for s in sitios: var d:=p2.distance_to(Vector2(s[2],s[3])); if d<m: m=d; q=s
			if q!=null and m<(75.0 if q[0] in["hospital","centro","muebles","deporte"] else 38.0):
				if q[1]!=sitio: sitio=q[1]; sitio_t=5 if not q[0] in["armeria","taller","ropa","piso","bar"] else 0; mision=q[0]; juego.visita(q[0],q[1])
			elif m>110: sitio=""
	queue_redraw()
func ins() -> Vector4:
	var s:=DisplayServer.get_display_safe_area(); var w:=DisplayServer.window_get_size(); if w.x<=0 or OS.get_name()!="iOS": return Vector4(24,16,24,16)
	var k:=size.x/w.x; return Vector4(maxf(24,s.position.x*k),16,maxf(24,(w.x-s.end.x)*k),18)
func movil() -> Rect2: var m:=ins(); return Rect2(size.x-m.z-262,m.y,262,128)
func botones() -> void:
	bot.clear(); var m:=ins(); var R:=size.x-m.z; var B:=size.y-m.w
	if menu or mapa or gps or tienda.size(): return
	var mo:=movil(); bot.pausa=[Vector2(mo.position.x-34,m.y+26),23,"pausa"]; bot.mapa=[Vector2(m.x+88,m.y+88),84,""]; bot.gps=[mo.get_center(),64,""]
	if mando: return
	if juego.en_coche():
		bot.gas=[Vector2(R-52,B-74),62,"gas"]; bot.freno=[Vector2(R-172,B-46),56,"freno"]; bot.mano=[Vector2(R-292,B-46),36,"mano"]; bot.coche=[Vector2(R-40,B-206),38,"salir"]; bot.claxon=[Vector2(m.x+252,B-46),35,"claxon"]; bot.radio=[Vector2(m.x+336,B-46),35,"radio"]
	if trama and trama.cerca.size() and trama.dial.is_empty(): bot.accion=[Vector2(size.x*.5+150,B-30) if juego.en_coche() else Vector2(size.x*.5,B-34),34,"accion"]
	if not juego.en_coche():
		bot.ataca=[Vector2(R-66,B-84),58,"tiro" if juego.jug.arma else ("bate" if juego.mano=="bate" else "golpe")]; bot.salta=[Vector2(R-190,B-48),40,"salto"]; bot.corre=[Vector2(R-184,B-150),38,"corre"]; bot.arma=[Vector2(R-60,B-208),36,juego.mano]
		if juego.jug.arma: bot.apunta=[Vector2(R-280,B-90),36,"mira"]
		if juego.hay_coche: bot.coche=[Vector2(R-156,B-246),40,"subir"]
func _input(e: InputEvent) -> void:
	if juego==null or not juego.listo: return
	if e is InputEventScreenTouch:
		mando=false
		if e.pressed:
			if tienda.size():
				for o in ops: if o[0].has_point(e.position): trama.compra(o[1]); return
				return
			if menu: toca_menu(e.position); return
			if gps: dedos[e.index]=["gps",e.position,e.position]; return
			for b in bot:
				var q: Array=bot[b]; var dn: bool=movil().has_point(e.position) if b=="gps" else e.position.distance_to(q[0])<q[1]*1.18
				if dn:
					if b=="pausa": menu=true; juego.pausa(true); return
					if b=="gps": gps=true; gps_y=0; return
					if b=="mapa": mapa=true; var p: Vector3=juego.foco(); mc=Vector2(p.x,p.z); return
					dedos[e.index]=b; juego.pulsa(b,true); return
			if mapa: dedos[e.index]=["mapa",e.position]; return
			if e.position.x<size.x*.42 and e.position.y>size.y*.3: dedos[e.index]="palo"; palo0=e.position; palo=Vector2.ZERO
			else: dedos[e.index]="cam"
		elif dedos.has(e.index):
			var b=dedos[e.index]; dedos.erase(e.index)
			if b is Array:
				if b[0]=="gps":
					if e.position.distance_to(b[2])<14: toca_gps(e.position)
				elif e.position.distance_to(b[1])<12:
					if e.position.x>size.x-90 and e.position.y<80: mapa=false
					elif e.position.x>size.x-90 and e.position.y>size.y-170: mz=clampf(mz*(1.5 if e.position.y<size.y-90 else 1/1.5),.06,2.5)
					else:
						var w: Vector2=mc+(e.position-size*.5)/mz; for s in sitios: if (Vector2(s[2],s[3])-w).length()*mz<20: juego.destino(Vector2(s[2],s[3]),s[1]); return
						juego.destino(w)
			elif b=="palo": palo=Vector2.ZERO
			elif b!="cam": juego.pulsa(b,false)
	elif e is InputEventScreenDrag and dedos.has(e.index):
		var b=dedos[e.index]
		if b is Array:
			if b[0]=="gps": gps_y=maxf(0,gps_y-e.relative.y); return
			mc-=e.relative/mz
			if e.position.distance_to(b[1])>12: b[1]=Vector2(-999,0)
		elif b=="palo": palo=((e.position-palo0)/62.0).limit_length(1)
		elif b=="cam" or b=="ataca" or b=="apunta": juego.mira(e.relative*.0052)
var nueva_t:=0
func toca_menu(p: Vector2) -> void:
	for o in ops:
		if not o[0].has_point(p): continue
		if o[1]=="nueva" and nueva_t<Time.get_ticks_msec(): nueva_t=Time.get_ticks_msec()+4000; return
		juego.opcion(o[1]); return
# ---------------------------------------------------------------- piezas de dibujo
func txt(p: Vector2, s: String, t: int, c:=Color.WHITE, al:=HORIZONTAL_ALIGNMENT_LEFT, w:=-1.0) -> void:
	draw_string_outline(f,p,s,al,w,t,maxi(3,t/6),Color(0,0,0,.75)); draw_string(f,p,s,al,w,t,c)
func tit(p: Vector2, s: String, t: int, c:=Color.WHITE, al:=HORIZONTAL_ALIGNMENT_LEFT, w:=-1.0, bo:=true) -> void:
	if bo: draw_string_outline(fb,p+Vector2(0,1.5),s,al,w,t,maxi(5,t/4),Color(.02,.02,.03,.92*c.a))
	draw_string(fb,p,s,al,w,t,c)
func cabe(s: String, t: int, w: float) -> int:
	var a:=fb.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,t).x; return t if a<=w else maxi(10,int(t*w/a))
var _sb:={}
func caja(r: Rect2, c: Color, rad:=12, bc:=Color(0,0,0,0), bw:=0, so:=0) -> void:
	var k:=[c,rad,bc,bw,so]; if not _sb.has(k): var s:=StyleBoxFlat.new(); s.bg_color=c; s.set_corner_radius_all(rad); s.border_color=bc; s.set_border_width_all(bw); s.shadow_color=Color(0,0,0,.45); s.shadow_size=so; s.corner_detail=10; s.anti_aliasing_size=1.0; _sb[k]=s
	draw_style_box(_sb[k],r)
func po(l: Array, o: Vector2, s: float, c: Color) -> void:
	var v:=PackedVector2Array(); for i in range(0,l.size(),2): v.append(o+Vector2(l[i],l[i+1])*s)
	draw_colored_polygon(v,c)
func li(l: Array, o: Vector2, s: float, c: Color, w: float) -> void:
	var v:=PackedVector2Array(); for i in range(0,l.size(),2): v.append(o+Vector2(l[i],l[i+1])*s)
	draw_polyline(v,c,w*s,true)
## Iconos propios, dibujados en una caja de -1 a 1
func funde() -> void: var t:=create_tween(); t.tween_property(self,"fun",1.0,.45); t.tween_interval(.5); t.tween_property(self,"fun",0.0,.7)
func icono(n: String, o: Vector2, s: float, c:=Color.WHITE) -> void:
	match n:
		"accion": po([-.62,-.75,.62,-.75,.62,.35,.12,.35,-.25,.8,-.2,.35,-.62,.35],o,s,c); draw_circle(o+Vector2(-.3,-.2)*s,.1*s,TI); draw_circle(o+Vector2(0,-.2)*s,.1*s,TI); draw_circle(o+Vector2(.3,-.2)*s,.1*s,TI)
		"bate": li([-.7,.75,-.35,.38],o,s,c,.16); li([-.35,.38,.62,-.62],o,s,c,.36); draw_circle(o+Vector2(.62,-.62)*s,.18*s,c); draw_circle(o+Vector2(-.72,.77)*s,.14*s,c)
		"subfusil": po([-.95,-.35,.5,-.35,.5,-.25,.98,-.25,.98,-.12,.5,-.12,.5,.02,.18,.02,.1,.72,-.16,.72,-.08,.02,-.3,.02,-.42,.45,-.68,.45,-.56,.0,-.95,-.02],o,s,c)
		"escopeta": po([-.98,.12,-.55,-.12,.98,-.30,.98,-.14,.2,-.02,.2,.10,-.18,.13,-.42,.1,-.95,.48],o,s,c)
		"radio": po([-.8,-.25,.8,-.25,.8,.7,-.8,.7],o,s,c); li([-.5,-.25,.45,-.8],o,s,c,.1); draw_circle(o+Vector2(-.35,.22)*s,.28*s,TI); po([.12,.02,.62,.02,.62,.18,.12,.18],o,s,TI); draw_circle(o+Vector2(.38,.42)*s,.1*s,TI)
		"armeria": icono("pistola",o,s,c)
		"taller": li([-.6,.65,.3,-.25],o,s,c,.26); draw_arc(o+Vector2(.42,-.4)*s,.34*s,-.9,PI+.5,18,c,.2*s,true)
		"ropa": po([-.35,-.7,-.15,-.55,.15,-.55,.35,-.7,.9,-.3,.62,.08,.45,-.05,.45,.75,-.45,.75,-.45,-.05,-.62,.08,-.9,-.3],o,s,c)
		"piso": po([0,-.8,.85,-.05,.6,-.05,.6,.7,.15,.7,.15,.2,-.15,.2,-.15,.7,-.6,.7,-.6,-.05,-.85,-.05],o,s,c)
		"bar": po([-.55,-.5,.3,-.5,.3,.75,-.55,.75],o,s,c); draw_arc(o+Vector2(.32,.1)*s,.32*s,-PI/2,PI/2,14,c,.13*s,true); draw_circle(o+Vector2(-.35,-.55)*s,.22*s,c); draw_circle(o+Vector2(.08,-.58)*s,.24*s,c)
		"pausa": po([-.55,-.7,-.15,-.7,-.15,.7,-.55,.7],o,s,c); po([.15,-.7,.55,-.7,.55,.7,.15,.7],o,s,c)
		"salir": li([.1,-.75,-.75,-.75,-.75,.75,.1,.75],o,s,c,.17); li([.1,-.75,.1,-.42],o,s,c,.17); li([.1,.75,.1,.42],o,s,c,.17); po([-.25,-.14,.35,-.14,.35,-.45,.92,0,.35,.45,.35,.14,-.25,.14],o,s,c)
		"subir": po([-.95,.1,-.72,0,-.45,-.45,.3,-.45,.62,-.02,.95,.12,.95,.42,-.95,.42],o,s,c); draw_circle(o+Vector2(-.5,.44)*s,.24*s,c); draw_circle(o+Vector2(.52,.44)*s,.24*s,c); draw_circle(o+Vector2(-.5,.44)*s,.1*s,TI); draw_circle(o+Vector2(.52,.44)*s,.1*s,TI); po([-.58,0,-.38,-.32,-.05,-.32,-.05,0],o,s,TI); po([.05,0,.05,-.32,.24,-.32,.46,0],o,s,TI)
		"claxon": po([-.45,-.16,.25,-.22,.75,-.58,.75,.58,.25,.22,-.45,.16],o,s,c); draw_circle(o+Vector2(-.62,0)*s,.27*s,c); li([-.3,.2,-.3,.5,.15,.5,.15,.22],o,s,c,.13); li([.9,-.35,1.02,0,.9,.35],o,s,c,.1)
		"mano": po([-.95,.5,.95,.5,.95,.72,-.95,.72],o,s,c); po([.35,.46,.75,.46,.62,.05,.3,.12],o,s,c); po([.55,.2,.42,.42,-.72,-.42,-.84,-.7,-.62,-.78],o,s,c)
		"golpe":
			po([-.62,-.18,-.5,-.5,.52,-.5,.7,-.3,.7,.3,.45,.62,-.3,.62,-.62,.3],o,s,c); for i in 3: li([-.2+i*.27,-.5,-.2+i*.27,-.08],o,s,TI,.07)
			li([-.62,.02,.2,.02,.3,.2],o,s,TI,.08)
		"tiro": po([-.3,.55,-.3,-.15,0,-.8,.3,-.15,.3,.55],o,s,c); po([-.38,.62,.38,.62,.38,.8,-.38,.8],o,s,c); li([-.3,.12,.3,.12],o,s,TI,.08)
		"salto": po([0,-.8,.62,-.1,.25,-.1,.25,.3,-.25,.3,-.25,-.1,-.62,-.1],o,s,c); po([-.55,.5,.55,.5,.55,.7,-.55,.7],o,s,c)
		"corre": draw_circle(o+Vector2(.22,-.72)*s,.2*s,c); li([.12,-.42,-.12,.12,.28,.4,.12,.85],o,s,c,.22); li([-.12,.12,-.32,.42,-.82,.45],o,s,c,.2); li([-.6,-.05,-.4,-.35,.1,-.38,.42,-.05,.78,-.1],o,s,c,.16)
		"arma","pistola": po([-.92,-.42,.85,-.42,.92,-.3,.92,-.05,-.1,-.05,-.18,.2,-.32,.2,-.42,.68,-.86,.68,-.7,.0,-.92,-.12],o,s,c); li([-.1,0,.12,.2,.3,.02],o,s,c,.08); li([.05,-.27,.8,-.27],o,s,TI,.05)
		"puno": icono("golpe",o,s,c)
		"mira":
			draw_arc(o,.58*s,0,TAU,30,c,.13*s,true); draw_circle(o,.11*s,c); for i in 4: var d:=Vector2.RIGHT.rotated(i*PI/2); draw_line(o+d*.38*s,o+d*.95*s,c,.13*s,true)
		"corazon": draw_circle(o+Vector2(-.36,-.22)*s,.42*s,c); draw_circle(o+Vector2(.36,-.22)*s,.42*s,c); po([-.74,-.02,-.3,-.35,0,-.1,.3,-.35,.74,-.02,0,.82],o,s,c)
		"escudo": po([0,-.85,.7,-.6,.7,.1,.42,.55,0,.85,-.42,.55,-.7,.1,-.7,-.6],o,s,c)
		"policia": icono("escudo",o,s,c); estrella(o,.42*s,SC.policia)
		"hospital","salud": po([-.24,-.75,.24,-.75,.24,-.24,.75,-.24,.75,.24,.24,.24,.24,.75,-.24,.75,-.24,.24,-.75,.24,-.75,-.24,-.24,-.24],o,s,c)
		"junta":
			po([-.8,-.3,0,-.8,.8,-.3],o,s,c); po([-.8,.58,.8,.58,.8,.78,-.8,.78],o,s,c); for i in 4: po([-.66+i*.38,-.2,-.48+i*.38,-.2,-.48+i*.38,.5,-.66+i*.38,.5],o,s,c)
		"centro": po([-.7,-.25,.7,-.25,.82,.8,-.82,.8],o,s,c); draw_arc(o+Vector2(0,-.25)*s,.38*s,PI,TAU,14,c,.13*s,true)
		"super","mercado": li([-.95,-.65,-.6,-.65,-.3,.3,.55,.3],o,s,c,.14); po([-.52,-.42,.85,-.42,.62,.16,-.34,.16],o,s,c); draw_circle(o+Vector2(-.2,.62)*s,.16*s,c); draw_circle(o+Vector2(.45,.62)*s,.16*s,c)
		"muebles": po([-.55,-.55,.55,-.55,.55,.1,-.55,.1],o,s,c); po([-.85,-.1,-.62,-.1,-.62,.2,.62,.2,.62,-.1,.85,-.1,.85,.55,-.85,.55],o,s,c); po([-.7,.55,-.5,.55,-.5,.8,-.7,.8],o,s,c); po([.5,.55,.7,.55,.7,.8,.5,.8],o,s,c)
		"biblio","cole": po([-.08,-.45,-.85,-.6,-.85,.5,-.08,.65],o,s,c); po([.08,-.45,.85,-.6,.85,.5,.08,.65],o,s,c)
		"teatro","cine","cultura": po([-.7,-.6,.7,-.6,.6,.25,0,.8,-.6,.25],o,s,c); draw_circle(o+Vector2(-.28,-.18)*s,.12*s,TI); draw_circle(o+Vector2(.28,-.18)*s,.12*s,TI); draw_arc(o+Vector2(0,.08)*s,.26*s,.3,PI-.3,10,TI,.1*s)
		"gasolina": po([-.6,-.8,.2,-.8,.2,.8,-.6,.8],o,s,c); po([-.45,-.62,.05,-.62,.05,-.2,-.45,-.2],o,s,TI); li([.2,-.1,.45,-.1,.5,.5,.72,.5,.72,-.35,.45,-.65],o,s,c,.12)
		"iglesia": po([-.12,-.85,.12,-.85,.12,-.5,.42,-.5,.42,-.28,.12,-.28,.12,.85,-.12,.85,-.12,-.28,-.42,-.28,-.42,-.5,-.12,-.5],o,s,c)
		"correos": po([-.85,-.55,.85,-.55,.85,.55,-.85,.55],o,s,c); li([-.85,-.5,0,.12,.85,-.5],o,s,TI,.1)
		"deporte","gym":
			po([-.95,-.35,-.75,-.35,-.75,.35,-.95,.35],o,s,c); po([-.65,-.6,-.4,-.6,-.4,.6,-.65,.6],o,s,c); po([.4,-.6,.65,-.6,.65,.6,.4,.6],o,s,c); po([.75,-.35,.95,-.35,.95,.35,.75,.35],o,s,c); po([-.4,-.11,.4,-.11,.4,.11,-.4,.11],o,s,c)
		"hotel": po([-.9,-.5,-.72,-.5,-.72,.1,.9,.1,.9,.6,.72,.6,.72,.38,-.72,.38,-.72,.6,-.9,.6],o,s,c); draw_circle(o+Vector2(-.42,-.12)*s,.2*s,c); po([-.12,-.3,.8,-.3,.8,.05,-.12,.05],o,s,c)
		"tren","metro": po([-.55,-.7,.55,-.7,.62,.4,.4,.58,-.4,.58,-.62,.4],o,s,c); po([-.42,-.5,.42,-.5,.46,-.02,-.46,-.02],o,s,TI); draw_circle(o+Vector2(-.32,.28)*s,.1*s,TI); draw_circle(o+Vector2(.32,.28)*s,.1*s,TI); li([-.4,.62,-.62,.88],o,s,c,.1); li([.4,.62,.62,.88],o,s,c,.1)
func marca(k: String, o: Vector2, r: float) -> void:
	draw_circle(o,r+2,Color(0,0,0,.65),true,-1,true); draw_circle(o,r,SC.get(k,Color(.4,.4,.4)),true,-1,true); icono(k,o,r*.62)
func estrella(c: Vector2, r: float, col: Color) -> void:
	var p:=PackedVector2Array()
	for i in 10: var a:=-PI/2+i*PI/5; p.append(c+Vector2(cos(a),sin(a))*(r if i%2==0 else r*.44))
	draw_colored_polygon(p,col)
func placa(o: Vector2, on: bool) -> void:       # insignia de búsqueda
	var c:=Color(1,.74,.18) if on else Color(.16,.17,.20,.72); icono("escudo",o,17,Color(0,0,0,.7)); icono("escudo",o,14.5,c); if on: icono("escudo",o+Vector2(0,-.5),11.5,Color(1,.86,.42))
	estrella(o,8.2,Color(.42,.24,.03) if on else Color(.4,.42,.46,.7))
func barra(o: Vector2, w: float, k: float, c: Color) -> void:
	caja(Rect2(o,Vector2(w,15)),Color(.03,.035,.045,.88),5,Color(0,0,0,.85),2); if k>.02: caja(Rect2(o+Vector2(2.5,2.5),Vector2((w-5)*clampf(k,0,1),10)),c,3); draw_rect(Rect2(o+Vector2(4,3.4),Vector2(maxf(0,(w-8)*clampf(k,0,1)),2.4)),Color(1,1,1,.28))
func boton(o: Vector2, r: float, ic: String, on: bool) -> void:
	if ic=="gas" or ic=="freno":
		var t:=Vector2(66,124) if ic=="gas" else Vector2(98,60); var e:=.96 if on else 1.0; var R:=Rect2(o-t*e/2,t*e); caja(R,Color(.86,.88,.90,.62 if on else .40),14,Color(1,1,1,.85),3,5)
		if ic=="gas": for i in 3: caja(Rect2(R.position+Vector2(12+i*15.5,13),Vector2(9,R.size.y-26)),Color(.07,.08,.10,.62),4)
		else: for i in 3: caja(Rect2(R.position+Vector2(13,11+i*14.5),Vector2(R.size.x-26,8)),Color(.07,.08,.10,.62),4)
		return
	draw_circle(o,r,Color(.62,.65,.70,.55) if on else Color(.10,.115,.14,.52),true,-1,true); draw_arc(o,r,0,TAU,44,Color(0,0,0,.35),5,true); draw_arc(o,r-1,0,TAU,44,Color(1,1,1,.82),2.4,true); icono(ic,o,r*.56,Color(1,1,1,.96))
func _draw() -> void:
	if juego==null: return
	if not juego.listo: carga(); return
	botones(); var m:=ins(); var R:=size.x-m.z
	if mapa: dibuja_mapa(); return
	if gps: dibuja_gps(); return
	if menu: dibuja_menu(); return
	if tienda.size(): dibuja_tienda(); return
	if dolor>0: for i in 5: draw_rect(Rect2(Vector2.ONE*i*14,size-Vector2.ONE*i*28),Color(.8,.03,.02,dolor*.42*(1-i*.19)),false,16)
	# estado
	minimapa(Vector2(m.x+88,m.y+88),82); var x:=m.x+196; var jv: float=juego.jug.vida; icono("corazon",Vector2(x+3,m.y+16),10.5,Color(0,0,0,.8)); icono("corazon",Vector2(x+3,m.y+16),8.6,Color(.93,.22,.24)); barra(Vector2(x+20,m.y+8),158,jv/100,Color(.33,.78,.38) if jv>30 else Color(.95,.25,.18))
	icono("escudo",Vector2(x+3,m.y+40),10.5,Color(0,0,0,.8)); icono("escudo",Vector2(x+3,m.y+40),8.6,Color(.45,.72,.95)); barra(Vector2(x+20,m.y+32),158,juego.escudo/100,Color(.38,.66,.93))
	var y:=m.y+74
	if juego.poli_on:
		var e:=int(ceil(juego.estrellas)); var par: bool=not juego.pierde or fmod(Time.get_ticks_msec()*.004,1)<.5
		for i in 5: placa(Vector2(x+8+i*36,y),i<e and par)
		if e>0: tit(Vector2(x-4,y+34),"%d ESTRELLA%s"%[e,"" if e==1 else "S"],15,AM); y+=20
		y+=46
	if not juego.en_coche() and juego.mano!="puno":
		icono(juego.mano,Vector2(x+26,y+2),30,Color(0,0,0,.85)); icono(juego.mano,Vector2(x+26,y+2),26,Color(.80,.82,.85))
		if juego.jug.arma:
			tit(Vector2(x+66,y+10),"%d / %d"%[juego.cargador,juego.balas] if juego.recarga<=0 else "Recargando",21,Color.WHITE if juego.cargador>0 else Color(1,.4,.3)); var c:=size*.5; var ab: float=(9.0 if juego.ent.apunta else 17.0)+juego.tiembla*30; var cm: Color=Color(1,.32,.25) if juego.blanco!=null else Color.WHITE; draw_circle(c,2.0,cm)
			for i in 4: var d:=Vector2.RIGHT.rotated(i*PI/2); draw_line(c+d*ab,c+d*(ab+8),Color(0,0,0,.5),4,true); draw_line(c+d*ab,c+d*(ab+8),cm,2,true)
	if juego.marca_t>0: for i in 4: var d:=Vector2.RIGHT.rotated(PI/4+i*PI/2); draw_line(size*.5+d*7,size*.5+d*17,Color(1,.25,.2) if juego.marca_c else Color.WHITE,3,true)
	if trama: dibuja_trama(m)
	tit(Vector2(m.x,m.y+203),"%s €"%miles(int(round(din))),29,Color(.50,.90,.44),HORIZONTAL_ALIGNMENT_CENTER,176)
	dibuja_movil()
	if juego.en_coche(): var k:=int(absf(juego.coche.vel)*3.6); tit(Vector2(size.x*.5-90,size.y-34),"%d"%k,46,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,180); tit(Vector2(size.x*.5-90,size.y-14),"km/h",15,Color(1,1,1,.8),HORIZONTAL_ALIGNMENT_CENTER,180)
	if sitio_t>0 and (trama==null or trama.final_t<=0): var a:=clampf(sitio_t,0,1)*clampf(5.0-sitio_t,0,.35)/.35; tit(Vector2(0,size.y*.24),sitio.to_upper(),cabe(sitio.to_upper(),38,size.x*.46),Color(AM,a),HORIZONTAL_ALIGNMENT_CENTER,size.x); tit(Vector2(0,size.y*.24+28),SN.get(mision,"")+"  ·  "+barrio,17,Color(1,1,1,a*.9),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if msj_t>0: tit(Vector2(0,size.y*.78),msj,24,Color(1,1,1,clampf(msj_t,0,1)),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if radio_t>0 and juego.en_coche(): tit(Vector2(0,m.y+36),juego.EMI[juego.emisora],20,Color(1,1,1,clampf(radio_t,0,1)),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if fun>0: draw_rect(Rect2(Vector2.ZERO,size),Color(0,0,0,fun))
	if gran!="": draw_rect(Rect2(Vector2.ZERO,size),Color(0,0,0,.55)); tit(Vector2(0,size.y*.55),gran,84,Color(.95,.2,.14) if gran!="DETENIDO" else Color(.4,.65,1),HORIZONTAL_ALIGNMENT_CENTER,size.x)
	if not mando:
		for b in bot:
			if b=="mapa" or b=="gps": continue
			var q: Array=bot[b]; boton(q[0],q[1],q[2],dedos.values().has(b) or (b=="apunta" and juego.ent.apunta) or (b=="corre" and juego.ent.corre))
		var o:=palo0 if dedos.values().has("palo") else Vector2(m.x+106,size.y-m.w-94); draw_circle(o,84,Color(.10,.115,.14,.38),true,-1,true); draw_arc(o,84,0,TAU,56,Color(1,1,1,.72),2.4,true)
		for i in 4: var d:=Vector2.RIGHT.rotated(i*PI/2); var n:=d.orthogonal(); draw_colored_polygon(PackedVector2Array([o+d*74,o+d*64+n*7,o+d*64-n*7]),Color(1,1,1,.75))
		draw_circle(o+palo*46,36,Color(0,0,0,.25),true,-1,true); draw_circle(o+palo*46,34,Color(.88,.89,.91,.88),true,-1,true); draw_circle(o+palo*46-Vector2(5,6),20,Color(1,1,1,.25),true,-1,true)
func miles(n: int) -> String:
	var s:=str(n); var o:=""
	for i in s.length():
		if i>0 and (s.length()-i)%3==0: o+="."
		o+=s[i]
	return o
func hora_txt() -> String: return "%02d:%02d"%[int(juego.hora),int(fmod(juego.hora,1)*60)]
func marco_movil(r: Rect2, rad:=20) -> void:
	caja(r,Color(.015,.018,.025,.96),rad,Color(.42,.45,.50),3,8); caja(r.grow(-7),Color(.07,.10,.15,.96),rad-6)
func dibuja_movil() -> void:
	var r:=movil(); marco_movil(r); var t: Vector2=r.position; for i in 4: draw_rect(Rect2(t+Vector2(20+i*6,27-i*3.4),Vector2(4,5+i*3.4)),Color(1,1,1,.92))
	draw_arc(t+Vector2(56,32),13,-PI*.75,-PI*.25,12,Color(1,1,1,.92),2.4,true); draw_arc(t+Vector2(56,32),8,-PI*.75,-PI*.25,10,Color(1,1,1,.92),2.4,true); draw_circle(t+Vector2(56,31),2.2,Color.WHITE)
	tit(t+Vector2(0,33),hora_txt(),17,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,r.size.x,false); draw_rect(Rect2(t+Vector2(r.size.x-48,20),Vector2(24,12)),Color(1,1,1,.92),false,1.8); draw_rect(Rect2(t+Vector2(r.size.x-45.5,22.5),Vector2(14,7)),Color(1,1,1,.92)); draw_rect(Rect2(t+Vector2(r.size.x-23,23.5),Vector2(2.5,5)),Color(1,1,1,.92))
	var a:="LIBRE POR EL BARRIO"; var b:="Toca para abrir el GPS"; var c:=AM
	if juego.poli_on and juego.estrellas>0:
		a="ESCAPA DE LA POLICÍA" if not juego.pierde else "ESCÓNDETE, TE PIERDEN"; b="Aléjate y que no te vean"; c=Color(1,.45,.35) if fmod(Time.get_ticks_msec()*.002,1)<.5 else AM
	elif juego.meta!=Vector2.INF:
		a=(juego.meta_n if juego.meta_n!="" else "Destino").to_upper(); var d:=0.0
		for i in range(1,juego.camino.size()): d+=juego.camino[i].distance_to(juego.camino[i-1])
		b=("%d m"%int(d) if d<1000 else "%.1f km"%(d/1000)) if d>0 else ""; c=Color(.55,.85,1)
	elif calle!="": a=calle.to_upper(); b=barrio
	var w:=r.size.x-36; tit(t+Vector2(18,72),a,cabe(a,22,w),c,HORIZONTAL_ALIGNMENT_CENTER,w,false); tit(t+Vector2(18,96),b,14,Color(.80,.85,.92),HORIZONTAL_ALIGNMENT_CENTER,w,false); caja(Rect2(t+Vector2(r.size.x/2-26,r.size.y-15),Vector2(52,3.5)),Color(1,1,1,.55),2)
func carga() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),TI)
	if portada: var k:=maxf(size.x/portada.get_width(),size.y/portada.get_height())*(1.04+.02*sin(Time.get_ticks_msec()*.0004)); var t:=Vector2(portada.get_width(),portada.get_height())*k; draw_texture_rect(portada,Rect2((size-t)/2,t),false,Color(.80,.80,.84))
	var g:=PackedVector2Array([Vector2(0,size.y*.35),Vector2(size.x,size.y*.35),size,Vector2(0,size.y)]); draw_polygon(g,PackedColorArray([Color(.02,.02,.04,0),Color(.02,.02,.04,0),Color(.02,.02,.04,.94),Color(.02,.02,.04,.94)]))
	draw_set_transform(Vector2(size.x*.05,size.y*.80),-.035); draw_string_outline(fb,Vector2.ZERO,"HOODGUN",HORIZONTAL_ALIGNMENT_LEFT,-1,118,26,Color(.03,.03,.05)); draw_string_outline(fb,Vector2.ZERO,"HOODGUN",HORIZONTAL_ALIGNMENT_LEFT,-1,118,9,Color(.95,.40,.12)); draw_string(fb,Vector2.ZERO,"HOODGUN",HORIZONTAL_ALIGNMENT_LEFT,-1,118,Color(1,.90,.62)); draw_set_transform(Vector2.ZERO)
	tit(Vector2(size.x*.05+6,size.y*.80+40),"V A L L E K A S",24,Color(1,1,1,.92)); var w: float=size.x*.30; var x:=size.x*.95-w; var y:=size.y*.86; caja(Rect2(x,y,w,12),Color(0,0,0,.6),6); caja(Rect2(x+2,y+2,maxf(8,(w-4)*juego.carga),8),Color(1,.62,.20),4)
	var co:=["Toca el móvil para que el GPS te lleve a cualquier sitio","En el hospital y en los centros de salud te curan","En la comisaría consigues chaleco, si no te buscan","Freno de mano y gas a la vez: derrape","Toca el minimapa para abrir el mapa entero"]; tit(Vector2(x,y-14),co[int(Time.get_ticks_msec()/4200)%co.size()],15,Color(1,1,1,.85),HORIZONTAL_ALIGNMENT_RIGHT,w)
# ---------------------------------------------------------------- GPS del móvil
const FIL:=[["cerca","Cerca de mí"],["GRANDE","Sitios importantes"],["super","Compras"],["cole","Colegios y cultura"],["deporte","Deporte"],["gasolina","Gasolineras"]]
func en_filtro(k: String) -> bool:
	match gps_f:
		"cerca": return true
		"GRANDE": return k in GRANDE
		"super": return k in["super","mercado","centro","muebles"]
		"cole": return k in["cole","biblio","cultura","teatro","cine","iglesia"]
		"deporte": return k in["deporte","gym"]
	return k==gps_f
func dibuja_gps() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.01,.012,.02,.62)); var h:=size.y-32; var r:=Rect2(size.x*.5-370,16,740,h); marco_movil(r,30); gps_op.clear(); tit(r.position+Vector2(30,48),"GPS",32,AM,HORIZONTAL_ALIGNMENT_LEFT,-1,false); tit(r.position+Vector2(100,46),hora_txt()+"  ·  "+barrio,16,Color(.8,.85,.92),HORIZONTAL_ALIGNMENT_LEFT,-1,false)
	var x:=Rect2(r.end.x-66,r.position.y+16,46,46); caja(x,Color(1,1,1,.12),23); icono_x(x.get_center(),10); gps_op.append([x,"cerrar"])
	if juego.meta!=Vector2.INF: var q:=Rect2(r.end.x-250,r.position.y+18,172,42); caja(q,Color(.75,.18,.16,.9),12); tit(q.position+Vector2(0,27),"Quitar destino",17,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,172,false); gps_op.append([q,"quitar"])
	var yo:=Rect2(r.position+Vector2(18,76),Vector2(200,h-96))
	for i in FIL.size(): var q:=Rect2(yo.position+Vector2(0,i*58),Vector2(200,50)); caja(q,Color(AM,.95) if gps_f==FIL[i][0] else Color(1,1,1,.08),12); tit(q.position+Vector2(14,32),FIL[i][1],17,Color(.1,.08,.03) if gps_f==FIL[i][0] else Color.WHITE,HORIZONTAL_ALIGNMENT_LEFT,-1,false); gps_op.append([q,"f:"+FIL[i][0]])
	var p3: Vector3=juego.foco(); var p:=Vector2(p3.x,p3.z); var l:=[]
	for s in sitios: if en_filtro(s[0]): l.append([p.distance_to(Vector2(s[2],s[3])),s])
	l.sort_custom(func(a,b): return a[0]<b[0]); if gps_f=="cerca": l=l.slice(0,30)
	var z:=Rect2(r.position+Vector2(236,76),Vector2(r.size.x-256,h-96)); gps_y=minf(gps_y,maxf(0,l.size()*62-z.size.y))
	for i in l.size():
		var q:=Rect2(z.position+Vector2(0,i*62-gps_y),Vector2(z.size.x,54)); if q.position.y<z.position.y-1 or q.end.y>z.end.y+30: continue
		if q.end.y>z.end.y: break
		var s: Array=l[i][1]; caja(q,Color(1,1,1,.07),12); marca(s[0],q.position+Vector2(30,27),18); tit(q.position+Vector2(62,25),s[1],cabe(s[1],18,q.size.x-160),Color.WHITE,HORIZONTAL_ALIGNMENT_LEFT,-1,false); tit(q.position+Vector2(62,44),SN.get(s[0],""),13,Color(.7,.76,.84),HORIZONTAL_ALIGNMENT_LEFT,-1,false); tit(q.position+Vector2(q.size.x-100,33),"%d m"%int(l[i][0]) if l[i][0]<1000 else "%.1f km"%(l[i][0]/1000),17,AM,HORIZONTAL_ALIGNMENT_RIGHT,86,false); gps_op.append([q,s])
func icono_x(o: Vector2, s: float) -> void: draw_line(o-Vector2(s,s),o+Vector2(s,s),Color.WHITE,3.5,true); draw_line(o+Vector2(-s,s),o+Vector2(s,-s),Color.WHITE,3.5,true)
func toca_gps(p: Vector2) -> void:
	for o in gps_op:
		if not o[0].has_point(p): continue
		if o[1] is Array: gps=false; juego.destino(Vector2(o[1][2],o[1][3]),o[1][1]); return
		if o[1]=="cerrar": gps=false
		elif o[1]=="quitar": juego.meta=Vector2.INF; juego.camino.clear(); gps=false
		else: gps_f=o[1].substr(2); gps_y=0
		return
	if not Rect2(size.x*.5-370,16,740,size.y-32).has_point(p): gps=false
# ---------------------------------------------------------------- mapas
const CC:=[Color(.95,.62,.25),Color(.90,.80,.50),Color(.80,.81,.80),Color(.70,.73,.76),Color(.55,.58,.62),Color(.36,.38,.42)]
const CW:=[6.5,6.0,5.2,4.6,3.8,1.6]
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
func corta_c(a: Vector2, b: Vector2, c: Vector2, r: float) -> Array:      # tramo de a-b dentro de un círculo
	var d:=b-a; var e:=a-c; var A:=d.dot(d); if A<1e-6: return []
	var B:=2*e.dot(d); var D:=B*B-4*A*(e.dot(e)-r*r); if D<=0: return []
	D=sqrt(D); var t0:=maxf(0,(-B-D)/(2*A)); var t1:=minf(1,(-B+D)/(2*A)); return [a+d*t0,a+d*t1] if t0<t1 else []
func minimapa(c: Vector2, R: float) -> void:
	draw_circle(c,R+6,Color(0,0,0,.55),true,-1,true); draw_circle(c,R,Color(.115,.145,.185,.93),true,-1,true); var p3: Vector3=juego.foco(); var p:=Vector2(p3.x,p3.z); var esc:=.60 if not juego.en_coche() else .42; var g: float=juego.cam_y; var tr:=Transform2D(g,Vector2(esc,esc),0,c)*Transform2D(0,-p); var am:=R/esc+30
	for pas in 2:
		for i in cache:
			var k: int=red.ar[i][10]; if pas==0 and k==5: continue
			var v: PackedVector2Array=red.pts[i]
			for j in range(1,v.size()):
				if minf(v[j].distance_to(p),v[j-1].distance_to(p))>am+v[j].distance_to(v[j-1]): continue
				var a:=corta_c(tr*v[j-1],tr*v[j],c,R-1); if a.size(): draw_line(a[0],a[1],Color(.04,.05,.07) if pas==0 else (Color(.42,.47,.54) if k<5 else Color(.27,.31,.37)),CW[k]*(1.75 if pas==0 else 1.15),false)
	var rt: PackedVector2Array=tr*juego.camino
	for j in range(1,rt.size()): var a:=corta_c(rt[j-1],rt[j],c,R-2); if a.size(): draw_line(a[0],a[1],Color(1,.78,.25),5.5,true)
	for s in sitios:
		var w:=Vector2(s[2],s[3]); var d:=w.distance_to(p); if d>420: continue
		var q: Vector2=tr*w; if q.distance_to(c)<R-9: marca(s[0],q,7.5)
		elif s[0] in["policia","hospital","centro","junta"]: marca(s[0],c+(q-c).normalized()*(R-6),6.5)
	if juego.estrellas>0: for a in juego.trafico.autos: if a.pol: var q: Vector2=tr*Vector2(a.c.global_position.x,a.c.global_position.z); draw_circle(c+(q-c).limit_length(R-5),5.5,Color(.2,.45,1) if fmod(Time.get_ticks_msec()*.004,1)<.5 else Color(1,.15,.1),true,-1,true)
	for g2 in juego.gente.lista: if g2.vivo and (g2.rol=="enemigo" or g2.rol=="furioso"): var q: Vector2=tr*Vector2(g2.n.global_position.x,g2.n.global_position.z); draw_circle(c+(q-c).limit_length(R-5),5,Color(0,0,0,.7),true,-1,true); draw_circle(c+(q-c).limit_length(R-5),3.8,Color(1,.2,.15),true,-1,true)
	if trama and trama.act.is_empty() and trama.siguiente().size(): letra_m(c+((tr*Vector2(trama.siguiente().w.x,trama.siguiente().w.z))-c).limit_length(R-6),8.5)
	if juego.meta!=Vector2.INF: var q: Vector2=tr*juego.meta; q=c+(q-c).limit_length(R-4); draw_circle(q,8,Color(0,0,0,.7),true,-1,true); draw_circle(q,6,Color(1,.78,.25),true,-1,true)
	draw_arc(c,R+2,0,TAU,72,Color(.03,.035,.045),8,true); draw_arc(c,R+4,0,TAU,72,Color(.80,.83,.86,.9),2.2,true); flecha(c,(juego.rumbo()-g)*-1.0,10); var n:=c+Vector2(0,-1).rotated(g)*(R+3); draw_circle(n,11,Color(.02,.025,.035),true,-1,true); draw_arc(n,11,0,TAU,24,Color(1,1,1,.8),1.6,true); tit(n+Vector2(-12,5.5),"N",15,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,24,false)
func flecha(c: Vector2, a: float, s: float) -> void:
	for k in[[1.45,Color(0,0,0,.8)],[1.0,Color.WHITE]]: draw_colored_polygon(PackedVector2Array([c+Vector2(0,-s*1.2*k[0]).rotated(a),c+Vector2(s*.8*k[0],s*k[0]).rotated(a),c+Vector2(0,s*.5).rotated(a),c+Vector2(-s*.8*k[0],s*k[0]).rotated(a)]),k[1])
func ruta(tr: Transform2D, r: Rect2) -> void:
	var v: PackedVector2Array=tr*juego.camino
	for j in range(1,v.size()): var a:=recorta(v[j-1],v[j],r); if a.size(): draw_line(a[0],a[1],Color(1,.78,.25),5,true)
func dibuja_mapa() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.085,.105,.135)); var tr:=Transform2D(0,Vector2(mz,mz),0,size*.5)*Transform2D(0,-mc); var r:=Rect2(Vector2.ZERO,size)
	for q in red.parques:
		var v: PackedVector2Array=tr*q; if r.has_point(v[0]) or r.has_point(v[v.size()/2]): if Geometry2D.triangulate_polygon(v).size(): draw_colored_polygon(v,Color(.13,.25,.17))
	calles(range(red.pts.size()),tr,clampf(mz*1.3,.35,2.2),r); ruta(tr,r)
	if mz>.55:
		var u:={}
		for i in red.pts.size():
			var a: Array=red.ar[i]; var n: String=red.nombres[a[8]]; if n=="" or u.has(n) or red.lon[i]<70: continue
			var q: Vector2=tr*red.pts[i][red.pts[i].size()/2]; if r.has_point(q): u[n]=1; txt(q+Vector2(-120,0),n,13,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,240)
	else: for b in Red.BARRIOS: if b[0]!="Ensanche de Vallecas" or b[1]==1858: tit(tr*Vector2(b[1],b[2])+Vector2(-150,0),b[0].to_upper(),18,AM,HORIZONTAL_ALIGNMENT_CENTER,300)
	for s in sitios:
		if mz<.3 and not s[0] in GRANDE: continue
		var q: Vector2=tr*Vector2(s[2],s[3]); if not r.grow(-6).has_point(q): continue
		marca(s[0],q,13 if s[0] in GRANDE else 10); if mz>.95 or (mz>.4 and s[0] in["policia","hospital","centro","junta","tren"]): tit(q+Vector2(-110,30),s[1],14,Color(1,1,1,.95),HORIZONTAL_ALIGNMENT_CENTER,220)
	if trama and trama.act.is_empty() and trama.siguiente().size(): var s: Dictionary=trama.siguiente(); letra_m(tr*Vector2(s.w.x,s.w.z),15); tit(tr*Vector2(s.w.x,s.w.z)+Vector2(-110,34),"Misión: "+s.t,15,AM,HORIZONTAL_ALIGNMENT_CENTER,220)
	var p: Vector3=juego.foco(); flecha(tr*Vector2(p.x,p.z),-juego.rumbo(),13); if juego.meta!=Vector2.INF: draw_circle(tr*juego.meta,9,Color(1,.78,.25),true,-1,true)
	tit(Vector2(30,48),"MAPA DEL BARRIO",28,AM); tit(Vector2(30,72),"Toca un sitio o una calle para que te lleve el GPS",15,Color(1,1,1,.85))
	for b in[[40.0,"x"],[size.y-126,"+"],[size.y-50,"-"]]: var o:=Vector2(size.x-46,b[0]); draw_circle(o,27,Color(.10,.115,.14,.85),true,-1,true); draw_arc(o,27,0,TAU,36,Color(1,1,1,.75),2,true); (icono_x(o,8) if b[1]=="x" else tit(o+Vector2(-30,10),b[1],32,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,60,false))
	txt(Vector2(0,size.y-10),"© OpenStreetMap  ·  © Dirección General del Catastro",12,Color(.75,.75,.75),HORIZONTAL_ALIGNMENT_CENTER,size.x)
func dibuja_menu() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.015,.018,.03,.86)); tit(Vector2(56,72),"PAUSA",50,AM); tit(Vector2(56,98),barrio+"  ·  "+hora_txt(),17,Color(1,1,1,.8)); tit(Vector2(size.x-476,62),"%d fps"%Engine.get_frames_per_second(),24,Color(.55,.9,.5),HORIZONTAL_ALIGNMENT_RIGHT,420); tit(Vector2(size.x-776,86),"Barrio: %s"%Engine.get_meta("barrio","—"),14,Color(1,1,1,.7),HORIZONTAL_ALIGNMENT_RIGHT,720); ops.clear()
	var l:=[["seguir","Seguir jugando"],["calidad","Calidad: "+["Baja","Media","Alta"][juego.calidad]],["hora","Adelantar 3 horas"],["lluvia","Suelo mojado: "+("sí" if juego.moj_q>.5 else "no")],["reflejos","Reflejos: "+("sí" if juego.refl_on else "no")],["poli","Policía: "+("sí" if juego.poli_on else "no, modo libre")],["estre","Quitar estrellas"],["deja","Abandonar misión"] if trama.act.size() else ["nueva","Partida nueva" if nueva_t<Time.get_ticks_msec() else "¿Seguro? Se borra todo"],["ir0","Ir al metro Villa de Vallecas"],["ir1","Ir a Santa Eugenia"],["ir2","Ir al Ensanche"],["",("Historia %d/%d"%[trama.hechas,trama.M.size()])+"  ·  %d bajas"%juego.bajas]]
	var fi:=6; var al:=minf(78,(size.y-160)/fi); var an:=(size.x-132)/2
	for i in l.size():
		var r:=Rect2(56+(i%2)*(an+20),118+(i/2)*al,an,al-12); var se: bool=juego.sel==i and mando; caja(r,Color(AM,.95) if i==0 else (Color(1,1,1,.24) if se else Color(1,1,1,.085)),14,Color(1,1,1,.9 if se else .16),2); tit(r.position+Vector2(26,r.size.y*.5+8),l[i][1],22,Color(.10,.08,.03) if i==0 else Color.WHITE,HORIZONTAL_ALIGNMENT_LEFT,-1,false); ops.append([r,l[i][0]])
	txt(Vector2(0,size.y-12),"© OpenStreetMap · Catastro · Ayuntamiento de Madrid (malla 3D, arbolado, locales y terrazas) · Poly Haven · MakeHuman",12,Color(.7,.7,.7),HORIZONTAL_ALIGNMENT_CENTER,size.x)

func letra_m(q: Vector2, r: float) -> void: draw_circle(q,r+2,Color(0,0,0,.75),true,-1,true); draw_circle(q,r,AM,true,-1,true); tit(q+Vector2(-20,r*.55),"!",int(r*1.7),Color(.12,.08,.02),HORIZONTAL_ALIGNMENT_CENTER,40,false)
## Misión en curso: objetivo, reloj, diálogo y aviso de lo que se puede hacer
func dibuja_trama(m: Vector4) -> void:
	var W:=size.x
	if trama.dial.size():
		var d: Array=trama.dial[0]; var s: String=d[1]; var t:=cabe(s,23,W*.62); var a: float=fb.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,t).x+48; var y:=size.y*.70; caja(Rect2((W-a)*.5,y-50,a,68),Color(.02,.025,.035,.72),12); tit(Vector2(0,y-26),d[0],16,AM,HORIZONTAL_ALIGNMENT_CENTER,W); tit(Vector2(0,y+3),s,t,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,W)
	elif trama.txt_obj!="":
		var s: String=trama.txt_obj; if trama.est.has("p"): var f3: Vector3=juego.foco(); var l:=Vector2(trama.est.p.x-f3.x,trama.est.p.z-f3.z).length(); if l>30: s+="   %d m"%(int(l/10)*10)
		var a: float=fb.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,19).x+40; caja(Rect2((W-a)*.5,m.y+2,a,36),Color(.02,.025,.035,.66),10); tit(Vector2(0,m.y+27),s,19,Color(1,.93,.75),HORIZONTAL_ALIGNMENT_CENTER,W)
	if trama.tiempo>0: tit(Vector2(0,m.y+76),"%d:%02d"%[int(trama.tiempo)/60,int(trama.tiempo)%60],34,Color.WHITE if trama.tiempo>15 else Color(1,.3,.22),HORIZONTAL_ALIGNMENT_CENTER,W)
	if trama.cerca.size() and trama.dial.is_empty() and gran=="": var b=bot.get("accion",[Vector2(W*.5,size.y-60),0]); tit(Vector2(b[0].x-200,b[0].y-44),trama.cerca.t+("   [L1]" if mando else ""),19,Color.WHITE,HORIZONTAL_ALIGNMENT_CENTER,400)
	if trama.final_t>0: var a:=clampf(trama.final_t,0,1); tit(Vector2(0,size.y*.36),trama.final_a,50,Color(AM,a) if not trama.final_a.contains("FALLIDA") and not trama.final_a.contains("PERDIDO") else Color(.95,.3,.22,a),HORIZONTAL_ALIGNMENT_CENTER,W); tit(Vector2(0,size.y*.36+32),trama.final_b,21,Color(1,1,1,a),HORIZONTAL_ALIGNMENT_CENTER,W)
func dibuja_tienda() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.015,.018,.03,.80)); var c: Color=SC.get(tienda.k,AM); marca(tienda.k,Vector2(84,62),26); tit(Vector2(126,76),tienda.n,38,Color.WHITE); tit(Vector2(size.x-476,76),"%s €"%miles(juego.dinero),32,Color(.50,.90,.44),HORIZONTAL_ALIGNMENT_RIGHT,420); ops.clear()
	var l: Array=tienda.f; var al:=minf(72,(size.y-215)/maxi(1,l.size()))
	for i in l.size():
		var x: Array=l[i]; var r:=Rect2(56,116+i*al,size.x-112,al-9); var se: bool=juego.sel==i and mando; var ya: bool=x[1]<0; var no: bool=not ya and juego.dinero<x[1]; caja(r,Color(1,1,1,.24 if se else .09),12,Color(1,1,1,.9 if se else .16),2); icono(x[3],r.position+Vector2(40,r.size.y*.5),17,Color(c.lightened(.35),.4 if ya else 1.0)); var t:=mini(23,int(r.size.y*.5))
		if tienda.k=="ropa": draw_circle(r.position+Vector2(40,r.size.y*.5),19,juego.ROPA[i][1].lightened(.08)); draw_arc(r.position+Vector2(40,r.size.y*.5),19,0,TAU,30,Color.WHITE,2,true)
		tit(r.position+Vector2(82,r.size.y*.5+t*.36),x[0],t,Color(1,1,1,.5 if ya else 1.0)); tit(Vector2(r.end.x-230,r.position.y+r.size.y*.5+t*.36),"Ya lo tienes" if ya else "%s €"%miles(x[1]),t,Color(.6,.65,.6) if ya else (Color(1,.4,.32) if no else Color(.55,.92,.5)),HORIZONTAL_ALIGNMENT_RIGHT,206); ops.append([r,x[2]])
	var s:=Rect2(56,size.y-88,size.x-112,60); var sc: bool=juego.sel==l.size() and mando; caja(s,Color(AM,.95),14,Color(1,1,1,.9 if sc else .1),3); tit(Vector2(s.position.x,s.position.y+38),"Salir",24,Color(.10,.08,.03),HORIZONTAL_ALIGNMENT_CENTER,s.size.x,false); ops.append([s,"cerrar"])
	if msj_t>0: tit(Vector2(0,size.y-98),msj,20,Color(1,.6,.5),HORIZONTAL_ALIGNMENT_CENTER,size.x)
