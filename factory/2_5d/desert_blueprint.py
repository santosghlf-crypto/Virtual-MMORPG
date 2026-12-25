"""Reusable desert-city district. Layout, collisions and art share the same blueprint."""
import random
from compile_blueprint import compile_blueprint,need
def desert(req):
 W,D=req.get('size',[48,36]);need(40<=W<=64 and 30<=D<=48,'desert size must be 40–64 × 30–48')
 sx,sy=W/48,D/36;r=random.Random(req.get('seed',1));props=[]
 def p(id,kind,x,y,w,d,**extra):
  props.append(dict(id=id,kind=kind,at=[round(x*sx,3),round(y*sy,3)],size=[round(w*sx,3),round(d*sy,3)],solid=True,**extra))
 # Grand civic axis joins two perpendicular streets, branching to open bazaar east.
 p('citadel','desert_palace',-13.3,-11.4,14.0,9.2,height=7.4)
 p('archive','desert_tower',13.8,-12.0,12.8,8.2,height=6.9)
 p('old_quarter','desert_house',-15.7,-2.8,9.5,4.4,height=3.5)
 p('guild','desert_house',-15.8,5.6,9.8,6.4,height=4.1)
 p('wind_court','desert_tower',-17.5,13.2,7.8,6.3,height=5.8)
 p('customs','desert_house',-8.0,13.2,7.9,6.3,height=3.1)
 p('residence','desert_house',14.8,13.0,12.6,6.2,height=4.6)
 p('cistern','desert_cistern',15.7,1.3,8.3,5.8,height=4.1)
 p('market_gate','desert_house',15.7,6.8,8.3,3.6,height=2.5)
 p('market_west','desert_stall',7.8,-4.4,3.1,2.7,height=2.0)
 p('market_east','desert_stall',15.2,-4.4,4.5,2.7,height=2.0)
 p('market_south','desert_stall',8.3,3.5,3.0,2.9,height=2.0)
 p('waystone','desert_obelisk',0,-8.5,1.6,1.6,height=5.4)
 p('water_marker','desert_obelisk',0,6.9,1.6,1.6,height=3.0)
 p('freight','desert_vehicle',5.8,13.0,4.2,2.2,height=1.45)
 if req.get('density')=='detailed':
  p('market_north','desert_stall',10.7,-7.0,2.7,1.8,height=1.9)
  p('spice_cart','desert_vehicle',-5.9,9.1,2.5,1.25,height=1.2)
  p('outer_market','desert_stall',20.65,-4.4,2.1,2.2,height=1.85)
  for i,(x,y) in enumerate([(-8,-3.2),(-8.3,5.1),(5.9,-10),(22.7,-6.0),(22.0,9.0),(-22.0,8.4),(-4.8,-14.0)]):
   p('urns_'+str(i),'desert_supplies',x,y,1.25,1.05,height=.8)
 for prop in props:
  if prop['kind'] in ('desert_house','desert_tower'):prop['height']=round(prop['height']*r.uniform(.94,1.12),2)
 b={'schema':1,'id':req['id'],'title':req['title'],'size':[W,D],'seed':req['seed'],'floor':'desert','mood':req['mood'],'camera':{'yaw':16,'pitch':64,'distance':86,'ortho_scale':round(58*max(sx,sy),2),'resolution':[1600,1250]},'render':{'samples':32,'exposure':-.05},'spawn':[0,round(14.8*sy,3)],'walk':{'cell':.25,'radius':.32,'regions':[[-W/2+.2,-D/2+.2,W/2-.2,D/2-.2]],'waypoints':[[x*sx,y*sy] for x,y in [(0,14.8),(0,0),(-5,0),(5,0),(10.5,-4.5),(0,-15.5),(-15,9.4),(12,9.4)]]},'walls':[],'props':props,'lights':[]}
 compile_blueprint(b);return b
