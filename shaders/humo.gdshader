shader_type spatial;
// bocanada de humo: disco suave que mira a la cámara
render_mode unshaded,fog_disabled,cull_disabled,depth_draw_never,shadows_disabled;
void vertex(){MODELVIEW_MATRIX=VIEW_MATRIX*mat4(vec4(normalize(INV_VIEW_MATRIX[0].xyz)*length(MODEL_MATRIX[0].xyz),0.),vec4(normalize(INV_VIEW_MATRIX[1].xyz)*length(MODEL_MATRIX[1].xyz),0.),vec4(normalize(INV_VIEW_MATRIX[2].xyz),0.),MODEL_MATRIX[3]);}
void fragment(){float r=length(UV-.5)*2.;float a=clamp(COLOR.a,0.,1.)*pow(clamp(1.-r,0.,1.),1.3);ALBEDO=clamp(COLOR.rgb,vec3(0.),vec3(1.))*.8;ALPHA=a;}
