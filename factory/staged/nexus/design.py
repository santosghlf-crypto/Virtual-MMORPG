"""Nexus Intergaláctico, four original playable districts; all distances are metres."""
import json
from pathlib import Path
from sys import path
base=Path(__file__).parent;path.insert(0,str(base.parent));import prepare
DIMS={'nx_ship':(9,5.4),'nx_gantry':(5.5,2.2),'nx_checkpoint':(3,1.8),'nx_pod':(3.2,2.6),'nx_freight':(3.4,2.0),'nx_box':(1.4,1.2),'nx_bench':(2.8,1.2),'nx_kiosk':(3.8,2.7),'nx_cafe':(3.5,2.9),'nx_shop':(5.0,3.4),'nx_garden':(3.0,3.0),'nx_holo':(2.0,2.0),'nx_tower':(4.8,4.0),'nx_board':(4.4,2.8),'nx_desk':(2.6,1.7),'nx_column':(1.1,1.1),'nx_reactor':(4.8,4.6),'nx_pipe':(4.0,1.4),'nx_server':(2.7,1.5),'nx_tank':(2.4,2.4),'nx_workbench':(3.4,1.8),'nx_shuttle':(5.5,2.8),'nx_sign':(1.6,1.0)}
prepare.KINDS.update(DIMS)
def r(id,label,rect,color,waypoint):return dict(id=id,label=label,rect=rect,color=color,waypoint=waypoint)
def w(axis,at,a,b,doors=[]):return dict(axis=axis,at=at,**{'from':a,'to':b},doors=doors)
def p(kind,x,z,rot=0):return dict(kind='nx_'+kind,at=[x,z],rotation=rot)
def l(x,z,c='#72baff',e=1.3,rg=10):return dict(at=[x,z],color=c,energy=e,range=rg)
def b(key,slug,name,size,indoor,seed,rooms,walls,props,lights):
 return dict(version=1,art='studio',name=name,slug=slug,size=size,indoor=indoor,seed=seed,sector=key,spawn=[0,size[1]/2-2.1],rooms=rooms,walls=walls,props=props,lights=lights)
def outer(W,D):
 return [w('x',-D/2+.4,-W/2+.4,W/2-.4,[[0,5]]),w('z',-W/2+.4,-D/2+.4,D/2-.4),w('z',W/2-.4,-D/2+.4,D/2-.4),w('x',D/2-.4,-W/2+.4,W/2-.4,[[0,6]])]
port=b('port','01_Porto_Orbital','01 | Porto Orbital',[52,40],False,1001,
 [r('arrival','DESEMBARQUE',[-25,9,25,19],'#455565',[0,14]),r('hangarA','DOCA A',[-25,-18,-5,8],'#3f5369',[-14,4]),r('terminal','EIXO DE TRÂNSITO',[-5,-18,5,9],'#586b7d',[0,-1]),r('hangarB','DOCA B',[5,-18,25,8],'#44546c',[14,4]),r('transfer','CONEXÃO PLANETÁRIA',[-5,-19,5,-13],'#65778a',[0,-16])],
 [w('x',-18.8,-25.3,25.3,[[0,6]]),w('z',-25.3,-18.8,12),w('z',25.3,-18.8,12),w('x',8.3,-25,-5,[[-14,5]]),w('x',8.3,5,25,[[14,5]]),w('z',-5.1,-18,8,[[-13,3],[1,4]]),w('z',5.1,-18,8,[[-13,3],[1,4]])],
 [p('ship',-15,-9,90),p('ship',15,-9,270),p('gantry',-20,-15),p('gantry',20,-15),p('freight',-21,-6,90),p('freight',21,-6,90),p('box',-23,-1),p('box',23,-1),p('freight',-10,5),p('freight',10,5),p('pod',-20,4),p('pod',20,4),p('checkpoint',-4,12),p('checkpoint',4,12),p('sign',-3,6),p('sign',3,6),p('holo',-2,-7),p('holo',2,-7),p('bench',-18,14),p('bench',18,14),p('bench',-12,16),p('bench',12,16),p('garden',-22,16),p('garden',22,16),p('column',-4,-16),p('column',4,-16),p('freight',-10,-16),p('freight',10,-16),p('box',-23,-10),p('box',23,-10),p('server',-8,-3,90),p('server',8,-3,90)],
 [l(-15,-9,'#87d6ff',1.7,15),l(15,-9,'#c2a5fc',1.6,15),l(0,-8,'#91a9ff',1.2,12),l(0,12,'#b8e7ff',1.3,13),l(-16,13,'#9cd4fa',1,10),l(16,13,'#a0c7ff',1,10)])
market=b('market','02_Distrito_Comercial','02 | Distrito Comercial',[48,38],True,1002,
 [r('entry','PRAÇA DE ENTRADA',[-23,10,23,18],'#53677a',[0,14]),r('bazaar','BAZAAR TECNOLÓGICO',[-23,-15,-5,10],'#455973',[-13,4]),r('promenade','GALERIA CENTRAL',[-5,-15,5,10],'#657488',[0,1]),r('food','RESTAURANTES E JARDINS',[5,-15,23,10],'#4a6069',[13,4]),r('exchange','BOLSA DE COMÉRCIO',[-23,-18,23,-15],'#566780',[0,-16.5])],
 outer(48,38)+[w('x',9.5,-23,-5,[[-13,5]]),w('x',9.5,5,23,[[13,5]]),w('x',-15,-23,-5,[[-13,5]]),w('x',-15,5,23,[[13,5]])],
 [p('shop',-19,-11),p('shop',-10,-11),p('shop',-19,-4),p('kiosk',-10,-4),p('kiosk',-19,3),p('kiosk',-10,6),p('cafe',10,-10),p('cafe',19,-10),p('cafe',19,-3),p('garden',10,-3),p('garden',19,5),p('cafe',10,7),p('holo',0,-8),p('garden',-3,5),p('garden',3,5),p('bench',-8,13),p('bench',8,13),p('garden',-18,13),p('garden',18,13),p('sign',-3,13),p('sign',3,13),p('holo',-20,16),p('holo',20,16),p('checkpoint',-7,-17),p('checkpoint',7,-17),p('board',-19,-17),p('board',19,-17),p('column',-4,-13),p('column',4,-13),p('column',-4,9),p('column',4,9),p('bench',-16,6),p('bench',15,-6)],
 [l(-18,-7,'#93b8ff',1.6,13),l(-9,4,'#d298ff',1.4,12),l(0,-8,'#74d9fb',2,13),l(0,10,'#a7caff',1.6,13),l(17,-6,'#99e8db',1.7,14),l(16,6,'#e1b3f8',1.5,11),l(0,-16,'#b4b6ff',1.3,9)])
corp=b('corp','03_Centro_Corporativo','03 | Centro Corporativo',[50,38],False,1003,
 [r('plaza','PRAÇA DIPLOMÁTICA',[-24,7,24,18],'#536b83',[0,13]),r('west','TORRES COMERCIAIS',[-24,-17,-5,7],'#41556f',[-14,5]),r('axis','EIXO DE CONFERÊNCIAS',[-5,-17,5,7],'#586782',[0,-2]),r('east','MISSÕES DIPLOMÁTICAS',[5,-17,24,7],'#425671',[14,5]),r('hub','ELEVADORES ORBITAIS',[-5,-18,5,-12],'#5b6d86',[0,-15])],
 [w('x',-18.4,-24.4,24.4,[[0,5]]),w('z',-24.3,-18.4,8),w('z',24.3,-18.4,8),w('x',7,-24,-5,[[-14,4]]),w('x',7,5,24,[[14,4]])],
 [p('tower',-20,-11),p('tower',-10,-11),p('tower',20,-11),p('tower',10,-11),p('board',-17,-3),p('board',17,-3),p('desk',-10,2),p('desk',10,2),p('desk',-21,3),p('desk',21,3),p('garden',-19,12),p('garden',19,12),p('garden',-11,13),p('garden',11,13),p('holo',0,4),p('holo',0,-8),p('holo',-4,0),p('holo',4,0),p('bench',-14,15),p('bench',14,15),p('bench',-7,9),p('bench',7,9),p('column',-4,-15),p('column',4,-15),p('column',-4,8),p('column',4,8),p('sign',-4,15),p('sign',4,15),p('pod',-19,-16),p('pod',19,-16),p('desk',-10,-16),p('desk',10,-16),p('garden',-15,2),p('garden',15,2)],
 [l(-18,-9,'#9dcfff',1.5,13),l(18,-9,'#bfb0ff',1.6,13),l(0,-8,'#70c8ff',2,13),l(0,4,'#c4a9ff',1.7,12),l(-13,12,'#a8dfef',1.1,10),l(13,12,'#bdd3ff',1.1,10)])
industry=b('industry','04_Subsolo_Industrial','04 | Subsolo Industrial',[44,34],True,1004,
 [r('entry','ACESSO DE SERVIÇO',[-21,9,21,16],'#43525f',[0,13]),r('mechanics','MANUTENÇÃO',[-21,-12,-5,9],'#394855',[-13,3]),r('core','CÂMARA ENERGÉTICA',[-5,-13,5,9],'#536078',[0,5]),r('storage','ARMAZENAMENTO',[5,-12,21,9],'#48505d',[13,3]),r('transit','ELEVADOR TÉCNICO',[-21,-16,21,-12],'#41465a',[0,-14])],
 outer(44,34)+[w('z',-5,-12,9,[[-7,3],[3,4]]),w('z',5,-12,9,[[-7,3],[3,4]]),w('x',9,-21,-5,[[-13,4]]),w('x',9,5,21,[[13,4]]),w('x',-12,-21,-5,[[-13,4]]),w('x',-12,5,21,[[13,4]])],
 [p('reactor',0,-4),p('pipe',0,-10),p('column',-3.7,1),p('column',3.7,1),p('column',-3.7,-8),p('column',3.7,-8),p('tank',-17,-8),p('tank',-10,-8),p('tank',17,-8),p('tank',10,-8),p('workbench',-17,-2),p('workbench',-9,-2),p('server',-17,5),p('server',-9,5),p('freight',9,-2),p('freight',17,-2),p('freight',9,5),p('freight',17,5),p('pipe',-20,2,90),p('pipe',20,2,90),p('box',12,0),p('box',15,3),p('box',-13,-4),p('box',-13,7),p('checkpoint',-4,12),p('checkpoint',4,12),p('freight',-17,12),p('freight',17,12),p('server',-9,14),p('server',9,14),p('sign',-3,-14),p('sign',3,-14),p('pipe',-18,-14),p('pipe',18,-14)],
 [l(0,-4,'#69d3ff',2.6,11),l(0,6,'#9978ff',1.4,12),l(-14,-4,'#6fbcf2',1.6,13),l(14,-4,'#e3ad84',1.3,13),l(-14,7,'#86a9f3',1.5,10),l(14,7,'#9c9fec',1.4,10),l(0,13,'#a8b8ff',1.3,10)])
# Carefully chosen functional enrichment, validated against existing collision/navigation.
extras={
 'port':[p('box',-23,6),p('box',23,6),p('sign',-17,8),p('sign',17,8),p('bench',-8,10.5),p('bench',8,10.5),p('freight',-20,9.7),p('freight',20,9.7),p('gantry',-15,-17),p('gantry',15,-17),p('shuttle',-15,0),p('shuttle',15,0),p('box',-10,-12),p('box',10,-12)],
 'market':[p('kiosk',-14.8,0),p('kiosk',-14.7,-8),p('cafe',14,-11),p('cafe',14,7),p('garden',14,-5),p('garden',14,0),p('bench',-8,16),p('bench',8,16),p('sign',-21,7),p('sign',21,7),p('shop',-16.5,-14),p('shop',-7,-14),p('holo',-5,-3),p('holo',5,-3)],
 'corp':[p('tower',-15,-16),p('tower',15,-16),p('board',-11,-5),p('board',11,-5),p('holo',-20,7),p('holo',20,7),p('desk',-7,-2),p('desk',7,-2),p('garden',-20,-5),p('garden',20,-5),p('bench',-18,9),p('bench',18,9),p('sign',-12,8),p('sign',12,8)],
 'industry':[p('server',-13,-9),p('server',13,-9),p('box',-20,-5),p('box',20,-5),p('workbench',-13,0),p('freight',13,-4),p('tank',-17,1),p('tank',17,1),p('pipe',-9,-11),p('pipe',9,-11),p('box',-20,7),p('box',20,7),p('server',-18,-10.5),p('server',18,-10.5),p('sign',-7,10.5),p('sign',7,10.5)]}
if __name__=='__main__':
 for scene in (port,market,corp,industry):
  for prop in extras[scene['sector']]:
   scene['props'].append(prop)
   try:prepare.compile_blueprint(scene)
   except ValueError:scene['props'].pop()
 for scene in (port,market,corp,industry):
  c=prepare.compile_blueprint(scene)
  (base/(scene['sector']+'.json')).write_text(json.dumps(scene,ensure_ascii=False,indent=2)+'\n')
  print(scene['sector'],len(c['props']),len(c['obstacles']),c['reachable_cells'])
