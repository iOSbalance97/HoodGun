shader_type spatial;
render_mode cull_disabled;
varying vec2 k;
void vertex(){k=UV2;}
void fragment(){vec2 p=UV;float a;if(k.x>.5)a=step(.35,p.y);else{float d=distance(CAMERA_POSITION_WORLD,(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz);float g=.1+.0*d;a=max(step(abs(fract(p.x*7.)-.5),g),max(step(abs(p.y-1.7),.03),step(abs(p.y-.25),.03)));a=max(a,step(abs(fract(p.x/2.5)-.5),.012));}
ALPHA=a;ALPHA_SCISSOR_THRESHOLD=.5;ALBEDO=k.x>.5?vec3(.5):vec3(.06,.12,.09);METALLIC=.5;ROUGHNESS=.45;}
