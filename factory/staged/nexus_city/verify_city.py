"""Validate all four exact exported tabs and renderer evidence."""
import base64,hashlib,io,json,struct,sys,zipfile,re
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import gate
base=Path(sys.argv[1]);reports={};order=[];sha=lambda b:hashlib.sha256(b).hexdigest()
baseline={'port':23511,'market':20114,'corp':22059,'industry':16184}
for sector,indoor in [('port',False),('market',False),('corp',False),('industry',False)]:
 p=base/sector;q=gate(p);b=json.loads((p/'compiled.json').read_text());m=json.loads((p/q['scene']).read_text());g=base64.b64decode(m['glb']);n=struct.unpack_from('<I',g,12)[0];d=json.loads(g[20:20+n]);blob=g[28+n:]
 assert m['lighting']['indoor']==indoor and (m['lighting']['sun_energy']==0)==indoor
 assert b['walls']==[] and b['segments']==[] and b['doorframes']==[] and len(m['obstacles'])==len(b['props'])
 count=0
 for im in d['images']:
  key=im['name']
  if not key.startswith('studio_nexus_'):continue
  count+=1;v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);a=Image.open(io.BytesIO(blob[o:o+v['byteLength']])).convert('RGB');s=Image.open(p/(key+'.png')).convert('RGB')
  assert a.size==s.size and ImageChops.difference(a,s).getbbox() is None
 assert count>=2
 proof=json.loads((p/'godot_render_provenance.json').read_text());assert proof['scene_sha256']==q['scene_sha256'] and proof['renderer']=='gl_compatibility'
 assert len(proof['images'])==3 and len(set(proof['images'].values()))==3
 for f,h in proof['images'].items():
  assert sha((p/f).read_bytes())==h
  with Image.open(p/f) as im:assert min(im.size)>=720 and max(ImageStat.Stat(im.convert('RGB')).stddev)>7
 q['props']=len(b['props']);q['area_m2']=b['size'][0]*b['size'][1];q['actual_reachable_cells']=int(re.search(r'(\d+) reachable cells',q['runtime']).group(1));assert q['actual_reachable_cells']>=baseline[sector]*.8
 reports[sector]=q;order.append(q['scene'])
pack=base/'Nexus_Cidade_Aberta.vcampaign';log=(base/'campaign46.log').read_text();assert 'CITY CAMPAIGN PASS:' in log and 'SCRIPT ERROR' not in log
log=(base/'actual_render.log').read_text();assert 'CITY ACTUAL GODOT RENDER PASS' in log and 'SCRIPT ERROR' not in log
with zipfile.ZipFile(pack) as z:
 assert z.testzip() is None;index=json.loads(z.read('campaign.json'));assert [m['path'] for m in index['maps']]==order
 assert all(sha(z.read(m['path']))==m['sha256'] for m in index['maps'])
summary={'campaign':pack.name,'sha256':sha(pack.read_bytes()),'bytes':pack.stat().st_size,'sectors':reports,'props':sum(q['props'] for q in reports.values()),'area_m2':sum(q['area_m2'] for q in reports.values()),'artistic_approval':'pending','device_test':'not performed'}
(base/'city_verified.json').write_text(json.dumps(summary,indent=2));print('CITY CAMPAIGN VERIFIED',summary['sha256'],summary['props'],summary['area_m2'])
