shader_type spatial;
global uniform float noche;
uniform int modo=0; // 0 normal 1 toldo 2 contenedor 3 semáforo 4 seto
global uniform float reloj;
uniform sampler2D ruido: repeat_enable, filter_linear_mipmap;
varying vec4 ic; varying vec3 lp; varying vec3 wp;
void vertex(){ic=INSTANCE_CUSTOM;lp=VERTEX;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 if(modo==3)ic.x=atan(MODEL_MATRIX[2].x,MODEL_MATRIX[2].z);}
void fragment(){vec3 a=COLOR.rgb;float r=UV.x;vec3 e=vec3(0);
 if(modo==1){vec3 c=ic.x<.4?vec3(.08,.3,.14):(ic.x<.75?vec3(.75,.3,.07):vec3(.1,.2,.42));a=mix(c,vec3(.8,.76,.62),step(.62,fract(lp.x*4.))*step(.35,ic.x));r=.9;}
 if(modo==2&&a.r>.5){a*=ic.x<.3?vec3(.06,.2,.55):(ic.x<.55?vec3(.75,.6,.05):(ic.x<.75?vec3(.07,.3,.12):vec3(.32,.33,.34)));}
 if(modo==6&&a.r>.9&&a.g>.9&&a.b>.9){float h=fract(ic.x*7.31);a=h<.17?vec3(.72,.05,.06):h<.34?vec3(.03,.20,.55):h<.5?vec3(.90,.50,.03):h<.67?vec3(.05,.42,.24):h<.84?vec3(.45,.06,.35):vec3(.06,.07,.09);r=.4;}
 if(modo==5&&a.r>.5&&a.r>=a.b){a*=ic.x<.4?vec3(.62,.05,.05):(ic.x<.6?vec3(.05,.22,.12):vec3(.78,.74,.62));r=.9;}
 if(modo==4){float n1=texture(ruido,wp.xz*.7+wp.y*.6).r,n2=texture(ruido,vec2(wp.x+wp.y,wp.z-wp.y)*3.1).g;a=mix(vec3(.022,.045,.012),vec3(.075,.125,.032),n1*.45+smoothstep(.35,.7,n2)*.6);r=.95;}
 if(COLOR.a<.75&&modo!=4)e=a*(noche*(COLOR.a<.55?5.:.75)+.03);
 if(modo==3&&lp.z>.19){float t=fract(reloj/36.+(abs(sin(ic.x))>.707?.5:0.));int f=t<.42?2:(t<.5?1:0);
  for(int i=0;i<3;i++){vec2 d=lp.xy-vec2(0.,3.03-float(i)*.28);if(length(d)<.105){vec3 c=i==0?vec3(1.,.05,.02):(i==1?vec3(1.,.55,.02):vec3(.03,1.,.35));a=c*.12;if(i==f)e=c*4.;}}}
 ALBEDO=a;ROUGHNESS=r;METALLIC=UV.y;EMISSION=e;}
