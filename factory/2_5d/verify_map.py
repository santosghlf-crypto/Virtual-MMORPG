"""Confirm exact render passes, camera calibration, grid and automatic depth occlusion."""
import json,sys,hashlib,heapq,math,struct,zipfile
from pathlib import Path
from PIL import Image,ImageStat
out=Path(sys.argv[1]);dist=out/'dist';m=json.loads((dist/'scene.json').read_text());W,H=m['resolution'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in m['hashes'].items():assert sha(dist/n)==h
with Image.open(dist/m['beauty']) as im:
 assert im.size==(W,H) and max(ImageStat.Stat(im.convert('RGB')).stddev)>12
z=struct.unpack('<'+'H'*(W*H),(dist/m['depth']).read_bytes());ids=struct.unpack('<'+'H'*(W*H),(dist/m['object_index']).read_bytes());assert len(set(ids))>10 and max(ids)<=max(m['object_ids'].values())
M=m['projection'];C=m['depth_linear'];Q=m['depth_quantization']
def p(x,y,z):return [M[0][0]+M[1][0]*x+M[2][0]*y+M[3][0]*z,M[0][1]+M[1][1]*x+M[2][1]*y+M[3][1]*z]
def expected(x,y,z):return C[0]+C[1]*x+C[2]*y+C[3]*z
def sample(x,y,z0):
 a,b=p(x,y,z0);a,b=round(a),round(b)
 if not(0<=a<W and 0<=b<H):return None
 return z[b*W+a]/Q,ids[b*W+a]
floor=m['object_ids']['floor'];grid=m['nav'];origin=grid['origin'];step=grid['step'];matches=0;hidden=0;worst=0
for j,row in enumerate(grid['rows']):
 for a,b in row:
  for i in range(a,b+1):
   x,y=origin[0]+i*step,origin[1]+j*step;s=sample(x,y,0)
   if not s:continue
   measured,index=s;want=expected(x,y,0)
   if index==floor:
    delta=abs(measured-want);worst=max(worst,delta)
    assert delta<.12,('depth calibration error',x,y,measured,want)
    matches+=1
   elif measured+.16<want:hidden+=1
assert matches>400 and hidden>10,('depth proof insufficient',matches,hidden)
with zipfile.ZipFile(out/(m['id']+'.vmap25d')) as zz:
 assert zz.testzip() is None
 for n,h in m['hashes'].items():assert hashlib.sha256(zz.read(n)).hexdigest()==h
report={'result':'pass','scene':m['id'],'dimensions':[W,H],'reachable_cells':grid['reachable'],'waypoints':len(grid['waypoints']),'obstacles':len(grid['obstacles']),'floor_samples_calibrated':matches,'occluded_ground_samples':hidden,'max_depth_error_m':worst,'package_sha256':sha(out/(m['id']+'.vmap25d')),'device_test':'not performed'}
(out/'verified.json').write_text(json.dumps(report,indent=2));print('2.5D FACTORY VERIFIED',json.dumps(report))
