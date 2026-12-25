"""Deterministic request → validated blueprint, no AI keys, no shell interpolation."""
import copy,json,math,random,re,sys
from pathlib import Path
from compile_blueprint import compile_blueprint,need
BASE=Path(__file__).parent/'examples/c07_access.json'
ARCHETYPES={'access','laboratory','warehouse','desert_city'}
MOODS={'cold','warm','emergency'}
def generate(req):
 need(req.get('schema')==1,'request schema')
 name=req.get('id','');need(re.fullmatch(r'[a-z0-9_]{1,48}',name) is not None,'request id')
 title=req.get('title','');need(isinstance(title,str) and 2<=len(title)<=90,'title')
 kind=req.get('archetype');mood=req.get('mood');need(kind in ARCHETYPES and mood in MOODS,'unknown archetype/mood')
 W,D=req.get('size',[48,36] if kind=='desert_city' else [22,16]);need(all(isinstance(v,(int,float)) and math.isfinite(v) for v in (W,D)) and ((40<=W<=64 and 30<=D<=48) if kind=='desert_city' else (18<=W<=30 and 14<=D<=22)),'size must be 18–30 × 14–22')
 seed=req.get('seed',1);need(isinstance(seed,int) and 0<=seed<=2**31-1,'seed');rng=random.Random(seed)
 density=req.get('density','standard');need(density in ('sparse','standard','detailed'),'density')
 if kind=='desert_city':
  from desert_blueprint import desert
  return desert(dict(req,size=[W,D],seed=seed,density=density))
 b=json.loads(BASE.read_text());b.update(id=name,title=title,seed=seed,size=[W,D]);sx,sy=W/22,D/16
 def point(p):return [round(p[0]*sx,3),round(p[1]*sy,3)]
 b['spawn']=point(b['spawn']);b['walk']['regions']=[[a*sx,c*sy,d*sx,e*sy] for a,c,d,e in b['walk']['regions']];b['walk']['waypoints']=[point(p) for p in b['walk']['waypoints']]
 for w in b['walls']:
  along=sx if w['axis']=='x' else sy;cross=sy if w['axis']=='x' else sx;w['at']*=cross;w['from']*=along;w['to']*=along
 for p in b['props']:
  p['at']=point(p['at']);p['size']=[round(p['size'][0]*sx,3),round(p['size'][1]*sy,3)]
 if kind=='laboratory':
  for p in b['props']:
   if p['id'] in ('west_bench','east_bench'):p['kind']='terminal'
   if p['id'] in ('west_crates','west_lockers'):p['kind']='rack'
 elif kind=='warehouse':
  for p in b['props']:
   if p['id'] in ('west_bench','east_bench','east_island','west_control'):p['kind']='cargo'
 if density=='sparse':b['props']=[p for p in b['props'] if p['id'] not in ('west_lockers','west_crates','east_bench')]
 if seed!=240725:
  # Variations are accepted only if the compiler proves all mandatory routes remain reachable.
  for p in b['props']:
   if not p['solid'] or p['kind'] in ('airlock','scanner','pillar'):continue
   initial=p['at'][:];p['at']=[round(initial[0]+rng.uniform(-.16,.16),3),round(initial[1]+rng.uniform(-.16,.16),3)]
   try:compile_blueprint(b)
   except ValueError:p['at']=initial
 if density=='detailed':
  for i,(x,y) in enumerate([(-6.4,2.8),(6.4,3.0),(-6.1,5.9),(6.1,6.0)]):
   q={'id':'extra_'+str(i),'kind':rng.choice(['locker','rack','cargo']), 'at':point([x,y]),'size':[1.0*sx,.83*sy],'solid':True};b['props'].append(q)
   try:compile_blueprint(b)
   except ValueError:b['props'].pop()
 for l in b['lights']:
  xy=point(l['at']);l['at']=[*xy,l['at'][2]]
  if mood=='warm':l['color']=[.98,.70,.42] if 'west' in l['id'] or 'amber' in l['id'] else [.88,.86,.75]
  if mood=='emergency':l['color']=[.9,.10,.06] if 'east' in l['id'] or 'entry' in l['id'] else [.45,.63,.85];l['power']*=.8
  if seed!=240725:l['power']=round(l['power']*rng.uniform(.90,1.10),2)
 b['camera']['ortho_scale']=round(29*max(sx,sy),2);b['camera']['distance']=round(36*max(sx,sy),2);b['camera']['yaw']=24 if seed==240725 else round(18+rng.uniform(0,10),1)
 # Compiler validates before returning. Unsupported briefs stop; no speculative map production.
 compile_blueprint(b);return b
if __name__=='__main__':
 req=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);out.write_text(json.dumps(generate(req),ensure_ascii=False,indent=2)+'\n');print('REQUEST PASS',req['id'],req['archetype'],req['mood'])
