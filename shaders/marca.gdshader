shader_type spatial;
uniform sampler2D ruido: filter_linear_mipmap, repeat_enable;
global uniform float mojado;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){float d=texture(ruido,wp.xz*.35).r;if(d>.66)discard;ALBEDO=vec3(.74,.74,.71)*mix(1.05,.72,d)*COLOR.rgb*2.;ROUGHNESS=mix(.7,.25,mojado);}
