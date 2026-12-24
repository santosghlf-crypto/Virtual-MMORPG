"""Authored revisions to the accepted C-07 shell: function-led object clusters and orientation."""
from pathlib import Path
import json
BASE=Path(__file__).parent

def p(kind,x,z,rot=0):
 d={'kind':kind,'at':[x,z]}
 if rot:d['rotation']=rot
 if kind in ('bench','console','locker'):d['variant']='studio'
 return d

def mark(x,z,w,d,label,color='#b9a36c',hatch=False):return {'at':[x,z],'size':[w,d],'label':label,'color':color,'hatch':hatch}
M={
'entrance':[
 # Security: monitors grouped along upper/outer wall, operator chairs face desks.
 p('console',-12.9,-10.3),p('console',-8.9,-10.3),p('chair',-12.9,-8.95),p('chair',-8.9,-8.95),p('server',-14.3,-6.5,90),p('server',-14.3,-4.6,90),p('desk',-7.3,-5.5,90),p('locker',-14.5,-1.2,90),p('waste',-6.1,-1.2),
 # Briefing room: central conference assembly, perimeter display/supplies.
 p('briefing',0,-8,0),p('shelf',-3.8,-10.7,90),p('shelf',3.8,-10.7,90),p('console',0,-2.0,180),p('locker',-3.6,-1.0,90),
 # Archive: parallel rows, two wide aisles and dispatch cart.
 p('shelf',13.9,-10.4,90),p('shelf',13.9,-7.0,90),p('shelf',13.9,-3.6,90),p('archive',7.2,-10.7),p('rack',9.7,-8.9),p('rack',9.7,-5.7),p('crate',10.0,-2.1),p('crate',12.0,-2.1),p('cart',7.4,-2.0),
 # Decontamination: gate then stand, sinks and PPE by wall.
 p('decon',-9.0,6.4),p('sink',-13.7,6.3,90),p('locker',-13.9,9.3,90),p('locker',-13.9,11.4,90),p('stretcher',-5.1,10.5,90),p('bench',-10.0,11.3),p('waste',-12.1,10.1),p('crate',-5.0,5.4),
 # Reception: counter with chairs behind, public waiting seats along walls.
 p('console',9.0,6.0,180),p('chair',9.0,7.2),p('desk',13.2,6.3,90),p('waiting_seat',13.9,8.9,90),p('waiting_seat',13.9,11.25,90),p('waiting_seat',5.0,11.4),p('waiting_seat',5.1,8.5,90),p('waste',3.4,11.6),p('locker',10.2,11.4),
],
'lab_inked':[
 # Main lab: perimeter wet bench, analysis island, sample/records in distinct bays.
 p('bench',-8.9,-7.8),p('microscope',-5.1,-7.8),p('sink',-10.2,-4.6,90),p('locker',-10.5,-2.2,90),p('island',-7.1,-3.9),p('chair',-7.1,-2.7),p('cart',-4.1,-3.7,90),p('sample_rack',-4.0,-.6),p('bench',-8.8,1.2,180),p('shelf',-10.8,.1,90),p('waste',-6.9,.9),p('crate',-3.3,1.9),
 # Decon: gate, PPE and dressing, equipment bins.
 p('decon',-9.0,6.1),p('locker',-10.6,8.8),p('locker',-8.8,8.8),p('sink',-4.1,8.8),p('stretcher',-4.3,4.8),p('waste',-6.0,8.8),p('crate',-10.7,3.9),
 # Sample chamber: one machine, control area against walls, safe work envelope.
 p('containment',7,-6),p('server',10.4,-8.4,90),p('console',3.5,-5.7,90),p('chair',4.7,-5.7),p('cabinet',10.0,-2.5,90),p('cart',7.2,-2.2),p('rail',5.4,-3.6),p('rack',3.35,-8.4),
 # Observation bay: monitors together, analyst desks and archives at perimeter.
 p('console',6.5,1.8),p('console',9.5,1.8),p('chair',6.5,3.0),p('chair',9.5,3.0),p('desk',8.5,7.3,180),p('waiting_seat',3.3,7.5,90),p('locker',10.2,8.4,90),p('server',10.5,5.5,90),p('waste',3.3,2.0),p('archive',5.8,8.8),
],
'heavy':[
 # Engineering: machines form a bank, with control stations and racks beside the wall.
 p('generator',-13.9,-10.4),p('generator',-8.4,-10.4),p('console',-6.0,-6.3,180),p('server',-15.5,-6.5,90),p('tool_rack',-10.1,-6.3),p('crate',-12.0,-6.2),
 # Maintenance: workbench and tool wall, cart by servicing table.
 p('bench',-14.7,-2.2,90),p('tool_rack',-14.9,1.4,90),p('sink',-12.5,2.6),p('rack',-6.0,-2.4),p('crate',-7.6,-2.4),p('cart',-10.8,-.4),p('waste',-6.0,2.7),p('island',-8.7,2.1),
 # Supplies: rows with a central handling lane and decon equipment near door.
 p('shelf',-14.8,6.3,90),p('shelf',-14.8,9.4,90),p('shelf',-14.8,12.0,90),p('rack',-11.8,11.5),p('crate',-11.8,6.2),p('crate',-10.2,6.2),p('decon',-6.2,11.1),p('locker',-6.2,5.3),p('cart',-10.1,8.3),
 # Two separated containment pods; preserve visible clear space and route around them.
 p('containment',7.0,-8.7),p('containment',12.0,-3.0),p('generator',14.3,-11),p('server',3.0,-11.5),p('console',2.0,-5.3,90),p('chair',3.2,-5.3),p('console',15.3,.7,90),p('cart',8.0,-2.9),p('cart',12.9,1.0),p('rail',7.0,-5.7),p('rail',12.0,.1),p('cabinet',15.0,3.2,90),p('rack',2.0,2.9),
 # Control: three adjacent consoles facing internal observation, analyst table and server bank.
 p('console',3.5,6.5),p('console',7.3,6.5),p('console',11.1,6.5),p('chair',3.5,7.7),p('chair',7.3,7.7),p('chair',11.1,7.7),p('briefing',8.2,11.4),p('server',15.0,9.1,90),p('server',15.0,11.1,90),p('waiting_seat',2.0,11.1,90),p('locker',4.5,12.1),p('waste',13.9,12.4)
]}
marks={'entrance':[mark(-9,-6,6.4,5.2,'OPERADORES',hatch=True),mark(9.5,-7,7.8,6,'ESTOQUE'),mark(9,7.8,5.8,5.2,'ATENDIMENTO'),mark(-9,8,6.2,5.6,'TRIAGEM',hatch=True)],'lab_inked':[mark(-7.0,-4.2,5.6,4.6,'ANALISE',hatch=True),mark(7,-6,4.8,4.8,'AREA CONTROLADA',hatch=True),mark(7.8,2.3,6.0,3.3,'OBSERVACAO')],'heavy':[mark(-11,-10,9.6,4.4,'ENERGIA',hatch=True),mark(7,-8.7,5.0,5.0,'POD 01',hatch=True),mark(12,-3,5.0,5.0,'POD 02',hatch=True),mark(-11,9,7.2,7.6,'LOGISTICA')]}
for key,props in M.items():
 b=json.loads((BASE/(key+'.json')).read_text());b['art']='studio';b['refined']=True;b['props']=props;b['marks']=marks[key];b['slug']+='_Refinado';b['brief']+=' Revisao por clusters funcionais, arte Studio B e geometrias de mobilia detalhadas.'
 updates={'entrance':{'arquivo':[7,-5]},'lab_inked':{'lab':[-6,-1]},'heavy':{'energia':[-11.5,-8],'manutencao':[-11.7,0.6],'triagem':[-9,9.25]}}
 for room in b['rooms']:
  if room['id'] in updates[key]:room['waypoint']=updates[key][room['id']]
 for light in b['lights']:light['energy']=round(light['energy']*.76,2)
 (BASE/(key+'_refined.json')).write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
