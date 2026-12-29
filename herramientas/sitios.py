"""Sitios de interés: tipo, nombre de juego, punto y contorno. Las marcas llevan nombre inventado; lo público conserva el suyo."""
import json,re
from plaza import CADENAS
CADENAS=dict(CADENAS,AHORRAMAS='Ahorra y Más',**{'AHORRAMÁS':'Ahorra y Más','AHORRA MÁS':'Ahorra y Más'},IKEA='Mueblópolis',JYSK='Descansa',CINESA='Cines La Gavia',REPSOL='Repsolera',BP='Betapé',MOEVE='Muévete Gas',PLENERGY='Plenísima',BALLENOIL='Ballenato Gas',SUPECO='Superbarrio',HIBER='Híper Barrio',SUPERCOR='Supercorral',TRADY='Tradis',**{'DIA':'Cada Día','B&B':'Hotel La Gavia','ALTAFIT':'Altafín','VIVAGYM':'Viva el Gym','HIPER USERA':'Híper El Barrio','LA DESPENSA':'La Alacena','CARREFOUR':'Carrefús'})
ORD=[('amenity','police','policia'),('amenity','hospital','hospital'),('amenity','clinic','salud'),('amenity','townhall','junta'),('shop','mall','centro'),('shop','supermarket','super'),('shop','furniture','muebles'),('amenity','marketplace','mercado'),('amenity','library','biblio'),('amenity','community_centre','cultura'),('amenity','theatre','teatro'),('amenity','cinema','cine'),('amenity','school','cole'),('amenity','college','cole'),('amenity','university','cole'),('amenity','fuel','gasolina'),('amenity','place_of_worship','iglesia'),('amenity','post_office','correos'),('leisure','sports_centre','deporte'),('leisure','fitness_centre','gym'),('tourism','hotel','hotel'),('building','train_station','tren'),('railway','station','metro')]
CORTO=[('Centro de Educación Infantil y Primaria','CEIP'),('Colegio de Educación Infantil y Primaria','CEIP'),('Centro Privado de Educación Infantil, Primaria y Secundaria','Colegio'),('Centro Privado de Educación Infantil, Primaria','Colegio'),('Colegio Público de Educación Especial','CPEE'),('Colegio Público','CEIP'),('Colegio público','CEIP'),('Instituto de Educación Secundaria','IES'),('Instituo de Educación Secundaria','IES'),('Centro Deportivo Municipal','Polideportivo'),('Polideportivo Municipal','Polideportivo'),('Biblioteca Pública Municipal','Biblioteca'),('Biblioteca Pública','Biblioteca'),('Junta Municipal de Distrito de Villa de Vallecas','Junta Municipal'),('Policía Municipal - UID Villa de Vallecas','Comisaría de Vallecas'),('Estación de cercanías y de metro Vallecas/Sierra de Guadalupe','Estación de Vallecas'),('Hospital Universitario Infanta Leonor','Hospital Infanta Leonor'),('Parroquia de San Pedro ad Víncula','Iglesia de San Pedro ad Víncula'),('Instalación deportiva Municipal','Instalación deportiva')]
def lista(T,E0,N0):
    e=json.load(open('/home/claude/datos/osm.json'))['elements'];nd={x['id']:T.transform(x['lon'],x['lat']) for x in e if x['type']=='node'};wy={x['id']:x for x in e if x['type']=='way'};out=[]
    for x in e:
        t=x.get('tags',{});k=next((c for a,b,c in ORD if t.get(a)==b),None);n=t.get('name','')
        if n=='Centro Comercial La Gavia': k='centro'
        if not k or (not n and k!='centro'): continue
        if k=='metro' and n in('Vallecas','Santa Eugenia'): k='tren'
        pol=[]
        if x['type']=='node': p=[nd[x['id']]]
        elif x['type']=='way': p=[nd[q] for q in x['nodes'] if q in nd];pol=p
        else:
            m=[y for y in x['members'] if y['type']=='way' and y['ref'] in wy and y.get('role')!='inner'];p=[nd[q] for y in m for q in wy[y['ref']]['nodes'] if q in nd]
        if not p: continue
        u=n.upper();par=next((v for a,v in sorted(CADENAS.items(),key=lambda a:-len(a[0])) if re.search(r'(^|\W)'+re.escape(a),u)),None) if k in('super','muebles','gasolina','cine','hotel','gym','deporte') else None
        for a,b in CORTO: n=n.replace(a,b)
        n=par or n or 'Parque comercial';a=[q[0] for q in p];b=[q[1] for q in p];X=(min(a)+max(a))/2-E0;Y=(min(b)+max(b))/2-N0
        if any(o[0]==k and abs(o[2]-X)<60 and abs(o[3]-Y)<60 for o in out) and k!='cole': continue
        out.append((k,n[:40],X,Y,[(q[0]-E0,q[1]-N0) for q in pol],t))
    return out
if __name__=='__main__':
    from pyproj import Transformer
    T=Transformer.from_crs(4326,25830,always_xy=True);E0,N0=T.transform(-3.6213251,40.3794304);L=lista(T,E0,N0)
    json.dump([[k,n,round(x,1),round(-y,1)] for k,n,x,y,_,_ in L],open('../mapa/sitios.bin','w'),ensure_ascii=False)
    import collections;print(len(L),collections.Counter(q[0] for q in L));print([q[1] for q in L if q[0] in('policia','hospital','centro','junta','tren','metro','muebles')])
