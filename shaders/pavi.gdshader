shader_type spatial;
// suelos de la plaza y el paseo, dibujados por código: uv2.x = tipo (0 losa en rombo, 2 ladrillo, 3 granito, 4 losa con cintas, 5 barro, 6 tierra, 7 baldosa; 11 adoquín y 12 ladrillo de calzada, con uv=(distancia,desvío))
global uniform float mojado;
uniform sampler2D ruido: repeat_enable, filter_linear_mipmap;
varying vec3 wp; varying flat float ti;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
// junta suavizada con la distancia para que no parpadee
float junta(vec2 m,vec2 t,float g,vec2 f){vec2 q=abs(fract(m/t)-.5)*t;vec2 d=t*.5-q;vec2 w=max(f,vec2(.004));vec2 a=1.-smoothstep(vec2(g)-w*.5,vec2(g)+w*.5,d);a*=clamp(vec2(g*2.5)/w,0.,1.);return max(a.x,a.y);}
vec3 losa(vec2 p,vec2 t,vec3 c,float v,vec2 f,out float j){vec2 i=floor(p/t);j=junta(p,t,.006,f);float k=clamp(1.-max(f.x,f.y)*2.2,0.,1.);return c*mix(1.,mix(1.-v,1.+v,h(i)),k);}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;ti=UV2.x;}
void fragment(){int t=int(ti);vec2 p=wp.xz;vec3 a;float j=0.;float ru=.82;vec2 f=fwidth(p);
 vec3 CL=vec3(.27,.268,.262),OS=vec3(.105,.108,.115),RO=vec3(.29,.175,.145),GR=vec3(.30,.293,.275),LA=vec3(.205,.085,.068);
 if(t==0){vec2 q=vec2(p.x+p.y,p.y-p.x)*.70711;vec2 fq=fwidth(q);a=losa(p,vec2(.6,.4),CL,.10,f,j);vec2 c=q/4.4;vec2 r=abs(fract(c)-.5)*4.4;vec2 l=2.2-r;   // l: distancia a la retícula
  float cin=min(l.x,l.y);float nudo=max(l.x,l.y);if(cin<.21&&nudo>.75)a=losa(q,vec2(.42,.42),OS,.12,fq,j);
  vec2 id=floor(c);if(h(id+3.)<.34&&max(r.x,r.y)<.85)a=losa(q,vec2(.42,.42),RO,.10,fq,j);if(nudo<.42&&h(floor(c+.5))<.5)a=losa(q,vec2(.42,.42),RO,.10,fq,j);}
 else if(t==4||t==7){a=losa(p+vec2(floor(p.y/.4)*.3,0.),vec2(.6,.4),CL*1.04,.09,f,j);
  if(t==4){vec2 c=vec2(9.,10.5);vec2 r=abs(fract((p+vec2(1.5,3.))/c)-.5)*c;vec2 l=c*.5-r;float m=min(l.x,l.y);if(m<.22||(m>.75&&m<1.0))a=losa(p,vec2(.4,.4),OS,.12,f,j);else if(max(r.x,r.y*.9)<.9)a=losa(p,vec2(.4,.4),RO,.1,f,j);}
  else{float e=abs(fract(p.y/6.)-.5)*6.;if(e<.2)a=losa(p,vec2(.4,.4),OS,.12,f,j);}}
 else if(t==2){float s=mod(floor(p.y/.105),2.);a=losa(p+vec2(s*.105,0.),vec2(.21,.105),LA,.22,f,j);float e=abs(fract((p.x*.83+p.y*.56)/5.5)-.5)*5.5;if(e<.12)a=losa(p,vec2(.3,.24),GR*.8,.1,f,j);ru=.88;}
 else if(t==3){a=losa(p,vec2(.5,.3),GR,.10,f,j);}
 else if(t==5){vec2 q=p;a=losa(q,vec2(.4,.2),mix(vec3(.36,.15,.09),vec3(.42,.22,.13),h(floor(q/vec2(1.2,.8)))),.18,f,j);ru=.6;}
 else if(t==6){float n=texture(ruido,p*.35).r;a=mix(vec3(.10,.07,.045),vec3(.17,.125,.08),n);a=mix(a,vec3(.07,.12,.03),smoothstep(.55,.7,texture(ruido,p*.11).r)*.8);ru=.98;}
 else{vec2 u=UV;vec2 fu=fwidth(u);float b=abs(u.y);
  if(b>2.12){a=losa(u,vec2(.6,.42),GR*.92,.08,fu,j);}
  else if(t==12){vec2 q=u;float s=mod(floor(q.y/.1),2.);a=losa(q+vec2(s*.1,0.),vec2(.2,.1),LA*1.05,.24,fu,j);if(min(fract(u.x/20.),1.)<.0)a=GR;}
  else{float e=mod(u.x,6.5);if(e<.42)a=losa(u,vec2(.42,.6),GR,.08,fu,j);else{float s=mod(floor(u.y/.16),2.);a=losa(u+vec2(s*.12,0.),vec2(.24,.16),vec3(.125,.126,.134),.20,fu,j);if(b<.17)a=losa(u,vec2(.3,.34),vec3(.15,.15,.155),.1,fu,j);}}
  ru=.72;}
 float man=texture(ruido,p*.045).r,fin=texture(ruido,p*.9).r;a*=mix(.80,1.12,man)*mix(.93,1.05,fin);a*=mix(1.,.42,j);
 float ch=texture(ruido,p*.021+.3).r;a*=mix(1.,.86,smoothstep(.6,.72,ch));
 ALBEDO=a*mix(1.,.6,mojado);ROUGHNESS=mix(ru,.12,mojado*.8);SPECULAR=.35;}
