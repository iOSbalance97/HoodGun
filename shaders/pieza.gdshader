shader_type spatial;
render_mode cull_disabled;
// piezas de fachada: 0 liso 1 ventana 2 persiana 3 barandilla 4 toldo 5 portal 6 cierre 7 escaparate
global uniform float noche;
uniform sampler2D ruido: repeat_enable, filter_linear_mipmap;
varying flat vec2 d; varying vec3 wp; varying vec3 wn;
void vertex(){d=UV2;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=NORMAL;}
float borde(vec2 m,vec2 t,float g){vec2 b=min(m,t-m);return 1.-step(g,min(b.x,b.y));}
void fragment(){int t=int(d.x);float s=fract(d.x);vec2 tam=vec2(floor(d.y)/100.,fract(d.y)*10.);vec2 m=UV*tam;vec3 c=COLOR.rgb*2.;
 float man=texture(ruido,wp.xz*.13+wp.y*.17).r;float ru=.75,me=0.,sp=.4;vec3 e=vec3(0);vec3 n=NORMAL;float lej=clamp(fwidth(m.y)*14.,0.,1.);
 if(t==0){c*=mix(.82,1.08,man);}
 else if(t==1){int k=int(max(1.,floor(tam.x/.8+.4)));float w=tam.x/float(k);float mx=mod(m.x,w);float mar=borde(m,tam,.05);mar=max(mar,1.-step(.028,min(mx,w-mx)));
  if(mar<.5){float cor=step(.45,fract(s*7.3))*step(fract(s*3.1)*.5,abs(UV.x-.5)*1.4);float on=step(.55,fract(s*13.7))*noche;
   vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;c=mix(vec3(.016,.021,.027),vec3(.36,.34,.30)*(.8+.2*sin(m.x*60.)),cor*.6);e=mix(vec3(1.,.63,.32),vec3(.75,.87,1.),step(.8,fract(s*5.9)))*on*mix(.5,1.3,UV.y)*(cor>.5?.5:.9);ru=.04;sp=.85;}
  else{ru=.35;}}
 else if(t==2){float y=fract(m.y/.052);c*=mix(mix(.62,1.05,y),.88,lej);ru=.55;n=normalize(NORMAL+(VIEW_MATRIX*vec4(0.,(y-.5)*.7*(1.-lej),0.,0.)).xyz);}
 else if(t==3){float p=abs(fract(m.x/.115)-.5);float a=max(step(p,.085),max(step(tam.y-.05,m.y),step(m.y,.05)));float f=clamp(fwidth(m.x)*9.,0.,1.);ALPHA=mix(a,.45,f*.0)+f*.0;ALPHA_SCISSOR_THRESHOLD=.5;me=.6;ru=.4;}
 else if(t==4){float r=step(.5,fract(m.x/.34));c*=mix(1.,s<.45?1.55:1.,r)*mix(.85,1.08,man);ru=.95;sp=.1;BACKLIGHT=c*.5;}
 else if(t==5){float mar=max(borde(m,tam,.07),1.-step(.035,abs(m.x-tam.x*.5)));float bar=1.-step(.09,abs(fract(m.x/.14)-.5));float sup=step(tam.y-.55,m.y);if(mar>.5||(bar>.5&&sup<.5)){c*=1.6;ru=.35;me=.6;}else{c=vec3(.03,.035,.04);ru=.06;sp=.8;e=vec3(1.,.8,.55)*noche*.5;}}
 else if(t==6){float y=fract(m.y/.095);c*=mix(mix(.55,1.05,y),.82,lej)*mix(.8,1.1,man);ru=.45;me=.55;n=normalize(NORMAL+(VIEW_MATRIX*vec4(0.,(y-.5)*1.1*(1.-lej),0.,0.)).xyz);}
 else{float mar=max(borde(m,tam,.06),1.-step(.03,abs(mod(m.x,1.6)-.8)));if(mar>.5){c=vec3(.25);ru=.3;me=.7;}else{c=mix(vec3(.05,.05,.055),vec3(.3,.25,.2),texture(ruido,UV*vec2(.7,.5)+s*7.).r*.5*step(UV.y,.7));ru=.05;sp=.85;e=vec3(1.,.88,.7)*(noche*.9+.02);}}
 ALBEDO=c;ROUGHNESS=ru;METALLIC=me;SPECULAR=sp;EMISSION=e;NORMAL=FRONT_FACING||t!=4?n:-n;}
