shader_type spatial;
global uniform float mojado;
uniform sampler2DArray tc: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn: hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray ta: filter_linear_mipmap, repeat_enable;
uniform sampler2D ruido: filter_linear_mipmap, repeat_enable;
uniform sampler2D reflejo: source_color, filter_linear, repeat_disable;
uniform float con_reflejo=0.0;
uniform sampler2D cenital: source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float con_cenital=0.;uniform vec2 origen;uniform bool tejado=false;uniform float plano=0.;
varying vec3 wp; varying vec3 wn; varying flat float capa;
const float ESC[10]={.22,.55,.5,.4,.18,.35,.3,.4,.45,.3};
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=NORMAL;capa=UV.x;}
void fragment(){
	int l=int(capa+.5); vec2 uv; vec3 T,Bi;
	if(abs(wn.y)>.4){uv=wp.xz;T=vec3(1,0,0);Bi=vec3(0,0,-1);
		if(l==8){vec2 d=normalize(wn.xz+vec2(1e-5));if(abs(wn.y)<.995){uv=vec2(dot(wp.xz,vec2(-d.y,d.x)),dot(wp.xz,d)/max(wn.y,.3));T=vec3(-d.y,0,d.x);Bi=vec3(-d.x,0,-d.y);}}
	}else{T=vec3(wn.z,0,-wn.x);uv=vec2(dot(wp,T),-wp.y);Bi=vec3(0,1,0);}
	vec3 u=vec3(uv*ESC[l],float(l));
	vec4 mac=texture(ruido,wp.xz*.011); vec4 med=texture(ruido,wp.xz*.09);
	vec3 a=texture(tc,u).rgb*COLOR.rgb*2.;
	vec3 arm=texture(ta,u).rgb; vec3 nm=texture(tn,u).xyz*2.-1.;
	a*=mix(tejado&&l==0?.93:.8,tejado&&l==0?1.06:1.18,mac.r); float ru=arm.g;
	if(l==0&&tejado){a*=mix(.9,1.05,med.r)*.92;}
	else if(l==0&&wn.y>.5){a=mix(vec3(dot(a,vec3(.33))),a,.18)*vec3(.98,1.,1.03)*mix(.74,1.12,med.r);
		float dd=length(wp-CAMERA_POSITION_WORLD);if(dd<70.){vec2 cw=wp.xz+(texture(ruido,wp.xz*.12).rg-.5)*2.2;vec2 ci=floor(cw/3.4),cf=fract(cw/3.4);float m1=9.,m2=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(float(x),float(y));vec2 h=fract(sin(vec2(dot(ci+g,vec2(127.1,311.7)),dot(ci+g,vec2(269.5,183.3))))*43758.5);float q=length(g+h-cf);if(q<m1){m2=m1;m1=q;}else if(q<m2)m2=q;}
			float gr=(1.-smoothstep(.0,.016+fwidth(cw.x)*.25,m2-m1))*smoothstep(.50,.66,texture(ruido,wp.xz*.017+.11).g)*(1.-smoothstep(35.,70.,dd));a*=1.-.55*gr;}float par=smoothstep(.62,.66,texture(ruido,wp.xz*.023+.37).r);a*=mix(1.,.8,par);}
	if(l==3)a=mix(a,a*vec3(1.35,1.12,.62),smoothstep(.45,.75,mac.r)*.6);
	if(con_cenital>.5&&wn.y>.3){vec4 q=texture(cenital,(wp.xz-origen)/200.);float k=tejado?1.:smoothstep(.12,.7,q.a)*(l==3?.5*smoothstep(15.,70.,length(wp-CAMERA_POSITION_WORLD)):1.)*(l==0?mix(.4,1.,smoothstep(12.,60.,length(wp-CAMERA_POSITION_WORLD))):1.);
		vec3 g=mix(vec3(1.),texture(tc,u).rgb/max(textureLod(tc,u,8.).rgb,vec3(.04)),.55*clamp(1.-length(wp-CAMERA_POSITION_WORLD)/30.,0.,1.));
		vec3 fo=pow(q.rgb,vec3(1.25))*g*(tejado?.85:.74);if(!tejado)fo=fo/(1.+fo*1.1)*vec3(1.04,1.,.93);a=mix(a,min(fo,vec3(.6)),k);}
	if(l==3&&!tejado){float lg=dot(a,vec3(.3,.59,.11));lg=mix(lg,.115,.45)*.92;a=mix(a,lg*mix(vec3(.62,.98,.30),vec3(.92,1.02,.42),smoothstep(.42,.75,mac.r))*mix(.7,1.05,med.r),.86);}
	if(!(tejado&&l==0)&&wn.y>.35){float lu=dot(a,vec3(.3,.59,.11));a*=min(1.,(.27+max(lu-.27,0.)*.3)/max(lu,.01));}
	vec3 N=normalize(T*nm.x*.9+Bi*nm.y*.9+wn*max(nm.z,.2)); vec3 emi=vec3(0);
	if(wn.y>.9&&mojado>.01&&!tejado){
		float ch=smoothstep(.56,.70,med.r*.45+mac.g*.4+texture(ruido,wp.xz*.31).b*.15)*step(float(l),2.5)*mojado;
		float hum=mojado*(l<3?1.:.5);
		a*=mix(1.,.66,hum);ru=mix(ru,ru*.45,hum);
		ru=mix(ru,.04,ch);N=normalize(mix(N,wn,ch));
		if(con_reflejo>.5){
			vec3 V=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;float fr=.06+.94*pow(1.-clamp(V.y,0.,1.),4.);
			vec2 s=vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+N.xz*.03;
			vec3 rf=texture(reflejo,s).rgb;float k=fr*(ch+hum*.16)*(1.-smoothstep(.25,1.1,abs(wp.y-plano)));emi=rf*k;a*=1.-k;
		}
	}
	ALBEDO=a;ROUGHNESS=l==3?1.:ru;AO=arm.r;METALLIC=0.;SPECULAR=l==3?.05:.4;EMISSION=emi;
	NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz);
}
