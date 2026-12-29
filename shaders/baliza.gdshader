shader_type spatial;
// columna de luz de los puntos de misión y de las tiendas
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform vec3 color: source_color=vec3(1.,.78,.25);
void fragment(){float y=1.-UV.y*2.;y=clamp(UV.y*2.,0.,1.);float b=pow(y,2.2)*(.42+.10*sin(TIME*3.))+smoothstep(.93,1.,y)*.6;ALBEDO=color*b;ALPHA=clamp(b,0.,1.);}
