class_name Ciudad extends Node3D
## Carga y descarga por zonas de 200 m el barrio real.
const T:=200.0
const BUF:=[2,1]
var radio:=3; var foco:=Vector3.ZERO
var mat:={}; var mallas:={}; var zonas:={}; var pend:={}; var listas:=[]; var mtx:=Mutex.new()
var hilo:=Thread.new(); var sem:=Semaphore.new(); var cola:=[]; var fin:=false
var suelos:=[]
var postes:={}      # rejilla de 20 m con obstáculos finos: [Vector2, radio]
var ruido: Texture2D
var primera:=false
const ARB:=["arbol","pino","cipres","platano","arbolito","carrasco","cedro","chopo"]
const VER:={platano=360.0,arbolito=240.0,carrasco=330.0,cedro=330.0,chopo=340.0,farola=260.0,semaforo=170.0,banco=70.0,papelera=60.0,contenedor=90.0,fuente=60.0,aparcabicis=60.0,parada=160.0,metro=200.0,toldo=190.0,aire=90.0,arbol=330.0,pino=330.0,cipres=300.0,coche=170.0,ciruelo=330.0,fernandina=200.0,bolardo=60.0,vallita=80.0,alcorque=60.0,templete=300.0,prensa=200.0,quiosco=170.0,mesa=80.0,sombrilla=130.0,jardinera=90.0,bici=70.0,mupi=130.0,cubo=90.0,prohibido=90.0,noaparcar=90.0,ascensor=170.0,carpa=200.0,farolillo=70.0,taxi=170.0,seto_bola=80.0,ac=150.0,antena=170.0,chimenea=200.0,deposito=330.0,placas=170.0,vallap=420.0,cajero=70.0,hidrante=70.0,totem=420.0,puenteluz=160.0,banderas=330.0,gasolinera=420.0,patrulla=170.0}
const COCHES:=["compacto","berlina","todocamino","furgoneta","familiar","deportivo"]
const PINT:=[Color(.8,.8,.8),Color(.03,.03,.035),Color(.35,.36,.38),Color(.55,.56,.58),Color(.42,.02,.02),Color(.02,.07,.26),Color(.75,.72,.66),Color(.05,.14,.1),Color(.85,.22,.02),Color(.80,.50,.02),Color(.03,.24,.36),Color(.22,.03,.06),Color(.62,.66,.70)]
static func malla(n: String, sub:="") -> Mesh:
	var e:=(load("res://modelos/%s.glb"%n) as PackedScene).instantiate(); var r: Mesh=null
	for m in e.find_children("*","MeshInstance3D",true,false):
		if sub=="" or String(m.name).begins_with(sub): r=m.mesh; break
	e.free(); return r
func sm(n: String, p:={}) -> ShaderMaterial:
	var m:=ShaderMaterial.new(); m.shader=load("res://shaders/%s.gdshader"%n)
	for k in p: m.set_shader_parameter(k,p[k])
	return m
func bucle() -> void:   # hilo propio: solo descomprime; las mallas se crean en el principal
	while true:
		sem.wait(); mtx.lock(); var q=cola.pop_front() if cola.size() else null; mtx.unlock()
		if fin: return
		if q!=null:
			if q[1]=="": var fo:=fotos(q[0],true); mtx.lock(); listas.append({k=q[0],nit=fo}); mtx.unlock()
			else: leer(q[0],q[1])
func _exit_tree() -> void:
	fin=true; sem.post(); if hilo.is_started(): hilo.wait_to_finish()
func preparar() -> void:
	hilo.start(bucle)
	ruido=load("res://texturas/ruido.png")
	for n in["suelo","muro"]: mat[n]=sm(n,{tc=load("res://texturas/%s_color.jpg"%n),tn=load("res://texturas/%s_normal.jpg"%n),ta=load("res://texturas/%s_arm.jpg"%n),ruido=ruido})
	mat.techo=mat.suelo.duplicate(); mat.techo.set_shader_parameter("tejado",true); mat.marca=sm("marca",{ruido=ruido}); mat.valla=sm("valla"); mat.pieza=sm("pieza",{ruido=ruido}); mat.detalle=mat.pieza; mat.balcon=mat.pieza; mat.bionda=mat.pieza; mat.puente=mat.suelo.duplicate(); mat.puente.set_shader_parameter("tejado",true); mat.jamba=mat.muro; mat.agua=sm("agua",{ruido=ruido}); mat.seto=sm("objeto",{modo=4,ruido=ruido})
	mat.obj=sm("objeto"); mat.toldo=sm("objeto",{modo=1}); mat.contenedor=sm("objeto",{modo=2}); mat.semaforo=sm("objeto",{modo=3});
	mat.pavi=sm("pavi",{ruido=ruido}); mat.taxi=Coche.material("familiar",1,true); mat.patrulla=Coche.material("todocamino",2,true); mat.cubo=mat.contenedor; mat.vallap=sm("objeto",{modo=6}); mat.totem=mat.vallap; mat.gasolinera=mat.vallap; mat.sombrilla=sm("objeto",{modo=5}); mat.seto_bola=sm("objeto",{modo=4})
	mat.hojas_ciruelo=sm("hojas",{tex=load("res://texturas/hojas.png"),tinte=Vector3(.85,.15,1.05)})
	mat.corteza=sm("corteza",{tex=load("res://texturas/corteza_color.jpg")})
	mat.hojas_arbol=sm("hojas",{tex=load("res://texturas/hojas.png"),tinte=Vector3(1,1,1)}); mat.hojas_pino=sm("hojas",{tex=load("res://texturas/hojas.png"),tinte=Vector3(.45,.62,.42)}); mat.hojas_cipres=sm("hojas",{tex=load("res://texturas/hojas.png"),tinte=Vector3(.38,.5,.34)})
	mat.hojas_platano=mat.hojas_arbol; mat.hojas_arbolito=mat.hojas_arbol; mat.hojas_carrasco=mat.hojas_pino; mat.hojas_chopo=mat.hojas_arbol; mat.hojas_cedro=sm("hojas",{tex=load("res://texturas/hojas.png"),tinte=Vector3(.5,.72,.62)})
	for k in VER:
		if k=="ciruelo": mallas[k]=mallas.arbolito; mallas[k+"_h"]=mallas.arbolito_h; mallas[k+"_l"]=mallas.arbolito_l
		elif k=="taxi": mallas[k]=malla("familiar","Completo")
		elif k=="patrulla": mallas[k]=malla("todocamino","Completo")
		elif k=="seto_bola":
			var bo:=SphereMesh.new(); bo.radius=.62; bo.height=1.0; bo.radial_segments=9; bo.rings=5; mallas[k]=bo
		elif k in ARB: mallas[k]=malla(k,"Tronco");mallas[k+"_h"]=malla(k,"Hojas");mallas[k+"_l"]=malla(k,"Lejos")
		elif k!="coche": mallas[k]=malla(k)
	for c in COCHES: mallas[c]=malla(c,"Completo")
	mat.haz=sm("haz",{fuerza=.075,color=Color(1,.76,.46)}); mat.mancha=sm("mancha")
	var cono:=SurfaceTool.new(); cono.begin(Mesh.PRIMITIVE_TRIANGLES); var N:=18
	for i in N:
		var a:=TAU*i/N; var b:=TAU*(i+1)/N
		for v in[[a,0],[b,0],[b,1],[a,0],[b,1],[a,1]]:
			var r:=.16 if v[1]==0 else 3.1
			cono.set_normal(Vector3(cos(v[0]),.38,sin(v[0])));cono.set_uv(Vector2(0,v[1]));cono.add_vertex(Vector3(cos(v[0])*r,8.75-8.7*v[1],1.5+sin(v[0])*r))
	mallas.haz=cono.commit()
	var pm:=PlaneMesh.new(); pm.size=Vector2(17,17); pm.center_offset=Vector3(0,.06,1.5); mallas.mancha=pm
func actualizar(p: Vector3) -> void:
	foco=p; var c:=Vector2i(floori(p.x/T),floori(p.z/T)); var falta:=[]
	for x in range(-radio,radio+1): for y in range(-radio,radio+1):
		var k:=c+Vector2i(x,y)
		if Vector2(x,y).length()>radio+.5 or zonas.has(k) or pend.has(k): continue
		falta.append([Vector2((k.x+.5)*T,(k.y+.5)*T).distance_to(Vector2(p.x,p.z)),k])
	falta.sort_custom(func(a,b): return a[0]<b[0])
	for f in falta:
		if pend.size()>=4: break
		var ruta:="res://mapa/z_%d_%d.bin"%[f[1].x,f[1].y]
		if not FileAccess.file_exists(ruta): zonas[f[1]]=null; continue
		pend[f[1]]=true; mtx.lock(); cola.append([f[1],ruta]); mtx.unlock(); sem.post()
	for k in zonas.keys():
		if (Vector2(k-c)).length()>radio+1.6:
			if zonas[k]!=null:
				for q in zonas[k].postes: postes.erase(q)
				zonas[k].nodo.queue_free()
			zonas.erase(k)
	mtx.lock(); var l=listas.pop_front() if listas.size() else null; mtx.unlock()
	if l!=null and l.has("nit"):
		var z=zonas.get(l.k)
		if z!=null:
			z.pide=false; z.hd=true
			if l.nit.has("f") and z.ml.has("foto"): z.ml.foto.set_shader_parameter("foto",ImageTexture.create_from_image(l.nit.f))
			if l.nit.has("c") and z.ml.has("suelo"): z.ml.suelo.set_shader_parameter("cenital",ImageTexture.create_from_image(l.nit.c))
	elif l!=null: pend.erase(l.k); montar(l)
	if pend.is_empty():
		for k in zonas:
			var z=zonas[k]
			if z==null or z.hd or z.pide or z.ml.is_empty() or Vector2((k.x+.5)*T-p.x,(k.y+.5)*T-p.z).length()>210.0: continue
			z.pide=true; mtx.lock(); cola.append([k,""]); mtx.unlock(); sem.post(); break
	for k in zonas:
		var z=zonas[k]
		if z==null: continue
		var cer:=maxi(absi(k.x-c.x),absi(k.y-c.y))<=1
		if cer and z.cuerpo==null and z.caras.size():
			z.cuerpo=StaticBody3D.new(); z.cuerpo.collision_layer=1; var s:=CollisionShape3D.new(); s.shape=z.forma; z.cuerpo.add_child(s); z.nodo.add_child(z.cuerpo); break
		elif not cer and z.cuerpo!=null: z.cuerpo.queue_free(); z.cuerpo=null
func lista(p: Vector3) -> bool:
	var c:=Vector2i(floori(p.x/T),floori(p.z/T))
	for x in range(-1,2): for y in range(-1,2):
		var k:=c+Vector2i(x,y)
		if not zonas.has(k) or (zonas[k]!=null and zonas[k].cuerpo==null and zonas[k].caras.size()): return false
	return true
func leer(k: Vector2i, ruta: String) -> void:
	var f:=FileAccess.open(ruta,FileAccess.READ); var n:=f.get_32(); var cb:=f.get_buffer(f.get_length()-4); var b:=cb.decompress(n,FileAccess.COMPRESSION_ZSTD if cb.decode_u32(0)==0xFD2FB528 else FileAccess.COMPRESSION_DEFLATE)
	var hn:=b.decode_u32(0); var cab: Dictionary=JSON.parse_string(b.slice(4,4+hn).get_string_from_utf8()); var o:=4+hn
	var caras:=PackedVector3Array(); var ms:=[]
	for s in cab.s:
		var nv:=int(s[1]);var ni:=int(s[2]); var a:=[]; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=v3(b.slice(o,o+nv*12)); o+=nv*12
		a[Mesh.ARRAY_NORMAL]=v3(b.slice(o,o+nv*12)); o+=nv*12
		a[Mesh.ARRAY_TEX_UV]=v2(b.slice(o,o+nv*8)); o+=nv*8
		a[Mesh.ARRAY_TEX_UV2]=v2(b.slice(o,o+nv*8)); o+=nv*8
		a[Mesh.ARRAY_COLOR]=v4(b.slice(o,o+nv*16)); o+=nv*16
		a[Mesh.ARRAY_INDEX]=b.slice(o,o+ni*4).to_int32_array(); o+=ni*4
		if s[0]=="foto": a[Mesh.ARRAY_CUSTOM0]=b.slice(o,o+nv*8).to_float32_array(); o+=nv*8
		if ni==0: continue
		ms.append([s[0],a])
		if s[0] in["suelo","muro","foto","techo","valla","seto","agua","puente","bionda"]:
			var vv: PackedVector3Array=a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var c2:=PackedVector3Array(); c2.resize(ix.size())
			for i in ix.size(): c2[i]=vv[ix[i]]
			caras.append_array(c2)
	var inst:={}
	for q in cab.i:
		var c:=int(cab.i[q]); inst[q]=b.slice(o,o+c*24).to_float32_array(); o+=c*24
	var hd:=Vector2((k.x+.5)*T-foco.x,(k.y+.5)*T-foco.z).length()<230.0; var fo:=fotos(k,hd)
	mtx.lock(); listas.append({hd=hd,fotos=fo,k=k,ms=ms,inst=inst,r=cab.r,caras=caras}); mtx.unlock()
func fotos(k: Vector2i, hd: bool) -> Dictionary:
	var fo:={}
	for q in["f","c"]:
		var rf:="res://fotos/%s_%d_%d.foto"%[q,k.x,k.y]
		if FileAccess.file_exists(rf):
			var im:=Image.new(); im.load_webp_from_buffer(FileAccess.get_file_as_bytes(rf))
			if not hd: im.shrink_x2()
			im.generate_mipmaps(); fo[q]=im
	return fo
func v3(b: PackedByteArray) -> PackedVector3Array:
	return b.to_vector3_array()
func v2(b: PackedByteArray) -> PackedVector2Array:
	return b.to_vector2_array()
func v4(b: PackedByteArray) -> PackedColorArray:
	return b.to_color_array()
func multi(f: PackedFloat32Array, q: String, tipo: int) -> MultiMesh:
	var n:=0
	for i in range(0,f.size(),6): if tipo<0 or int(f[i+4])==tipo: n+=1
	if n==0: return null
	var m:=MultiMesh.new(); m.transform_format=MultiMesh.TRANSFORM_3D; m.use_custom_data=true; m.instance_count=n
	var j:=0
	for i in range(0,f.size(),6):
		if tipo>=0 and int(f[i+4])!=tipo: continue
		var e:=1.0 if tipo>=0 else f[i+4]
		var giro: float=f[i+3]+(PI if tipo>=0 else 0.0)
		var bs:=Basis(Vector3.UP,giro); bs=bs.scaled_local(Vector3(e,1,1) if q=="toldo" else Vector3(e,e,e))
		if tipo>=0 or q=="mancha": bs=Basis(Quaternion(Vector3.UP,Red.normal(f[i],f[i+2],2.5 if tipo>=0 else 7.0)))*bs
		m.set_instance_transform(j,Transform3D(bs,Vector3(f[i],f[i+1],f[i+2])))
		m.set_instance_custom_data(j,PINT[int(f[i+5]*(PINT.size()-.01))] if tipo>=0 else Color(f[i+5],0,0,0)); j+=1
	return m
func montar(l: Dictionary) -> void:
	var fo:=ConcavePolygonShape3D.new(); fo.backface_collision=true; fo.set_faces(l.caras); l.forma=fo; l.mm={}
	for q in l.inst:
		if q=="coche":
			var fc: PackedFloat32Array=l.inst[q]; for i in range(0,fc.size(),6): if int(fc[i+5]*997.0)%16==0: fc[i+4]=5.0
			l.inst[q]=fc
			for i in 6: l.mm["coche%d"%i]=multi(l.inst[q],q,i)
		else: l.mm[q]=multi(l.inst[q],q,-1)
	var ml:={}
	if l.fotos.has("f"): ml.foto=mat.muro.duplicate(); ml.foto.set_shader_parameter("foto",ImageTexture.create_from_image(l.fotos.f)); ml.foto.set_shader_parameter("con_foto",1.0)
	if l.fotos.has("c"):
		var ce:=ImageTexture.create_from_image(l.fotos.c)
		for q in["suelo"]: ml[q]=mat[q].duplicate(); ml[q].set_shader_parameter("cenital",ce); ml[q].set_shader_parameter("con_cenital",1.0); ml[q].set_shader_parameter("origen",Vector2(l.k)*T); ml[q].set_shader_parameter("tejado",false)
		suelos.append(weakref(ml.suelo))
	var n:=Node3D.new(); add_child(n); var z:={nodo=n,cuerpo=null,caras=l.caras,forma=l.forma,postes=[],mm={},ml=ml,hd=l.hd,pide=false}
	for s in l.ms:
		var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,s[1],[],{},(Mesh.ARRAY_CUSTOM_RG_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) if s[0]=="foto" else 0); am.surface_set_material(0,ml.get(s[0],mat.get(s[0],mat.muro))); var i:=MeshInstance3D.new(); i.mesh=am; i.layers=3 if s[0] in["muro","foto","pieza","balcon","techo","puente","bionda"] else 1
		i.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if s[0] in["muro","foto","balcon","techo","seto","puente"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(i)
		if s[0] in["detalle","jamba"]: i.visibility_range_end=270.0
		elif s[0] in["balcon","bionda"]: i.visibility_range_end=430.0
	for q in l.mm:
		if l.mm[q]==null: continue
		var base:=q as String; qa=base
		if base.begins_with("coche"):
			poner(n,l.mm[q],mallas[COCHES[int(base.substr(5))]],Coche.material(COCHES[int(base.substr(5))],0,true),VER.coche,3); z.mm[q]=l.mm[q]
		elif mallas.has(base+"_h"):
			poner(n,l.mm[q],mallas[base],mat.corteza,VER[base]*.5,1)
			var hj:=multi(l.inst[q],q,-1); var pc:=poner(n,hj,mallas[base+"_h"],mat["hojas_"+base],210.0,3); pc.visibility_range_end_margin=0
			var pl:=poner(n,multi(l.inst[q],q,-1),mallas[base+"_l"],mat["hojas_"+base],VER[base]+110.0,1); pl.visibility_range_begin=210.0; pl.visibility_range_begin_margin=0
		else:
			if base in["taxi","patrulla"]: z.mm[q]=l.mm[q]
			poner(n,l.mm[q],mallas[base],mat.get(base,mat.obj),VER[base],3 if base in["farola","semaforo","parada","metro","templete","prensa","quiosco","carpa","fernandina"] else 1)
			if base=="fernandina":
				var h2:=poner(n,multi(l.inst[q],"mancha",-1),mallas.mancha,mat.mancha,220.0,1); h2.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if base=="farola":
				var h:=poner(n,multi(l.inst[q],q,-1),mallas.haz,mat.haz,90.0,1); h.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.add_to_group("haces")
				h=poner(n,multi(l.inst[q],"mancha",-1),mallas.mancha,mat.mancha,300.0,1); h.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for q in l.inst:
		var f: PackedFloat32Array=l.inst[q]
		if q=="coche":
			for i in range(0,f.size(),6):
				var D: Array=Coche.DAT[COCHES[int(f[i+4])]]; pon(z,l.k,q,i,Vector2(f[i],f[i+2]),f[i+3]+PI,D[1]*.5-.04,D[0]*.5-.06,1.45,f[i+1])
		elif CAJAS.has(q):
			var b: Array=CAJAS[q]
			for i in range(0,f.size(),6):
				for w in b: var g: float=f[i+3]; pon(z,l.k,q,i,Vector2(f[i]+cos(g)*w[0]+sin(g)*w[1],f[i+2]-sin(g)*w[0]+cos(g)*w[1]),g,w[2],w[3],w[4],f[i+1])
		elif PALOS.has(q):
			for i in range(0,f.size(),6): pon(z,l.k,q,i,Vector2(f[i],f[i+2]),0.0,PALOS[q]*(f[i+4] if q in["arbol","platano","pino","cedro"] else 1.0),0.0,4.0 if PALOS[q]<.5 else 7.0,f[i+1])
	qa=""
	for r in l.r: rotulo(n,r)
	zonas[l.k]=z
var qa:=""
func poner(n: Node3D, mm: MultiMesh, m: Mesh, ma: Material, ver: float, cap: int) -> MultiMeshInstance3D:
	mm.mesh=m; var i:=MultiMeshInstance3D.new(); i.multimesh=mm; if qa!="": i.set_meta("q",qa)
	i.material_override=ma; i.layers=cap
	i.visibility_range_end=ver+150.0; n.add_child(i); return i
const COLR:={pharmacy=Color(.02,.42,.13),supermarket=Color(.75,.05,.05),bank=Color(.05,.12,.4),restaurant=Color(.3,.08,.04),bar=Color(.45,.1,.04),cafe=Color(.24,.12,.05),fast_food=Color(.7,.25,.02),bakery=Color(.5,.3,.1),hairdresser=Color(.3,.06,.3),school=Color(.1,.25,.4),fruta=Color(.05,.3,.08),carne=Color(.5,.04,.05),pescado=Color(.03,.25,.4),ropa=Color(.12,.12,.14),optica=Color(.02,.3,.45),salud=Color(.03,.35,.33),taller=Color(.12,.14,.18),casas=Color(.55,.2,.02),suerte=Color(.02,.3,.25),tabaco=Color(.32,.16,.05),movil=Color(.08,.1,.5),bazar=Color(.55,.03,.12),libre=Color(.45,.3,.02),texto=Color(.2,.08,.05),bus=Color(.02,.15,.45),metro=Color(.02,.1,.45)}
static var _fn: FontVariation
static func _negra() -> Font:
	if _fn==null: _fn=FontVariation.new(); _fn.base_font=ThemeDB.fallback_font; _fn.variation_embolden=1.0; _fn.variation_transform=Transform2D(Vector2(.88,0),Vector2(0,1),Vector2.ZERO)
	return _fn
const NEON:={"bar":Color(1,.35,.25),"fast_food":Color(1,.75,.15),"suerte":Color(.3,1,.5),"cafe":Color(1,.6,.3),"hairdresser":Color(1,.35,.8),"movil":Color(.3,.75,1),"restaurant":Color(1,.45,.2)}
func rotulo(n: Node3D, r: Array) -> void:
	var t:=String(r[1]); if t=="": return
	var k:=Node3D.new(); k.position=Vector3(r[2],r[3],r[4]); k.rotation.y=r[5]; n.add_child(k)
	if r[0]=="portico": portico(k,t); return
	if r[0]=="vel": velocidad(k,t); return
	if r[0]=="gran":           # letrero grande de un sitio: alto|color|texto
		var p:=t.split("|"); var h:=float(p[0]); var g:=Label3D.new(); g.text=p[2]; g.font=_negra(); g.font_size=110; g.pixel_size=h/80.0; g.outline_size=10; g.outline_modulate=Color(.02,.02,.03,.9); g.modulate=Color.html(p[1]); g.layers=3; g.visibility_range_end=clampf(h*420,160,750); g.double_sided=false; g.alpha_cut=Label3D.ALPHA_CUT_DISCARD; g.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; g.width=9000; k.add_child(g); return
	var an:=clampf(t.length()*.2+.5,1.6,5.4); var chico: bool=r[0] in["bus","metro"]
	var col: Color=COLR.get(r[0],Color.from_hsv(fmod(t.hash()*.0001,1.0),.55,.22))
	if not chico:
		var b:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=Vector3(an,.62,.14); b.mesh=bm; var m:=StandardMaterial3D.new(); m.albedo_color=col; m.roughness=.35; b.material_override=m; b.layers=3; b.visibility_range_end=160; k.add_child(b); m.emission_enabled=true;m.emission=col;m.emission_energy_multiplier=.4
	var l:=Label3D.new(); l.text=t.to_upper() if NEON.has(r[0]) and not chico else t; l.font=_negra(); l.font_size=64; l.pixel_size=.0052 if not chico else .003; l.outline_size=0; l.position.z=.09 if not chico else .78; l.modulate=Color(1,1,1);
	if not chico and NEON.has(r[0]) and t.hash()%5<3: l.modulate=NEON[r[0]].lerp(Color.WHITE,.25); l.outline_size=9; l.outline_modulate=Color(NEON[r[0]],.55)
	l.layers=3; l.visibility_range_end=75; l.double_sided=false; l.width=an/.0052; k.add_child(l)
	var w:=l.font_size*t.length()*.0052*.52
	if not chico and w>an-.3: l.pixel_size*=(an-.3)/w
	if r[0]=="pharmacy":
		for s in[Vector3(.9,.28,.16),Vector3(.28,.9,.16)]:
			var b:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=s; b.mesh=bm; var m:=StandardMaterial3D.new(); m.albedo_color=Color(0,.5,.12); m.emission_enabled=true; m.emission=Color(.05,1,.25); m.emission_energy_multiplier=2.5; b.material_override=m; b.position=Vector3(0,1.1,.5); b.rotation.y=PI/2; b.layers=3; b.visibility_range_end=250; k.add_child(b)
static var _gris: StandardMaterial3D; static var _azul: StandardMaterial3D; static var _blan: StandardMaterial3D; static var _rojo: StandardMaterial3D
static func liso(c: Color, me:=0.0, em:=0.0) -> StandardMaterial3D:
	var m:=StandardMaterial3D.new(); m.albedo_color=c; m.metallic=me; m.roughness=.45
	if em>0: m.emission_enabled=true; m.emission=c; m.emission_energy_multiplier=em
	return m
func bloque(k: Node3D, t: Vector3, p: Vector3, m: Material, ver: float) -> void:
	var b:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=t; b.mesh=bm; b.material_override=m; b.position=p; b.layers=3; b.visibility_range_end=ver; k.add_child(b)
func texto(k: Node3D, t: String, p: Vector3, alto: float, ancho: float, col: Color, ver: float) -> void:
	var l:=Label3D.new(); l.text=t; l.font_size=64; l.outline_size=0; l.modulate=col; l.position=p; l.layers=3; l.double_sided=false; l.visibility_range_end=ver; l.pixel_size=alto/64.0
	var f:=ThemeDB.fallback_font; var w:=0.0
	for q in t.split("\n"): w=maxf(w,f.get_string_size(q,HORIZONTAL_ALIGNMENT_LEFT,-1,64).x)
	if w*l.pixel_size>ancho: l.pixel_size=ancho/w
	k.add_child(l)
## Banderola de autovía: poste a la derecha y panel azul sobre los carriles, con destino y número de salida reales
func portico(k: Node3D, t: String) -> void:
	if _gris==null: _gris=liso(Color(.42,.44,.46),.6); _azul=liso(Color(.0,.09,.42),0,.25); _blan=liso(Color(.85,.85,.85),0,.2); _rojo=liso(Color(.7,.02,.02),0,.2)
	var q:=t.split("|"); var ls:=q[2].split("\n"); var h:=.75+ls.size()*.62+(.6 if q[1]!="" else 0.0); var y:=6.0+h*.5
	bloque(k,Vector3(.34,7.6,.34),Vector3(0,3.8,0),_gris,420); bloque(k,Vector3(7.2,.26,.26),Vector3(-3.5,6.5,0),_gris,420); bloque(k,Vector3(7.2,.2,.2),Vector3(-3.5,7.4,0),_gris,420)
	bloque(k,Vector3(5.5,h+.16,.06),Vector3(-4.1,y,.2),_blan,420); bloque(k,Vector3(5.36,h,.08),Vector3(-4.1,y,.21),_azul,420)
	var yy:=y+h*.5-.42
	if q[1]!="": texto(k,q[1],Vector3(-4.1,yy,.27),.42,5.0,Color(1,.86,.25),300); yy-=.6
	for l in ls: texto(k,l,Vector3(-4.1,yy,.27),.46,5.0,Color.WHITE,300); yy-=.62
	if q[0]!="": bloque(k,Vector3(1.9,.62,.08),Vector3(-2.3,y+h*.5+.4,.21),_azul,420); texto(k,"Salida "+q[0],Vector3(-2.3,y+h*.5+.4,.27),.34,1.75,Color.WHITE,260)
func velocidad(k: Node3D, t: String) -> void:
	if _gris==null: portico(Node3D.new(),"||x")
	bloque(k,Vector3(.09,2.9,.09),Vector3(0,1.45,0),_gris,160)
	for q in[[.45,_rojo,.05],[.35,_blan,.065]]:
		var b:=MeshInstance3D.new(); var c:=CylinderMesh.new(); c.top_radius=q[0]; c.bottom_radius=q[0]; c.height=.03; c.radial_segments=24; c.rings=1; b.mesh=c; b.material_override=q[1]; b.rotation.x=PI/2; b.position=Vector3(0,2.65,q[2]); b.layers=3; b.visibility_range_end=200; k.add_child(b)
	texto(k,t,Vector3(0,2.65,.09),.36,.52,Color(.02,.02,.02),120)
## Coche aparcado más cercano: devuelve [zona, clave, índice, transform, color] o []
func aparcado(p: Vector3, r: float) -> Array:
	var c:=Vector2i(floori(p.x/T),floori(p.z/T)); var m:=r; var o:=[]
	for x in range(-1,2): for y in range(-1,2):
		var z=zonas.get(c+Vector2i(x,y))
		if z==null: continue
		for q in z.mm:
			var mm: MultiMesh=z.mm[q]
			for i in mm.instance_count:
				var t:=mm.get_instance_transform(i); var d:=t.origin.distance_to(p)
				if d<m: m=d; o=[mm,q,i,t,mm.get_instance_custom_data(i)]
	return o
## Objetos que paran a personas y coches. Cajas: [dx,dz,medio ancho,medio largo,alto] en el espacio del objeto; palos: radio
const CAJAS:={parada=[[0,-.72,2.0,.08,2.4],[0,-.35,1.0,.28,.5]],contenedor=[[0,0,.86,.54,1.4]],banco=[[0,-.05,.9,.27,.55]],mupi=[[0,0,.63,.12,2.4]],cajero=[[0,.04,.39,.26,1.9]],prensa=[[0,0,2.35,1.6,3.2]],quiosco=[[0,0,2.0,1.55,2.7]],ascensor=[[0,0,1.3,1.3,2.8]],jardinera=[[0,0,.74,.31,.7]],cubo=[[0,0,.6,.4,1.1]],aparcabicis=[[0,0,.92,.08,.8]],bici=[[0,0,.2,.85,.9]],vallita=[[0,0,1.0,.06,.9]],totem=[[0,0,1.1,.35,6.0]],taxi=[[0,0,.87,2.28,1.45]],patrulla=[[0,0,.90,2.18,1.6]],gasolinera=[[-3.2,0,.35,1.1,1.8],[3.2,0,.35,1.1,1.8]]}
const PALOS:={farola=.13,semaforo=.12,arbol=.22,pino=.24,cipres=.24,platano=.26,arbolito=.10,carrasco=.24,cedro=.28,chopo=.24,ciruelo=.12,fernandina=.14,fuente=.26,templete=4.9,mesa=.5,hidrante=.17,papelera=.23,bolardo=.07,noaparcar=.06,prohibido=.06,banderas=.10}
## Lo que se puede arrancar de un golpe: [velocidad mínima, masa, lo que frena]
const ROMPE:={farola=[11,60,.72],semaforo=[7,40,.82],papelera=[2.5,12,.96],banco=[7,45,.78],mupi=[8,50,.75],cubo=[4,25,.9],contenedor=[9,120,.6],mesa=[2,10,.97],bolardo=[7,14,.9],noaparcar=[3.5,12,.95],prohibido=[3.5,12,.95],hidrante=[6,30,.85],aparcabicis=[5,20,.92],bici=[2.5,12,.97],vallita=[4,14,.94],arbolito=[9,40,.75],jardinera=[8,70,.7],banderas=[9,40,.8],fernandina=[12,70,.7]}
func pon(z: Dictionary, k: Vector2i, q: String, i: int, p: Vector2, g: float, a: float, b: float, alto: float, y: float) -> void:
	var c:=Vector2i((p/20.0).floor())
	if not postes.has(c): postes[c]=[]
	z.postes.append(c); postes[c].append([p,a,q,g,b,alto,y,k,i/6])
func borra_poste(e: Array) -> void:
	var c:=Vector2i((e[0]/20.0).floor()); var v: Array=postes.get(c,[])
	for x in range(-1,2): for y in range(-1,2):
		v=postes.get(c+Vector2i(x,y),[])
		for i in range(v.size()-1,-1,-1): if v[i][2]==e[2] and v[i][7]==e[7] and v[i][8]==e[8]: v.remove_at(i)
## Arranca un objeto de su sitio: desaparece de la zona y sale volando con su peso
func rompe(e: Array, v: Vector3) -> void:
	var z=zonas.get(e[7]); if z==null: return
	var tr:=Transform3D(); var hay:=false
	for n in z.nodo.get_children():
		if n is MultiMeshInstance3D and n.has_meta("q") and n.get_meta("q")==e[2]:
			var mm: MultiMesh=n.multimesh; if e[8]>=mm.instance_count: continue
			if not hay: tr=mm.get_instance_transform(e[8]); hay=true
			mm.set_instance_transform(e[8],Transform3D(Basis(),Vector3(0,-80,0)))
	borra_poste(e); if not hay: return
	var b:=RigidBody3D.new(); b.mass=ROMPE[e[2]][1]; b.collision_layer=0; b.collision_mask=1; var ms: Mesh=mallas[e[2]]; var ab:=ms.get_aabb(); var s:=CollisionShape3D.new(); var bx:=BoxShape3D.new(); bx.size=ab.size.max(Vector3(.12,.12,.12)); s.shape=bx; s.position=ab.get_center(); b.add_child(s)
	var m:=MeshInstance3D.new(); m.mesh=ms; m.material_override=mat.get(e[2],mat.obj) if not mallas.has(e[2]+"_h") else mat.corteza; b.add_child(m)
	if mallas.has(e[2]+"_h"): var h:=MeshInstance3D.new(); h.mesh=mallas[e[2]+"_h"]; h.material_override=mat["hojas_"+e[2]]; b.add_child(h)
	b.center_of_mass_mode=RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; b.center_of_mass=ab.get_center(); add_child(b); b.global_transform=Transform3D(tr.basis.orthonormalized(),tr.origin+Vector3(0,.12,0)); b.linear_velocity=v*.7+Vector3(0,minf(4,1.2+v.length()*.12),0); b.angular_velocity=Vector3(v.z,randf_range(-2,2),-v.x)*.22
	get_tree().create_timer(14).timeout.connect(b.queue_free)
## Coche aparcado de una caja de colisión: devuelve lo mismo que aparcado()
func de_poste(e: Array) -> Array:
	var z=zonas.get(e[7]); if z==null: return []
	for q in z.mm:
		var mm: MultiMesh=z.mm[q]
		for i in mm.instance_count: var t:=mm.get_instance_transform(i); if Vector2(t.origin.x,t.origin.z).distance_to(e[0])<.4 and t.origin.y>-50: return [mm,q,i,t,mm.get_instance_custom_data(i)]
	return []
## ¿Hay un coche u objeto alto entre dos puntos? Devuelve [fracción, entrada] o []
func tapa(a: Vector3, b: Vector3, solo_alto:=1.0) -> Array:
	var a2:=Vector2(a.x,a.z); var d:=Vector2(b.x,b.z)-a2; var L:=d.length(); var vis:={}; var mt:=1.0; var me=null
	for s in int(L/12)+2:
		var c:=Vector2i(((a2+d*minf(1,s*12.0/maxf(L,.01)))/20.0).floor())
		for x in range(-1,2): for y in range(-1,2):
			var cc:=c+Vector2i(x,y); if vis.has(cc): continue
			vis[cc]=1
			for e in postes.get(cc,[]):
				if e[4]<=0 or e[5]<solo_alto: continue
				var u: Vector2=(a2-e[0]).rotated(e[3]); var v: Vector2=d.rotated(e[3]); var t0:=0.0; var t1:=mt
				for q in[[u.x,v.x,e[1]],[u.y,v.y,e[4]]]:
					if absf(q[1])<1e-6:
						if absf(q[0])>q[2]: t0=2.0
						continue
					var m0: float=(-q[2]-q[0])/q[1]; var m1: float=(q[2]-q[0])/q[1]; t0=maxf(t0,minf(m0,m1)); t1=minf(t1,maxf(m0,m1))
				if t0<t1 and a.y+(b.y-a.y)*t0<e[6]+e[5] and t0>.0: mt=t0; me=e
	return [mt,me] if me!=null else []
func quitar(a: Array) -> void:
	a[0].set_instance_transform(a[2],Transform3D(Basis.IDENTITY,Vector3(0,-60,0)))
	var p:=Vector2(a[3].origin.x,a[3].origin.z); var c:=Vector2i((p/20.0).floor())
	for x in range(-1,2): for y in range(-1,2):
		var v: Array=postes.get(c+Vector2i(x,y),[])
		for i in range(v.size()-1,-1,-1): if v[i][2] in["coche","taxi","patrulla"] and v[i][0].distance_to(p)<.6: v.remove_at(i)
	if a[1]=="patrulla":      # se lleva también su puente de luces
		var z=zonas.get(Vector2i(floori(p.x/T),floori(p.y/T)))
		if z!=null: for n in z.nodo.get_children(): if n is MultiMeshInstance3D and n.get_meta("q","")=="puenteluz": for i in n.multimesh.instance_count: if n.multimesh.get_instance_transform(i).origin.distance_to(a[3].origin)<2.4: n.multimesh.set_instance_transform(i,Transform3D(Basis(),Vector3(0,-80,0)))
## Círculo contra los objetos: [punto del que apartarse, cuánto, tipo, entrada]
func choque_poste(p: Vector2, r: float) -> Array:
	var c:=Vector2i((p/20.0).floor()); var o:=[]; var mx:=0.0
	for x in range(-1,2): for y in range(-1,2):
		for q in postes.get(c+Vector2i(x,y),[]):
			if q[4]<=0:
				var d: float=p.distance_to(q[0]); var h: float=r+q[1]-d
				if h>mx: mx=h; o=[q[0],h,q[2],q]
			else:
				if absf(p.x-q[0].x)+absf(p.y-q[0].y)>q[1]+q[4]+r*2: continue
				var u: Vector2=(p-q[0]).rotated(q[3]); var k:=Vector2(clampf(u.x,-q[1],q[1]),clampf(u.y,-q[4],q[4])); var n:=u-k; var h:=0.0
				if n.length_squared()>1e-6: h=r-n.length(); n=n.normalized()
				else:
					var ax: float=q[1]-absf(u.x); var ay: float=q[4]-absf(u.y)
					if ax<ay: n=Vector2(signf(u.x) if u.x!=0 else 1.0,0); h=r+ax
					else: n=Vector2(0,signf(u.y) if u.y!=0 else 1.0); h=r+ay
				if h>mx: mx=h; o=[p-n.rotated(-q[3]),h,q[2],q]
	return o
