shader_type spatial;
render_mode cull_back;
global uniform float noche;
global uniform float pendientes;
uniform sampler2DArray tc: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn: hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray ta: filter_linear_mipmap, repeat_enable;
uniform sampler2D ruido: filter_linear_mipmap, repeat_enable;
uniform sampler2D foto: source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float con_foto=0.;
varying vec2 fuv;
varying vec3 wp; varying vec3 wn; varying flat vec2 dat;
const float ESC[12]={1.25,.55,.4,.3,.45,1.05,.4,.55,.42,.33,.5,.62};
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float dentro(vec2 p,vec4 r){vec2 a=step(r.xy,p)*step(p,r.zw);return a.x*a.y;}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=NORMAL;dat=UV2;fuv=CUSTOM0.xy;}
void fragment(){
	int cod=int(dat.x+.5);int l=cod%16;int tipo=cod/16;float pl=floor(dat.y);float sem=fract(dat.y);
	vec3 T=vec3(wn.z,0,-wn.x);vec2 m=abs(wn.y)>.5?wp.xz:vec2(dot(wp,T),-wp.y);
	vec3 u=vec3(m*ESC[l],float(l));
	vec3 base=texture(tc,u).rgb*COLOR.rgb*2.;vec3 arm=texture(ta,u).rgb;vec3 nm=texture(tn,u).xyz*2.-1.;
	float man=texture(ruido,vec2(m.x*.05,m.y*.018)).r;base*=mix(.74,1.14,man);
	float ce=length(wp-CAMERA_POSITION_WORLD);float chu=texture(ruido,vec2(m.x*.62,m.y*.035)).g*.6+texture(ruido,vec2(m.x*2.1,m.y*.09)).r*.4;   // churretes verticales
	float cerco=smoothstep(.52,.74,texture(ruido,vec2(m.x*.045,m.y*.06)+.37).g);base*=mix(vec3(1.),vec3(.80,.77,.72),cerco*(.35+.65*smoothstep(.4,.6,chu)));
	if(l==2||l==3||l==6||l==9){float des=texture(tc,vec3(m*.13,9.)).r;base*=mix(1.,smoothstep(.12,.62,des)*.55+.62,.75);}      // revoco: manchas de años
	else base*=mix(.86,1.12,texture(ruido,m*.21).b);
	if(pl<.5&&UV.x>9.5){float mu=clamp(UV.x-10.,0.,1.);float d=mu*smoothstep(.62-.42*mu,.80-.25*mu,chu+.12);base*=mix(vec3(1.),vec3(.40,.37,.33),d*.72);base*=clamp(UV.y-10.,0.,1.);}

	float ru=arm.g,me=0.,sp=.4;vec3 N=normalize(T*nm.x*.8+vec3(0,1,0)*nm.y*.8+wn*max(nm.z,.2));vec3 emi=vec3(0);
	if(pl>.5&&UV.y<pl&&UV.y>=0.){
		vec2 cel=floor(UV);vec2 c=UV-cel;float baja=step(UV.y,1.);
		float hc=h(vec2(cel.x+.5,sem*91.7));float hv=h(cel+vec2(sem*37.1,sem*71.3));float hv2=h(cel.yx+sem*13.7);
		vec4 r=vec4(.24,.30,.76,.80);
		if(tipo==0){if(hc<.36)r=vec4(.2,.05,.8,.80);if(hc>.86)r=vec4(.36,.42,.64,.78);}
		else if(tipo==3)r=hc<.45?vec4(.1,.06,.9,.84):vec4(.22,.3,.78,.84);
		else if(tipo==1)r=vec4(.12,.66,.88,.86);
		else r=vec4(.025,.05,.975,.93);
		bool puerta=false;bool cierre=false;
		if(baja>.5&&tipo!=2){if(hc<.2){r=vec4(.26,.0,.74,.80);puerta=true;}else if(tipo==0&&pl>2.5||tipo==1){r=vec4(.1,.02,.9,.84);cierre=hv<(tipo==1?1.:.6);}else r=vec4(.27,.36,.73,.78);}
		float en=dentro(c,r);
		// forjado visto y alféizar
		if(tipo==0&&l!=2){float fj=step(c.y,.055)*step(.5,UV.y);base=mix(base,vec3(.62,.59,.54)*mix(.8,1.1,man),fj*.85);}
		if(tipo==3){float jt=step(c.x,.012)+step(c.y,.02);base*=1.-.35*min(jt,1.)*step(3.,float(l));}
		float alf=dentro(c,vec4(r.x-.03,r.y-.035,r.z+.03,r.y));base=mix(base,vec3(.6,.58,.55),alf*(puerta?0.:1.));
		if(en>.5){
			vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;float vn=max(dot(V,wn),.12);
			float pro=(tipo==3&&hc<.45)?.34:(tipo==2?.03:.07);
			vec2 p=c-vec2(dot(V,T),V.y)/vn*pro;p=mix(c,p,clamp(12./length(wp-CAMERA_POSITION_WORLD),0.,1.));
			if(dentro(p,r)<.5){base*=.72;N=wn;}
			else{
				vec2 q=(p-r.xy)/(r.zw-r.xy);N=wn;vec2 tam=(r.zw-r.xy)*3.;vec2 bd=min(q,1.-q)*tam;
				float marco=1.-step(.055,min(bd.x,bd.y));marco=max(marco,1.-step(.03,abs(q.x-.5)*tam.x));
				vec3 cm=sem<.45?vec3(.78,.78,.76):(sem<.75?vec3(.16,.1,.07):vec3(.35,.36,.37));
				float per=tipo==1||tipo==2?0.:(hv<.32?0.:(hv<.55?.35:(hv<.78?.62:1.)));if(noche>.5)per=min(1.,per+.2*hv2);
				if(puerta){float ba=step(.8,fract(q.x*9.));base=mix(vec3(.05,.06,.07),vec3(.2,.17,.13),max(ba,marco));ru=.25;me=.4;emi=vec3(1.,.78,.5)*noche*.35*(1.-ba);}
				else if(cierre){float s=mix(fract(p.y*27.),.6,clamp(fwidth(c.y)*40.,0.,1.));base=vec3(.5,.51,.52)*mix(.6,1.,s)*mix(.75,1.1,hv2);N=normalize(wn+vec3(0,s-.5,0)*.7);ru=.5;me=.5;}
				else if(1.-q.y<per){float s=mix(fract(p.y*48.),.6,clamp(fwidth(c.y)*70.,0.,1.));base=(sem<.6?vec3(.72,.70,.64):vec3(.3,.22,.15))*mix(.7,1.,s);N=normalize(wn+vec3(0,s-.5,0)*.5);ru=.6;}
				else if(marco>.5){base=cm;ru=.4;}
				else{
					float luz=step(tipo==2?.35:.52,h(cel*1.7+sem*53.))*noche;float cor=step(.5,hv2)*step(.28,abs(q.x-.5));
					base=mix(vec3(.018,.024,.03),vec3(.42,.4,.36),cor*.55);ru=.05;sp=.9;me=.0;
					vec3 tono=mix(vec3(1.,.62,.3),vec3(.8,.9,1.),step(.8,hv2));if(baja>.5&&tipo!=1)luz=noche*step(.35,hv2);
					emi=tono*luz*mix(1.5,.6,q.y)*(cor>.5?.55:1.);
				}
			}
		}
		if(baja>.5&&tipo==0&&en<.5&&UV.y<.33&&pl>2.5){base=vec3(.36,.35,.34)*mix(.7,1.1,man);ru=.5;}
	}else if(UV.y>=pl&&pl>.5){base=mix(base,vec3(.6,.58,.54),step(wp.y,-1.));}
	if(con_foto>.5){
		vec4 f=texture(foto,fuv);float k=smoothstep(.05,.95,f.a)*smoothstep(26.,70.,distance(wp,CAMERA_POSITION_WORLD));float lum=dot(f.rgb,vec3(.3,.6,.1));
		vec2 cl=floor(UV);float osc=1.-smoothstep(.03,.12,lum);vec2 cc=UV-cl;float enc=step(.55,h(cl*1.7+sem*53.))*noche*step(UV.y,pl)*step(1.,UV.y)*step(.5,pl)*smoothstep(.12,.2,cc.x)*smoothstep(.88,.8,cc.x)*smoothstep(.2,.28,cc.y)*smoothstep(.9,.82,cc.y);
		vec3 grano=mix(vec3(1.),texture(tc,u).rgb/max(textureLod(tc,u,8.).rgb,vec3(.05)),.35*clamp(1.-length(wp-CAMERA_POSITION_WORLD)/25.,0.,1.));
		base=mix(base,f.rgb*grano,k);emi=mix(emi,vec3(1.,.66,.36)*osc*enc*.8,k);ru=mix(ru,mix(.8,.18,osc),k);sp=mix(sp,.45,k);me*=1.-k;
		N=normalize(mix(N,normalize(T*nm.x*.35+vec3(0,1,0)*nm.y*.35+wn),k));
	}
	if(pendientes>.5)base=mix(base,vec3(1.,.1,.55),.45*(con_foto>.5?1.-smoothstep(.12,.55,texture(foto,fuv).a):step(.5,pl)));
	ALBEDO=base;ROUGHNESS=ru;METALLIC=me;SPECULAR=sp;AO=arm.r;EMISSION=emi;
	NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz);
}
