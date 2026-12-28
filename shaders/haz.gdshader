shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
global uniform float noche;
uniform vec3 color: source_color=vec3(1.,.8,.55);uniform float fuerza=.1;uniform float largo=8.;
varying float k; varying vec3 n; varying vec3 vp;
void vertex(){k=UV.y;n=normalize((MODELVIEW_MATRIX*vec4(NORMAL,0.)).xyz);vp=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){float f=abs(dot(normalize(n),normalize(-vp)));float c=smoothstep(0.,1.,f)*pow(1.-k,1.6)*smoothstep(1.,3.5,-vp.z);ALBEDO=color*c*fuerza*noche*smoothstep(90.,30.,-vp.z);}
