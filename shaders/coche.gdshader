shader_type spatial;
global uniform float noche;
instance uniform vec4 pintura: source_color=vec4(.5,.5,.5,1.);
instance uniform vec4 luces=vec4(0.,0.,0.,0.); // faros, freno, tipo(0 normal,1 taxi,2 policía), daño
uniform bool multi=false;
varying vec4 ic; varying vec3 lp;
void vertex(){ic=multi?INSTANCE_CUSTOM:pintura;lp=VERTEX;}
void fragment(){int r=int(COLOR.r*12.);vec3 a=ic.rgb;float ru=.28,me=.35,sp=.5;vec3 e=vec3(0);float far=multi?0.:luces.x;float fre=multi?0.:luces.y;float tipo=multi?(ic.a<.5?1.:0.):luces.z;
 if(r==0){CLEARCOAT=1.;CLEARCOAT_ROUGHNESS=.04;
  if(tipo>.5&&tipo<1.5){a=vec3(.86);if(abs(lp.z*.8+lp.y-.35)<.13&&abs(lp.x)>.7)a=vec3(.7,.03,.03);}
  if(tipo>1.5){a=vec3(.05,.09,.25);if(lp.y>.62&&lp.y<.86&&abs(lp.x)>.6)a=fract(lp.z*1.6+step(.74,lp.y)*.5)<.5?vec3(.9,.85,.1):vec3(.1,.2,.6);if(lp.y>1.2)a=vec3(.85);}
  a*=1.-.5*luces.w*(multi?0.:1.);
  float j=min(abs(lp.z+.62),min(abs(lp.z-.38),abs(lp.z-1.2)));if(j<.006&&abs(lp.x)>.6&&lp.y>.32)a*=.15;}
 else if(r==1){a=vec3(.012,.015,.018);ru=.03;sp=.9;me=0.;}
 else if(r==2){a=vec3(.018);ru=.65;me=0.;}
 else if(r==3){a=vec3(.75);ru=.15;me=1.;}
 else if(r==4){a=vec3(.75,.78,.8);ru=.08;me=.6;e=vec3(1.,.93,.8)*far*6.;}
 else if(r==5){a=vec3(.35,.01,.01);ru=.12;e=vec3(1.,.02,.01)*(far*1.2+fre*5.+.05);}
 else if(r==6){a=vec3(.022);ru=.9;me=0.;}
 else if(r==7){a=vec3(.5,.51,.53);ru=.25;me=.9;}
 else if(r==8){a=vec3(.8);ru=.5;me=0.;}
 ALBEDO=a;ROUGHNESS=ru;METALLIC=me;SPECULAR=sp;EMISSION=e;}
