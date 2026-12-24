"""Check the exact injected atlases, the real imported Godot screenshots, and evidence chain."""
import sys,struct,json,hashlib,io,base64
from pathlib import Path
from PIL import Image, ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import gate
out=Path(sys.argv[1]);q=gate(out);m=json.loads((out/q['scene']).read_text());glb=base64.b64decode(m['glb']);n=struct.unpack_from('<I',glb,12)[0]; d=json.loads(glb[20:20+n]);data=glb[28+n:];a=json.loads((out/'studio_art_report.json').read_text());prov=json.loads((out/'godot_capture_provenance.json').read_text());assert prov['scene_sha256']==q['scene_sha256'] and prov['renderer']=='gl_compatibility';assert 'STUDIO GODOT RENDER PASS:' in (out/'capture.log').read_text()
for name in ('bench','console','locker'):
    path=out/('studio_'+name+'.png');assert hashlib.sha256(path.read_bytes()).hexdigest()==a[name]['atlas_sha256'];assert len(a[name]['faces'])==6 and all(f['actual_changed_fraction']>.025 for f in a[name]['faces'])
    img=next(i for i in d['images'] if i['name']=='studio_'+name);v=d['bufferViews'][img['bufferView']];offset=v.get('byteOffset',0);embedded=Image.open(io.BytesIO(data[offset:offset+v['byteLength']])).convert('RGB');src=Image.open(path).convert('RGB');assert embedded.size==src.size and ImageChops.difference(embedded,src).getbbox() is None, f'Atlas pixels changed during export: {name}'
for name,expected in prov['images'].items():
    p=out/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
    with Image.open(p) as im:assert min(im.size)>=720 and max(ImageStat.Stat(im.convert('RGB')).stddev)>7
assert len(prov['images'])==8 and len(set(prov['images'].values()))==8
q['studio_art']='3 actual Brushstroke Tools cuboid hulls, 18 directional surfaces and 3 Inkscape SVG atlases verified';q['godot_render']=prov;q['artistic_approval']='user review pending';(out/'studio_verified.json').write_text(json.dumps(q,indent=2));print('STUDIO INFRASTRUCTURE PASS',q['scene_sha256'],q['estimated_decoded_texture_mib'])
