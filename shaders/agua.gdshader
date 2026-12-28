shader_type spatial;
uniform sampler2D ruido: repeat_enable;uniform sampler2D reflejo: source_color, repeat_disable;uniform float con_reflejo=0.;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){vec2 n=vec2(texture(ruido,wp.xz*.12+TIME*.015).r,texture(ruido,wp.zx*.1-TIME*.013).g)-.5;vec3 N=normalize(vec3(n.x*.35,1.,n.y*.35));
vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;float f=.04+.96*pow(1.-clamp(V.y,0.,1.),4.);ALBEDO=vec3(.03,.24,.32)*(1.-f);ROUGHNESS=.04;
if(con_reflejo>.5)EMISSION=texture(reflejo,vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+N.xz*.05).rgb*f;NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz);}
