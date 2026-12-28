class_name Sonido
static var c:={}; static var tx: Texture2D
static func de(n: String, bucle:=false) -> AudioStream:
	var k:=n+str(bucle)
	if not c.has(k):
		var s: AudioStreamWAV=load("res://sonidos/%s.wav"%n).duplicate()
		if bucle: s.loop_mode=AudioStreamWAV.LOOP_FORWARD; s.loop_begin=0; s.loop_end=int(s.get_length()*s.mix_rate)
		c[k]=s
	return c[k]
static func suena(p: Node, n: String, pos: Vector3, db:=0.0, tono:=1.0) -> void:
	var a:=AudioStreamPlayer3D.new(); a.stream=de(n); a.volume_db=db; a.pitch_scale=tono*randf_range(.93,1.07); a.unit_size=9; a.max_distance=140; p.add_child(a); a.global_position=pos; a.play(); a.finished.connect(a.queue_free)
static func suave() -> Texture2D:
	if tx==null:
		var g:=GradientTexture2D.new(); var gr:=Gradient.new(); gr.colors=[Color(1,1,1,1),Color(1,1,1,0)]; g.gradient=gr; g.fill=GradientTexture2D.FILL_RADIAL; g.fill_from=Vector2(.5,.5); g.fill_to=Vector2(.5,0); g.width=64; g.height=64; tx=g
	return tx
