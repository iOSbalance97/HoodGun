shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tex: source_color, filter_linear_mipmap;
uniform vec3 tinte: source_color=vec3(1.);
varying float v; varying vec4 ic;
void vertex(){ic=INSTANCE_CUSTOM;vec3 w=MODEL_MATRIX[3].xyz;v=COLOR.r;VERTEX.xz+=vec2(sin(TIME*1.3+w.x+VERTEX.y),cos(TIME*1.1+w.z+VERTEX.x))*.035*VERTEX.y*.35;}
void fragment(){vec4 t=texture(tex,UV);ALPHA=t.a;ALPHA_SCISSOR_THRESHOLD=.42;
vec3 oto=mix(vec3(1.),vec3(1.45,1.0,.5),smoothstep(.7,1.,fract(ic.x))*.55);int g=int(ic.x);vec3 esp=g==1?vec3(1.5,1.28,.75):(g==2?vec3(.52,.62,.55):(g==3?vec3(.85,.15,1.05):(g==4?vec3(1.55,1.25,2.1):vec3(1.))));ALBEDO=t.rgb*v*tinte*esp*oto*mix(.82,1.18,fract(ic.x));ROUGHNESS=.8;SPECULAR=.15;BACKLIGHT=vec3(.12,.17,.04);if(!FRONT_FACING)NORMAL=-NORMAL;}
