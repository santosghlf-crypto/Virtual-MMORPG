"""Validate physical blueprint, generate world-space mask and topology without image inference."""
import json,math,sys,collections
from pathlib import Path
def need(ok,msg):
 if not ok:raise ValueError(msg)
def compile_blueprint(b):
 need(b['schema']==1,'unsupported blueprint schema');W,D=b['size'];need(6<=W<=80 and 6<=D<=80,'invalid size');hx,hz=W/2,D/2
 obs=[];ids=set()
 for w in b['walls']:
  need(w['id'] not in ids,'duplicate id');ids.add(w['id']);axis=w['axis'];a,e,at=w['from'],w['to'],w['at'];need(axis in ('x','y') and a<e and 0<w['height']<=10,'invalid wall')
  if axis=='x':r=[a,at-.13,e,at+.13]
  else:r=[at-.13,a,at+.13,e]
  need(-hx<=r[0]<r[2]<=hx and -hz<=r[1]<r[3]<=hz,'wall outside');obs.append(r)
 kinds={'airlock','console','rack','locker','bench','cargo','terminal','scanner','pillar','sign','conduit','desert_palace','desert_tower','desert_house','desert_cistern','desert_stall','desert_obelisk','desert_vehicle','desert_supplies'}
 for p in b['props']:
  need(p['id'] not in ids and p['kind'] in kinds,'bad prop');ids.add(p['id']);x,y=p['at'];w,d=p['size'];rotation=p.get('rotation',0);need(rotation in (0,90,180,270),'rotation');w,d=(d,w) if rotation in (90,270) else (w,d);r=[x-w/2,y-d/2,x+w/2,y+d/2];need(-hx<=r[0]<r[2]<=hx and -hz<=r[1]<r[3]<=hz,'prop bounds '+p['id'])
  if p['solid']:
   need(not any(r[0]<q[2] and r[2]>q[0] and r[1]<q[3] and r[3]>q[1] for q in obs),'overlap '+p['id']);obs.append(r)
 cfg=b['walk'];step=cfg['cell'];rad=cfg['radius'];need(.10<=step<=1 and 0<=rad<=1,'navigation cell/radius');need(cfg['regions'] and all(-hx<=x<X<=hx and -hz<=y<Y<=hz for x,y,X,Y in cfg['regions']),'regions');nx=round(W/step)+1;ny=round(D/step)+1;need(nx*ny<=400000,'grid budget')
 def free(x,y):
  return any(a+rad<=x<=c-rad and d+rad<=y<=e-rad for a,d,c,e in cfg['regions']) and not any(a-rad<=x<=c+rad and d-rad<=y<=e+rad for a,d,c,e in obs)
 grid=[int(free(-hx+i*step,-hz+j*step)) for j in range(ny) for i in range(nx)]
 def cell(p):
  x,y=p; i,j=round((x+hx)/step),round((y+hz)/step);need(0<=i<nx and 0<=j<ny,'point outside');return j*nx+i
 start=cell(b['spawn']);need(grid[start],'blocked spawn')
 q=collections.deque([start]);seen={start}
 while q:
  v=q.popleft();i=v%nx;j=v//nx
  for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
   a,c=i+di,j+dj
   if 0<=a<nx and 0<=c<ny:
    z=c*nx+a
    if grid[z] and z not in seen:seen.add(z);q.append(z)
 for w in cfg['waypoints']:need(cell(w) in seen,'unreachable waypoint '+str(w))
 need(len(seen)>=100,'not enough playable area')
 # Store only the connected component from spawn: safe default on every output.
 # Run-length encode rows to keep JSON compact.
 rows=[]
 for j in range(ny):
  ranges=[];i=0
  while i<nx:
   if j*nx+i not in seen:i+=1;continue
   a=i
   while i<nx and j*nx+i in seen:i+=1
   ranges.append([a,i-1])
  rows.append(ranges)
 return dict(**b,nav={'origin':[-hx,-hz],'dimensions':[nx,ny],'step':step,'radius':rad,'rows':rows,'reachable':len(seen),'obstacles':obs,'waypoints':cfg['waypoints']})
if __name__=='__main__':
 b=compile_blueprint(json.loads(Path(sys.argv[1]).read_text()));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('BLUEPRINT PASS',b['id'],b['nav']['reachable'],len(b['nav']['waypoints']))
