shader_type spatial;
instance uniform vec4 arriba: source_color=vec4(.13,.15,.18,1.);
instance uniform vec4 abajo: source_color=vec4(.10,.14,.24,1.);
instance uniform vec4 piel: source_color=vec4(.78,.55,.43,1.);
instance uniform vec4 pelo: source_color=vec4(.07,.045,.03,1.);
instance uniform float poli=0.;
uniform sampler2D ruido: repeat_enable, filter_linear_mipmap;
varying vec3 lp;
void vertex(){lp=vec3(UV.x,UV.y,0.);}
void fragment(){int r=int(COLOR.r*10.);vec3 a=piel.rgb;float ru=.55;float t=texture(ruido,UV*.9).r;float hilo=texture(ruido,UV*vec2(9.,9.)).r;
 if(r==0){a*=mix(.93,1.06,t);a=mix(a,vec3(.55,.24,.21),COLOR.g*.55);BACKLIGHT=vec3(.08,.03,.02);}
 else if(r==1){a=arriba.rgb*mix(.8,1.12,t)*mix(.9,1.08,hilo);ru=.85;if(poli>.5&&abs(UV.y/4.-1.27)<.035)a=vec3(.7,.8,.1);}
 else if(r==2){a=abajo.rgb*mix(.75,1.15,t)*mix(.85,1.12,hilo);ru=.9;}
 else if(r==3){a=vec3(.035,.03,.028);ru=.5;}
 else if(r==4||r==8){a=pelo.rgb*mix(.6,1.5,texture(ruido,UV*vec2(5.,.5)).r);ru=.88;if(r==8)a=mix(piel.rgb,pelo.rgb,.72);}
 else if(r==5){a=mix(vec3(.75,.73,.7),vec3(.06,.035,.02),COLOR.g);ru=.05;}
 else if(r==6){a=vec3(.12);ru=.8;}
 else a=vec3(.03,.04,.09);
 ALBEDO=a;ROUGHNESS=ru;SPECULAR=.35;}
