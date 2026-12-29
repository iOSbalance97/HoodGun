shader_type spatial;
render_mode cull_disabled;
// 8 neón/luminoso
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
   vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;c=mix(vec3(.016,.021,.027),vec3(.36,.34,.30)*(.8+.2*sin(m.x*60.)),cor*.6);e=mix(vec3(1.,.63,.32),vec3(.75,.87,1.),step(.8,fract(s*5.9)))*on*mix(.5,1.3,UV.y)*(cor>.5?.5:.9);ru=.04;sp=.85;
   vec3 Rf=reflect(-V,wn);float fr=.16+.84*pow(1.-clamp(dot(V,wn),0.,1.),4.);float az=atan(Rf.x,Rf.z)*5.+wp.x*.035+wp.z*.03;float ed=.10+.30*texture(ruido,vec2(floor(az*2.2)*.137,.31)).r;float cs=smoothstep(ed-.01,ed+.03,Rf.y);
   vec3 rc=mix(mix(vec3(.13,.11,.10),vec3(.30,.24,.19),texture(ruido,vec2(az*.4,Rf.y*2.)).g),mix(vec3(.80,.82,.82),vec3(.34,.52,.80),clamp(Rf.y*1.6,0.,1.))*mix(.85,1.15,texture(ruido,Rf.xz/(abs(Rf.y)+.3)*.2).r),cs);
   e+=rc*fr*(1.-noche)*(cor>.5?.5:1.)*.62;sp=.35;ru=.12;}
  else{ru=.35;}}
 else if(t==2){float y=fract(m.y/.052);c*=mix(mix(.62,1.05,y),.88,lej);ru=.55;n=normalize(NORMAL+(VIEW_MATRIX*vec4(0.,(y-.5)*.7*(1.-lej),0.,0.)).xyz);}
 else if(t==3){float p=abs(fract(m.x/.115)-.5);float a=max(step(p,.085),max(step(tam.y-.05,m.y),step(m.y,.05)));float f=clamp(fwidth(m.x)*9.,0.,1.);ALPHA=mix(a,.45,f*.0)+f*.0;ALPHA_SCISSOR_THRESHOLD=.5;me=.6;ru=.4;}
 else if(t==4){float r=step(.5,fract(m.x/.34));c*=mix(1.,s<.45?1.55:1.,r)*mix(.85,1.08,man);ru=.95;sp=.1;BACKLIGHT=c*.5;}
 else if(t==5){float mar=max(borde(m,tam,.07),1.-step(.035,abs(m.x-tam.x*.5)));float bar=1.-step(.09,abs(fract(m.x/.14)-.5));float sup=step(tam.y-.55,m.y);if(mar>.5||(bar>.5&&sup<.5)){c*=1.6;ru=.35;me=.6;}else{c=vec3(.03,.035,.04);ru=.06;sp=.8;e=vec3(1.,.8,.55)*noche*.5;}}
 else if(t==6){float y=fract(m.y/.095);c*=mix(mix(.55,1.05,y),.82,lej)*mix(.8,1.1,man);ru=.45;me=.55;n=normalize(NORMAL+(VIEW_MATRIX*vec4(0.,(y-.5)*1.1*(1.-lej),0.,0.)).xyz);}
 else if(t==9){   // vestíbulo de edificio público: puertas de cristal, mostrador y luces
  float an=max(1.1,tam.x/max(1.,floor(tam.x/1.25)));float mar=max(borde(m,tam,.07),1.-step(.03,abs(mod(m.x+an*.5,an)-an*.5)));mar=max(mar,(1.-step(.025,abs(m.y-2.25))));
  if(mar>.5){c=vec3(.40,.42,.44);ru=.3;me=.7;}
  else{vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;vec3 Tg=vec3(wn.z,0.,-wn.x);float vn=max(dot(V,wn),.25);vec2 q=m-vec2(dot(V,Tg),V.y)/vn*3.2;
   float te=tam.y-.05;c=vec3(.52,.53,.52)*mix(.55,1.,clamp(q.y/te,0.,1.));
   if(q.y<.0){vec2 pq=vec2(q.x,q.y*3.);float aj=step(.5,fract(pq.x/1.2))+step(.5,fract(pq.y/1.2));c=mix(vec3(.30,.29,.27),vec3(.36,.35,.33),mod(aj,2.));}
   else if(q.y>te){float lz=step(.55,fract(q.x/1.6))*step(.4,fract((q.y-te)/.5));c=mix(vec3(.42),vec3(1.5,1.45,1.3),lz);}
   else{float mo=step(q.y,1.05)*step(abs(q.x-tam.x*.5),tam.x*.24);c=mix(c,vec3(.24,.16,.10)*(q.y>.98?1.7:1.),mo);float pa=step(1.35,q.y)*step(q.y,2.0)*step(abs(q.x-tam.x*.5),tam.x*.12);c=mix(c,vec3(.10,.22,.42),pa);
     float pt=step(q.y,2.05)*step(abs(abs(q.x-tam.x*.5)-tam.x*.40),.45);c=mix(c,vec3(.20,.21,.23),pt);}
   c*=.42;ru=.05;sp=.6;e=c*vec3(1.,.96,.88)*(.45+noche*1.6);}}
 else if(t==8){c=COLOR.rgb*2.;ru=.4;e=c*(.55+noche*3.2);}
 else{   // escaparate: cristal con género dentro, techo encendido y puerta
  float an=max(1.4,tam.x/max(1.,floor(tam.x/1.5)));float mar=max(borde(m,tam,.06),1.-step(.025,abs(mod(m.x+an*.5,an)-an*.5)));mar=max(mar,step(m.y,.10));
  if(mar>.5){c=mix(vec3(.09),vec3(.42),step(.5,fract(s*9.1)));ru=.35;me=.5;}
  else{vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;vec3 Tg=vec3(wn.z,0.,-wn.x);float vn=max(dot(V,wn),.25);vec2 q=m-vec2(dot(V,Tg),V.y)/vn*.55;q.y=clamp(q.y,.0,tam.y);
   vec3 par=mix(vec3(.30,.26,.20),vec3(.24,.28,.31),step(.5,fract(s*17.)));c=par*mix(.35,1.,q.y/tam.y);
   float fil=.46;float fy=fract(q.y/fil);vec2 id=vec2(floor(q.x/.17),floor(q.y/fil));float r1=fract(sin(dot(id,vec2(12.98,78.2))+s*90.)*43758.5);float r2=fract(r1*17.3);
   if(q.y<1.75){c*=.45;if(fy<.05)c=vec3(.34,.33,.31);else if(fy<.35+.45*r2&&abs(fract(q.x/.17)-.5)<.42){vec3 g=.5+.5*cos(6.283*(r1*.38+vec3(0.,.33,.67)+s*7.));c=mix(vec3(.34+.3*r2),g,.42)*.42;}}
   if(q.y>tam.y-.18)c=vec3(.8,.78,.7);
   float lj=clamp(fwidth(m.x)*5.,0.,1.);c=mix(c,par*.42,lj);c*=.55;ru=.04;sp=.55;e=c*vec3(1.,.93,.8)*(.30+noche*1.5);}}
 ALBEDO=c;ROUGHNESS=ru;METALLIC=me;SPECULAR=sp;EMISSION=e;NORMAL=FRONT_FACING||t!=4?n:-n;}
