"""High-density original cyberpunk district: open streets and major vertical landmarks."""
import json,sys
from pathlib import Path
base=Path(__file__).parent;sys.path.insert(0,str(base.parent/'nexus_city'));import design_city
from prepare import compile_blueprint,KINDS
KINDS.update({'nx_neon_mega':(10.6,9.4),'nx_neon_spire':(9.0,9.2),'nx_neon_arcade':(10.0,8.0),'nx_neon_hab':(9.0,8.0),'nx_neon_factory':(10.4,8.4),'nx_neon_terminal':(8.5,5.6),'nx_neon_vendor':(2.8,2.1),'nx_neon_panel':(2.05,1.1),'nx_neon_transformer':(2.6,2.1),'nx_neon_bin':(1.1,1.0)})
def p(k,x,z,rot=0):return dict(kind='nx_'+k,at=[x,z],rotation=rot)
def r(id,label,rect,wp,c):return dict(id=id,label=label,rect=rect,waypoint=wp,color=c)
def l(x,z,c,e,rg):return dict(at=[x,z],color=c,energy=e,range=rg)
B=dict(version=1,art='studio',name='Nexus | Distrito Neon',slug='Nexus_Distrito_Neon',size=[72,56],indoor=False,seed=89811,sector='market',urban=True,neon=True,spawn=[0,25],
 rooms=[r('entry','PORTAL SUL',[-6,8,6,28],[0,24],'#2d4258'),r('cross','CRUZAMENTO NEON',[-6,-4,6,8],[0,2],'#263b52'),r('north','CORREDOR ORBITAL',[-6,-28,6,-4],[0,-20],'#2e4055'),r('nw','TORRES DE TRÂNSITO',[-36,-28,-6,-4],[-20.5,-16],'#3d455d'),r('ne','DISTRITO DE TECNOLOGIA',[6,-28,36,-4],[20,-16],'#3f405b'),r('sw','BAZAAR METROPOLITANO',[-36,8,-6,28],[-20.5,17],'#52415c'),r('se','GALERIAS DIPLOMÁTICAS',[6,8,36,28],[20.5,17],'#3d4d60'),r('west','VIA OESTE',[-36,-4,-6,8],[-30,4.5],'#2d3c50'),r('east','VIA LESTE',[6,-4,36,8],[30,4.5],'#2d3c50')],
 walls=[],
 props=[p('neon_mega',-28,-22),p('neon_mega',-12,-22),p('neon_spire',28,-22),p('neon_hab',12,-22),p('neon_hab',-28,-10),p('neon_arcade',-12,-10),p('neon_mega',28,-10),p('neon_arcade',12,-10),p('neon_arcade',-28,13),p('neon_hab',-12,13),p('neon_hab',28,13),p('neon_spire',12,13),p('neon_hab',-28,23),p('neon_arcade',-12,23),p('neon_mega',28,23),p('neon_factory',12,23),
 p('neon_terminal',-30,-1),p('neon_terminal',30,-1,180),p('neon_vendor',-15,6),p('neon_vendor',-25,6),p('neon_vendor',15,6),p('neon_vendor',25,6),p('neon_panel',-5.8,-17,90),p('neon_panel',5.8,-17,270),p('neon_panel',-5.8,19,90),p('neon_panel',5.8,19,270),p('neon_panel',-34,-15,90),p('neon_panel',34,-15,270),p('neon_vendor',-19,-5),p('neon_vendor',19,-5),p('neon_vendor',-19,26),p('neon_vendor',19,26),p('neon_transformer',-34.7,21,90),p('neon_transformer',34.7,21,270),p('neon_transformer',-34.7,-6,90),p('neon_transformer',34.7,-6,270),p('city_tram',-2,-17,90),p('city_tram',2,18,90),p('city_car',-2,12,90),p('city_car',2,-6,90),p('city_car',-15,1),p('city_car',15,3,180),p('city_car',-25,3,180),p('city_car',22,1),p('city_car',-20.5,22,90),p('city_car',20.5,-24,90),
 p('holo',-7,-5),p('holo',7,-5),p('holo',-5.6,25),p('holo',5.6,25),p('garden',-20.5,12),p('garden',20.5,12),p('garden',-20.5,-12),p('garden',20.5,-12),
 p('neon_bin',-33,6),p('neon_bin',33,6),p('neon_bin',-9,6),p('neon_bin',9,6)],
 lights=[l(-11,-12,'#24aaff',2.4,13),l(11,-12,'#b94dff',2.0,13),l(-28,-9,'#348fff',1.8,11),l(28,-9,'#38e5fa',2.2,12),l(-11,12,'#fa53c9',2.1,14),l(11,12,'#48d0ff',2.0,14),l(-27,16,'#ff7e38',1.6,12),l(27,16,'#7675ff',1.7,12),l(0,0,'#44beff',2.6,16),l(0,-20,'#42bcff',1.8,16),l(0,23,'#6088ff',2.0,15),l(-20,3,'#fd79cb',1.7,12),l(20,3,'#75c8ff',1.7,12)])
if __name__=='__main__':
 c=compile_blueprint(B)
 (base/'district.json').write_text(json.dumps(B,ensure_ascii=False,indent=2)+'\n');print(len(c['props']),len(c['obstacles']),c['reachable_cells'])
