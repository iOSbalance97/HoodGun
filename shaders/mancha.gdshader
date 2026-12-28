shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
global uniform float noche;
uniform vec3 color: source_color=vec3(1.,.74,.45);uniform float fuerza=.32;
varying float d;
void vertex(){d=distance((MODEL_MATRIX*vec4(0.,0.,0.,1.)).xyz,CAMERA_POSITION_WORLD);}
void fragment(){float r=length(UV-.5)*2.;ALBEDO=color*pow(max(0.,1.-r),2.)*fuerza*noche*smoothstep(26.,48.,d);}
