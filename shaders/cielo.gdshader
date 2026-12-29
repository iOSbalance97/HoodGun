shader_type sky;
uniform vec3 sol=vec3(0.,1.,0.);uniform float dia=1.;uniform float nubes=.4;uniform sampler2D ruido: repeat_enable;
void sky(){vec3 d=EYEDIR;float y=max(d.y,0.);float s=max(dot(d,sol),0.);float oc=smoothstep(.45,.0,abs(sol.y))*smoothstep(-.25,.05,sol.y);
 vec3 ce=mix(vec3(.085,.25,.60),vec3(.66,.74,.80),pow(1.-y,4.2));ce=mix(ce,vec3(.93,.84,.70),pow(1.-y,7.)*(.30+.5*s*s));vec3 at=mix(vec3(.12,.17,.36),mix(vec3(1.,.42,.16),vec3(.6,.42,.45),clamp(y*3.,0.,1.)),pow(1.-y,3.)*(.35+.65*s));
 vec3 no=mix(vec3(.006,.009,.022),vec3(.075,.05,.045),pow(1.-y,5.));
 vec3 c=mix(ce,at,oc);c=mix(no,c,dia);
 if(d.y>.02){vec2 u=d.xz/(d.y+.22)*.105;vec2 ls=normalize(sol.xz+vec2(1e-4))*.014;
  float n=texture(ruido,u).r*.56+texture(ruido,u*2.3+.3).g*.27+texture(ruido,u*6.1+.7).b*.17;float n2=texture(ruido,u+ls).r*.56+texture(ruido,(u+ls)*2.3+.3).g*.27+texture(ruido,(u+ls)*6.1+.7).b*.17;
  float k=smoothstep(.70-nubes*.36,.90-nubes*.36,n)*smoothstep(.015,.16,d.y);float lu=clamp(.62+(n-n2)*5.5,.0,1.);
  vec3 cn=mix(vec3(.035,.032,.04),mix(mix(vec3(.60,.66,.74),vec3(1.12,1.06,.97),lu),vec3(1.,.55,.35),oc),dia);c=mix(c,cn,k*.92);
 float e=step(.9985,fract(sin(dot(floor(d.xz/(d.y+.5)*220.),vec2(12.9,78.2)))*43758.5));c+=e*(1.-dia)*(1.-k)*.5;}
 c+=vec3(1.,.8,.55)*(pow(s,900.)*14.+pow(s,14.)*.30)*dia;if(d.y<0.)c=mix(c,mix(vec3(.02),vec3(.32,.31,.3),dia),clamp(-d.y*6.,0.,1.));COLOR=c;}
