extends Node
## Carga los barrios que haya en la carpeta del juego (app Archivos > HoodGun) antes de abrir la partida.
const AYUDA:="Copia en esta carpeta el archivo HoodGun-barrio.pck y vuelve a abrir el juego.\nPara actualizar el barrio, sustituye el archivo por el nuevo.\n"
func _ready() -> void:
	var f:=FileAccess.open("user://LEEME.txt",FileAccess.WRITE)
	if f: f.store_string(AYUDA); f.close()
	var l:=[]
	for n in DirAccess.get_files_at("user://"):
		if n.to_lower().ends_with(".pck") and n.to_lower().contains("barrio"): l.append(n)
	l.sort_custom(func(a,b): return FileAccess.get_modified_time("user://"+a)<FileAccess.get_modified_time("user://"+b))
	var est:="falta el archivo (se ve el provisional)"
	for n in l:
		if ProjectSettings.load_resource_pack("user://"+n,true): est="instalado"
		elif est!="instalado": est="archivo dañado, cópialo otra vez"
	if est=="instalado" and FileAccess.file_exists("res://mapa/barrio.txt"): est=FileAccess.get_file_as_string("res://mapa/barrio.txt").strip_edges()
	Engine.set_meta("barrio",est); print("BARRIO ",est)
	get_tree().change_scene_to_file.call_deferred("res://principal.tscn")
