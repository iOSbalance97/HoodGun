shader_type spatial;
uniform sampler2D tex: source_color, repeat_enable, filter_linear_mipmap;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){ALBEDO=texture(tex,vec2(atan(p.z,p.x)*.32,p.y*.5)).rgb*.8;ROUGHNESS=.95;}
