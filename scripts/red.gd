class_name Red extends RefCounted
## Red real de calles y aceras: rutas, tráfico, nombres de calle y minimapa.
var nodos: PackedVector2Array; var ar: Array; var nombres: Array
var pn: PackedVector2Array; var pa: Array
var sal: Array=[]   # por nodo: [arista, sentido]
var psal: Array=[]  # por nodo peatonal: [otro, es_cruce]
var pts: Array=[]; var lon: PackedFloat32Array=[]
var rej: Dictionary={}; var prej: Dictionary={}
var astar:=AStar2D.new(); var libre:=AStar2D.new(); var todo:=[]; var pie:=AStar2D.new()
var parques: Array=[]
const C:=100.0
const BARRIOS:=[["Casco de Villa de Vallecas",-34,120],["Santa Eugenia",1040,-480],["Ensanche de Vallecas",1858,1420],["Ensanche de Vallecas",1300,1000],["Ensanche de Vallecas",2500,2100],["La Gavia",300,1450],["Congosto",220,800],["Palomeras",-1900,-900],["Mercamadrid",-1900,1700],["Los Berrocales",3500,415],["Polígono de Vallecas",-700,2300]]
## Relieve: cota del terreno en cualquier punto (misma rejilla triangular con la que se cortan las calles)
static var _k:=PackedInt32Array(); static var _g:=PackedFloat32Array()
static func alt(x: float, z: float) -> float:
	if _g.is_empty(): return 0.0
	var n:=_k[2]; var u:=clampf((x-_k[0])/_k[4],0,n-1.001); var v:=clampf((z-_k[1])/_k[4],0,_k[3]-1.001); var i:=int(u); var j:=int(v); u-=i; v-=j
	var o:=j*n+i; var q:=_g[o]; var d:=_g[o+n+1]
	if u>=v: return q+(_g[o+1]-q)*u+(d-_g[o+1])*v
	return q+(_g[o+n]-q)*v+(d-_g[o+n])*u
static func alt3(p: Vector3) -> float: return alt(p.x,p.z)
static func normal(x: float, z: float, r:=6.0) -> Vector3: return Vector3(alt(x-r,z)-alt(x+r,z),2*r,alt(x,z-r)-alt(x,z+r)).normalized()
static func leer_relieve() -> void:
	_g.clear()
	if not FileAccess.file_exists("res://mapa/alto.bin"): return
	var f:=FileAccess.open("res://mapa/alto.bin",FileAccess.READ); _k=f.get_buffer(20).to_int32_array(); f.get_float(); var b:=f.get_buffer(f.get_length()-24); _g.resize(_k[2]*_k[3])
	for i in _g.size(): _g[i]=b.decode_s16(i*2)*.01
func cargar() -> void:
	leer_relieve()
	var f:=FileAccess.open("res://mapa/red.bin",FileAccess.READ); var n:=f.get_32()
	var j: Dictionary=JSON.parse_string(f.get_buffer(f.get_length()-4).decompress(n,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
	for p in j.nodos: nodos.append(Vector2(p[0],p[1]))
	for p in j.pn: pn.append(Vector2(p[0],p[1]))
	ar=j.aristas; nombres=j.nombres; pa=j.pa
	for i in nodos.size(): sal.append([]); todo.append([]); astar.add_point(i,nodos[i]); libre.add_point(i,nodos[i])
	for i in pn.size(): psal.append([])
	for i in ar.size():
		var a: Array=ar[i]; a[0]=int(a[0]);a[1]=int(a[1]);a[8]=int(a[8]);a[10]=int(a[10])
		var v:=PackedVector2Array()
		for k in range(0,a[2].size(),2): v.append(Vector2(a[2][k],a[2][k+1]))
		pts.append(v); var l:=0.0
		for k in range(1,v.size()):
			l+=v[k].distance_to(v[k-1]); var c:=Vector2i(((v[k]+v[k-1])*.5/C).floor())
			for d in maxi(1,int(v[k].distance_to(v[k-1])/C)+1):
				var cc:=Vector2i((v[k-1].lerp(v[k],(d+.5)/maxi(1,int(v[k].distance_to(v[k-1])/C)+1))/C).floor())
				if not rej.has(cc): rej[cc]=[]
				rej[cc].append([i,k])
		lon.append(l); sal[a[0]].append([i,1])
		if a[3]==0: sal[a[1]].append([i,-1])
		todo[a[0]].append([i,1]); todo[a[1]].append([i,-1])
		if a[0]!=a[1]: libre.connect_points(a[0],a[1])
		if a[0]!=a[1]: astar.connect_points(a[0],a[1],a[3]==0)
	for p in pa:
		var a:=int(p[0]);var b:=int(p[1]);psal[a].append([b,int(p[2])]);psal[b].append([a,int(p[2])])
		var cc:=Vector2i((pn[a]/C).floor())
		if not prej.has(cc): prej[cc]=[]
		prej[cc].append(a)
	for i in pn.size(): pie.add_point(i,pn[i])
	for p in pa: if int(p[0])!=int(p[1]): pie.connect_points(int(p[0]),int(p[1]))
	for p in j.parques:
		var v:=PackedVector2Array()
		for k in range(0,p.size(),2): v.append(Vector2(p[k],p[k+1]))
		parques.append(v)
func cerca(p: Vector2, r:=1) -> Array:  # [arista, distancia_en_arista, punto, separación]
	var mejor:=[-1,0.0,p,1e9]; var c:=Vector2i((p/C).floor())
	for x in range(-r,r+1): for y in range(-r,r+1):
		for s in rej.get(c+Vector2i(x,y),[]):
			var v: PackedVector2Array=pts[s[0]]; var q:=Geometry2D.get_closest_point_to_segment(p,v[s[1]-1],v[s[1]]); var d:=q.distance_to(p)
			if d<mejor[3]:
				var l:=0.0
				for k in range(1,s[1]): l+=v[k].distance_to(v[k-1])
				mejor=[s[0],l+q.distance_to(v[s[1]-1]),q,d]
	return mejor
func aristas_en(p: Vector2, r: int) -> Array:
	var o:={}; var c:=Vector2i((p/C).floor())
	for x in range(-r,r+1): for y in range(-r,r+1):
		for s in rej.get(c+Vector2i(x,y),[]): o[s[0]]=1
	return o.keys()
## Punto y dirección a "d" metros de la arista, ya en su carril.
func en(a: int, sent: int, d: float, carril: int) -> Array:
	var v: PackedVector2Array=pts[a]; var e: Array=ar[a]; var s: float=d if sent>0 else lon[a]-d; s=clampf(s,0,lon[a])
	var k:=1; var l:=0.0
	while k<v.size()-1 and l+v[k].distance_to(v[k-1])<s: l+=v[k].distance_to(v[k-1]); k+=1
	var dir:=(v[k]-v[k-1]).normalized(); var p:=v[k-1]+dir*(s-l); var der:=Vector2(-dir.y,dir.x) # derecha en el plano XZ
	var off: float; var n: int=carriles(a)
	if e[3]==1: off=e[6]-e[7]/2.0+e[7]*(carril%n+.5)/n
	else: off=e[6]+sent*(e[7]/2.0*((carril%n)+.5)/n)
	return [p+der*off,dir*sent]
## Cota de la calzada a "d" metros de la arista (sube a puentes y enlaces).
func cota(a: int, sent: int, d: float, p: Vector2) -> float:
	var e: Array=ar[a]
	if e.size()<13: return alt(p.x,p.y)
	var v: PackedVector2Array=pts[a]; var s: float=clampf(d if sent>0 else lon[a]-d,0,lon[a]); var k:=1; var l:=0.0
	while k<v.size()-1 and l+v[k].distance_to(v[k-1])<s: l+=v[k].distance_to(v[k-1]); k+=1
	var y0=e[12][k-1]; var y1=e[12][k]
	if y0==null or y1==null: return alt(p.x,p.y)
	return lerpf(y0,y1,clampf((s-l)/maxf(.01,v[k].distance_to(v[k-1])),0,1))
func carriles(a: int) -> int:
	return maxi(1,int(ar[a][4])) if ar[a][3]==1 else maxi(1,int(ar[a][4])/2)
func ruta(a: Vector2,b: Vector2,urg:=false) -> PackedVector2Array:
	var g:=libre if urg else astar; var i:=g.get_closest_point(a);var j:=g.get_closest_point(b)
	var ids:=g.get_id_path(i,j,true); var o:=PackedVector2Array()
	for k in range(1,ids.size()):
		var hecho:=false
		for s in (todo if urg else sal)[ids[k-1]]:
			var e: Array=ar[s[0]]
			if (e[1] if s[1]>0 else e[0])==ids[k]:
				var v: PackedVector2Array=pts[s[0]].duplicate()
				if s[1]<0: v.reverse()
				o.append_array(v); hecho=true; break
		if not hecho: o.append(nodos[ids[k]])
	return o
## Camino a pie por las aceras
func apie(a: Vector2, b: Vector2) -> PackedVector2Array: return pie.get_point_path(pie.get_closest_point(a),pie.get_closest_point(b),true)
func barrio(p: Vector2) -> String:
	var m:=1e9; var n:=""
	for b in BARRIOS:
		var d:=p.distance_to(Vector2(b[1],b[2]))
		if d<m: m=d;n=b[0]
	return n
