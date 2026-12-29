shader_type spatial;
render_mode cull_disabled;
// carrocería con atlas pintado (color+máscara de pintura, y rugosidad/metal/luz) y piezas sueltas por código de región
global uniform float noche;
instance uniform vec4 pintura: source_color=vec4(.5,.5,.5,1.);
instance uniform vec4 luces=vec4(0.,0.,0.,0.); // faros, freno, tipo, daño
instance uniform vec4 puerta=vec4(0.); // x: +alto carrocería sin puerta, -alto solo la puerta; y,z: de dónde a dónde; w: bajo
uniform bool multi=false;
uniform sampler2D ac: source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D am: filter_linear_mipmap_anisotropic;
uniform vec4 espejo=vec4(0.);   // zona de rotulación que se voltea en el otro lado
uniform vec4 espejo2=vec4(0.);
uniform float librea=0.;
varying vec4 ic; varying vec3 lp; varying vec3 ln;
void vertex(){ic=multi?INSTANCE_CUSTOM:pintura;lp=VERTEX;ln=NORMAL;}
void fragment(){int r=int(COLOR.r*12.);bool ab=!multi&&abs(puerta.x)>.1;if(ab){bool en=lp.x<-.5&&lp.z>puerta.y&&lp.z<puerta.z&&lp.y>puerta.w&&lp.y<abs(puerta.x);if(en==(puerta.x>0.))discard;}vec3 p=librea>.5?vec3(.84,.85,.86):ic.rgb;vec3 a=p;float ru=.28,me=.35,sp=.5;vec3 e=vec3(0);float far=multi?0.:luces.x;float fre=multi?0.:luces.y;
 if(r==11){vec2 u=UV;if(librea>.5&&lp.x>0.&&abs(ln.x)>.5){if(u.x>espejo.x&&u.x<espejo.z&&u.y>espejo.y&&u.y<espejo.w)u.x=espejo.x+espejo.z-u.x;else if(u.x>espejo2.x&&u.x<espejo2.z&&u.y>espejo2.y&&u.y<espejo2.w)u.x=espejo2.x+espejo2.z-u.x;}
  vec4 q=texture(ac,u);vec3 m=texture(am,u).rgb;float t=q.a;
  a=mix(q.rgb,p*q.rgb,t);ru=mix(m.r,.30,t);me=mix(m.g,.25,t);sp=mix(m.r<.12?.95:.5,.5,t);
  CLEARCOAT=t;CLEARCOAT_ROUGHNESS=.03;
  a*=1.-.5*luces.w*(multi?0.:1.)*t;
  float b=m.b;if(b>.22&&b<.45)e=q.rgb*(far*5.+.12);else if(b>=.5&&b<.8)e=vec3(1.,.03,.015)*(q.r)*(far*1.+fre*5.+.05);else if(b>=.8)e=q.rgb*.10;
  a*=mix(.62,1.,smoothstep(.05,.55,lp.y));}
 else if(r==0){CLEARCOAT=1.;CLEARCOAT_ROUGHNESS=.04;}
 else if(r==1){a=vec3(.35,.38,.42);ru=.02;sp=.9;me=1.;}
 else if(r==2){a=vec3(.016);ru=.7;me=0.;}
 else if(r==3){a=vec3(.62);ru=.18;me=1.;}
 else if(r==6){a=vec3(.020);ru=.85;me=0.;}
 else if(r==7){a=vec3(.40,.41,.43);ru=.22;me=.9;}
 if(ab&&!FRONT_FACING&&r==11){a=vec3(.022,.021,.020);ru=.9;me=0.;sp=.2;e=vec3(0.);CLEARCOAT=0.;NORMAL=-NORMAL;}
 if(!FRONT_FACING&&r!=11)NORMAL=-NORMAL;
 ALBEDO=a;ROUGHNESS=ru;METALLIC=me;SPECULAR=sp;EMISSION=e;}
