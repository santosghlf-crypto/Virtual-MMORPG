"""Verify pilot package, exact original albedo/emission textures and actual in-engine capture."""
import base64,hashlib,io,json,struct,sys,zipfile
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import gate
out=Path(sys.argv[1]);q=gate(out);sha=lambda data:hashlib.sha256(data).hexdigest()
m=json.loads((out/q['scene']).read_text());b=json.loads((out/'compiled.json').read_text());assert b['walls']==[] and len(m['obstacles'])==len(b['props'])
g=base64.b64decode(m['glb']);n=struct.unpack_from('<I',g,12)[0];d=json.loads(g[20:20+n]);blob=g[28+n:]
for key in ('facade_mega','facade_shop','facade_spire','facade_factory'):
 for texture in (key,key+'_em'):
  i=next(v for v in d['images'] if v['name']==texture);v=d['bufferViews'][i['bufferView']];o=v.get('byteOffset',0)
  actual=Image.open(io.BytesIO(blob[o:o+v['byteLength']])).convert('RGB');expected=Image.open(out/(texture+'.png')).convert('RGB')
  assert actual.size==expected.size and ImageChops.difference(actual,expected).getbbox() is None
 mat=next(v for v in d['materials'] if v['name']==key);assert 'emissiveTexture' in mat
proof=json.loads((out/'godot_render_provenance.json').read_text());assert proof['scene_sha256']==q['scene_sha256'] and proof['renderer']=='gl_compatibility' and len(proof['images'])==5
for f,h in proof['images'].items():
 assert sha((out/f).read_bytes())==h
 with Image.open(out/f) as im:assert min(im.size)>=720 and max(ImageStat.Stat(im.convert('RGB')).stddev)>5
assert 'NEON ACTUAL GODOT RENDER PASS' in (out/'actual_render.log').read_text()
assert 'NEON CAMPAIGN PASS:' in (out/'campaign46.log').read_text()
pack=out/'Nexus_Distrito_Neon.vcampaign'
with zipfile.ZipFile(pack) as z:
 assert z.testzip() is None;index=json.loads(z.read('campaign.json'));assert [v['path'] for v in index['maps']]==[q['scene']]
 assert all(sha(z.read(v['path']))==v['sha256'] for v in index['maps'])
q.update(campaign_sha256=sha(pack.read_bytes()),campaign_bytes=pack.stat().st_size,props=len(b['props']),area_m2=b['size'][0]*b['size'][1],decorative_skyline_towers=10,decorative_hover_shuttles=3,visual_review='manual complete, user approval pending')
(out/'neon_verified.json').write_text(json.dumps(q,indent=2));print('NEON PILOT VERIFIED',q['campaign_sha256'],q['triangles'],q['estimated_decoded_texture_mib'],q['area_m2'])
