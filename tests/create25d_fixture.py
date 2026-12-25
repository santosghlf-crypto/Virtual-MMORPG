"""Small independent native importer fixture; no Blender, third-party files or dependencies."""
import hashlib,json,struct,sys,zipfile,zlib
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);W,H=160,120
def png(rgb):
 def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
 raw=b''.join(b'\0'+rgb[y*W*3:(y+1)*W*3] for y in range(H))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
rgb=bytearray();depth=bytearray();ids=bytearray()
# Camera projection x=80+15x, y=60+15y-12z. Obstacle silhouette extends toward the north.
for y in range(H):
 for x in range(W):
  wx=(x-80)/15;wy=(y-60)/15
  hidden=90<=x<=100 and 38<=y<=66
  d=20+wy*.1-(1.3 if hidden else 0)
  depth.extend(struct.pack('<H',round(d*100)));ids.extend(struct.pack('<H',2 if hidden else 1));rgb.extend((76,103,112) if hidden else (20+x%15,43+y%12,57+y%9))
rows=[];count=0
for j in range(13):
 r=[];i=0
 while i<17:
  if 9<=i<=11 and 5<=j<=7:i+=1;continue
  a=i
  while i<17 and not(9<=i<=11 and 5<=j<=7):i+=1
  r.append([a,i-1]);count+=i-a
 rows.append(r)
payload={'beauty.png':png(rgb),'depth.u16':bytes(depth),'ids.u16':bytes(ids)}
m={'schema':1,'format':'virtual-tabletop-25d','id':'fixture','title':'Fixture 2.5D','size':[8,6],'spawn':[0,2],'resolution':[W,H],'projection':[[80,60],[15,0],[0,15],[0,-12]],'depth_linear':[20,0,.1,-.7],'depth_quantization':100,'beauty':'beauty.png','depth':'depth.u16','object_index':'ids.u16','object_ids':{'floor':1,'rack':2},'hashes':{k:hashlib.sha256(v).hexdigest() for k,v in payload.items()},'nav':{'origin':[-4,-3],'dimensions':[17,13],'step':.5,'radius':.30,'rows':rows,'reachable':count,'obstacles':[[.5,-.5,1.5,.5]],'waypoints':[[0,2],[-2,-2],[2,-2],[0,-2]]},'levels':[{'id':'ground','z':0}]}
for name,bad in [('valid.vmap25d',False),('bad_hash.vmap25d',True)]:
 with zipfile.ZipFile(out/name,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('scene.json',json.dumps(m))
  for k,v in payload.items():z.writestr(k,v[:-2]+b'\x01\x00' if bad and k=='depth.u16' else v)
