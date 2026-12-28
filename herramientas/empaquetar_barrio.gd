extends SceneTree
## godot --headless --script herramientas/empaquetar_barrio.gd -- <origen> <salida.pck> <texto>
func _init() -> void:
	var a:=OS.get_cmdline_user_args(); var o:=a[0]; var p:=PCKPacker.new(); p.pck_start(a[1]); var n:=0
	for q in DirAccess.get_files_at(o+"/fotos"):
		if not q.begins_with("c_"): continue
		p.add_file("res://fotos/"+q,o+"/fotos/"+q); var z:=q.replace("c_","z_").replace(".foto",".bin"); p.add_file("res://mapa/"+z,o+"/mapa/"+z); n+=1
	var t:="/tmp/barrio.txt"; var f:=FileAccess.open(t,FileAccess.WRITE); f.store_string(a[2]); f.close(); p.add_file("res://mapa/barrio.txt",t)
	print("zonas ",n," ",p.flush()); quit()
