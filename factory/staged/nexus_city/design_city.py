"""Open city blocks and roads, with zero enclosing/partition walls. Separate manual RPG tabs."""
import json,sys
from pathlib import Path
base=Path(__file__).parent;sys.path.insert(0,str(base.parent/'nexus'));import design
from prepare import compile_blueprint,KINDS
KINDS.update({'nx_city_shop':(6.2,4.4),'nx_city_tower':(5.8,5.8),'nx_city_arcade':(7.8,4.6),'nx_city_dome':(6.4,5.4),'nx_city_hangar':(8.2,6.1),'nx_city_factory':(7.4,5.2),'nx_city_cafe':(5.8,4.2),'nx_city_transit':(4.6,3.2),'nx_city_billboard':(2.4,1.2),'nx_city_lamp':(.85,.85),'nx_city_tram':(6.8,2.7),'nx_city_car':(3.9,1.8)})
def r(id,label,rect,color,wp):return dict(id=id,label=label,rect=rect,color=color,waypoint=wp)
def p(kind,x,z,rt=0):return dict(kind='nx_'+kind,at=[x,z],rotation=rt)
def light(x,z,c='#9cdcff',e=1.25,rr=12):return dict(at=[x,z],color=c,energy=e,range=rr)
def scene(key,slug,name,W,D,seed,props,lights,colors,labels):
 hx=W/2;hz=D/2
 rooms=[r('southwest',labels[0],[-hx,4,-5,hz],colors[0],[-7,6]),r('southeast',labels[1],[5,4,hx,hz],colors[1],[7,6]),r('northwest',labels[2],[-hx,-hz,-5,-4],colors[2],[-7,-6]),r('northeast',labels[3],[5,-hz,hx,-4],colors[3],[7,-6]),r('junction','CRUZAMENTO',[-5,-4,5,4],'#344459',[0,0]),r('avenue','AVENIDA SUL',[-5,4,5,hz],'#344459',[0,hz-3])]
 return dict(version=1,art='studio',name=name,slug=slug,size=[W,D],indoor=False,seed=seed,sector=key,urban=True,spawn=[0,hz-3],rooms=rooms,walls=[],props=props,lights=lights)
P=scene('port','01_Avenida_Orbital','01 | Avenida Orbital',64,48,6201,
 [p('city_hangar',-23,-18),p('city_hangar',23,-18,180),p('ship',-20,-9),p('ship',20,-9,180),p('city_transit',-11,-17),p('city_transit',11,-17),p('gantry',-29,-11,90),p('gantry',29,-11,90),p('freight',-27,-5),p('freight',27,-5),p('freight',-12,-7),p('freight',12,-7),p('city_shop',-24,12),p('city_shop',24,12),p('city_arcade',-16,19),p('city_tower',25,20),p('city_cafe',16,12),p('city_transit',-9,13,90),p('city_transit',9,13,270),p('garden',-15,7),p('garden',15,7),p('bench',-21,6),p('bench',21,6),p('box',-29,17),p('box',29,17),p('sign',-25,7),p('sign',25,7),p('holo',-8,20),p('holo',8,20),p('city_car',-2,9,90),p('city_car',2,-10,90),p('city_car',13,1),p('city_car',-17,-1,180)],
 [light(-20,-9,'#7ebdff',1.8,16),light(20,-9,'#bab5ff',1.8,16),light(0,0,'#b1d6ff',1.3,13),light(-20,12,'#91c5ff',1.1,12),light(20,12,'#c7a4ff',1.1,12)],['#6d8496','#7891a3','#586f88','#60738c'],['TERMINAL DE CHEGADAS','HOTÉIS E ESTAÇÃO','DOCA DE TRANSPORTE A','DOCA DE TRANSPORTE B'])
M=scene('market','02_Distrito_Metropolitano','02 | Distrito Metropolitano',64,48,6202,
 [p('city_arcade',-23,-18),p('city_shop',-12,-18),p('city_cafe',-24,-10),p('city_shop',-14,-10),p('kiosk',-22,-6),p('kiosk',-12,-6),p('city_arcade',23,-18),p('city_shop',12,-18,180),p('city_cafe',24,-10),p('city_shop',14,-10),p('holo',20,-6),p('garden',28,-6),p('city_shop',-24,11,180),p('city_tower',-23,20),p('city_cafe',-12,14,90),p('cafe',-12,8),p('cafe',-18,8),p('garden',-12,21),p('garden',-29,9),p('city_arcade',23,20,180),p('city_cafe',24,10),p('city_dome',13,16),p('cafe',14,8),p('cafe',20,6),p('garden',29,7),p('garden',8,10),p('holo',8,20),p('city_billboard',-28,-14),p('city_billboard',28,-14),p('city_car',-2,11,90),p('city_car',2,-13,90),p('city_car',-15,-1),p('city_car',15,1,180)],
 [light(-18,-10,'#cba6ff',1.7,16),light(18,-10,'#81caff',1.5,16),light(-19,13,'#e2bbf5',1.3,14),light(19,13,'#98e6d7',1.4,14),light(0,0,'#9bbdf8',1.3,15)],['#8990a5','#769c9b','#777394','#7b93a8'],['RESTAURANTES','PRAÇA DOS MERCADORES','BAZARES DE TECNOLOGIA','GALERIAS COMERCIAIS'])
C=scene('corp','03_Centro_Intergalactico','03 | Centro Intergaláctico',64,48,6203,
 [p('city_tower',-25,-18),p('city_tower',-14,-18),p('city_tower',25,-18),p('city_tower',14,-18),p('city_dome',-21,-8),p('city_dome',21,-8),p('city_billboard',-11,-10),p('city_billboard',11,-10),p('garden',-10,-6),p('garden',10,-6),p('city_tower',-25,19),p('city_arcade',-15,20,180),p('city_shop',-24,10),p('city_cafe',-13,12),p('garden',-18,6),p('garden',-29,7),p('city_tower',25,19),p('city_dome',16,15),p('city_transit',25,9),p('garden',10,8),p('garden',19,7),p('garden',10,21),p('holo',7,16),p('holo',-7,16),p('board',-14,-6.0),p('board',14,-6.0),p('city_tram',-2,12,90),p('city_car',2,-10,90),p('city_car',-15,-1),p('city_car',15,1,180)],
 [light(-20,-13,'#91baff',1.5,15),light(20,-13,'#bea8ff',1.5,15),light(-20,13,'#a0dbfc',1.2,14),light(20,13,'#d1caff',1.3,14),light(0,0,'#a8ddff',1.4,15)],['#74869c','#8599a5','#687e9c','#6e83a0'],['EDIFÍCIOS COMERCIAIS','PRAÇA DAS NAÇÕES','TORRES DO CONSELHO','EMBAIXADAS INTERGALÁCTICAS'])
I=scene('industry','04_Vias_Industriais','04 | Vias Industriais',60,44,6204,
 [p('city_factory',-21,-16),p('city_factory',21,-16,180),p('tank',-27,-9),p('tank',27,-9),p('tank',-16,-9),p('tank',16,-9),p('reactor',-10,-13),p('reactor',10,-13),p('pipe',-22,-6),p('pipe',22,-6),p('city_factory',-22,16),p('city_factory',22,16),p('city_hangar',-12,16,180),p('city_hangar',12,16,180),p('freight',-25,7),p('freight',25,7),p('freight',-18,8),p('freight',18,8),p('freight',-10,7),p('freight',10,7),p('server',-26,11),p('server',26,11),p('pipe',-15,5),p('pipe',15,5),p('sign',-6.4,20),p('sign',6.4,20),p('city_billboard',-8,-18),p('city_billboard',8,-18),p('city_car',-2,10,90),p('city_car',2,-11,90),p('city_car',-15,-1),p('city_car',15,1,180)],
 [light(-20,-11,'#719fdc',1.7,15),light(20,-11,'#8c9cf4',1.7,15),light(-21,13,'#d6bd9b',1.4,13),light(21,13,'#9fc9f9',1.4,13),light(0,0,'#9aaff3',1.3,15)],['#65717e','#707781','#5c6d81','#687b8e'],['DEPÓSITOS E OFICINAS','HANGARES DE SERVIÇO','CENTRAL DE ENERGIA','ESTAÇÃO DE PROCESSAMENTO'])
# Street furniture placed outside vehicle lanes; geometry intentionally low and non-blocking adjacent to sidewalks.
for s in (P,M,C,I):
 W,D=s['size']
 for z in [-D/2+2,-D/2+8,8,D/2-2]:
  for x in [-5.8,5.8]:
   s['props'].append(p('city_lamp',x,z))
 for x in [-W/2+2,-W/2+10,W/2-10,W/2-2]:
  for z in [-4.9,4.9]:s['props'].append(p('city_lamp',x,z))
if __name__=='__main__':
 for s in (P,M,C,I):
  # Only optional street lights can be omitted for clearance; report any content overlap.
  lamps=[v for v in s['props'] if v['kind']=='nx_city_lamp'];s['props']=[v for v in s['props'] if v['kind']!='nx_city_lamp']
  c=compile_blueprint(s)
  for v in lamps:
   s['props'].append(v)
   try:compile_blueprint(s)
   except ValueError:s['props'].pop()
  c=compile_blueprint(s);(base/(s['sector']+'.json')).write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');print(s['sector'],len(c['props']),len(c['obstacles']),c['reachable_cells'])
