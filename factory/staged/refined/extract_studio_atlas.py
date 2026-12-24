"""Reuse exact approved, verified studio atlases from its self-contained artifact."""
import base64,hashlib,io,json,struct,sys
from pathlib import Path
from PIL import Image
src=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
q=json.loads((src/'studio_verified.json').read_text());p=src/q['scene'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==q['scene_sha256'];g=base64.b64decode(json.loads(raw)['glb'],validate=True);assert hashlib.sha256(g).hexdigest()==q['glb_sha256'];n=struct.unpack_from('<I',g,12)[0];d=json.loads(g[20:20+n]);blob=g[28+n:];report={}
for name in ('bench','console','locker'):
    im=next(x for x in d['images'] if x['name']=='studio_'+name);v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);data=blob[o:o+v['byteLength']];f=dest/('studio_'+name+'.png')
    img=Image.open(io.BytesIO(data)).convert('RGB');assert img.size==(1152,768);img.save(f);report[name]={'pixels_sha256':hashlib.sha256(img.tobytes()).hexdigest(),'source_scene_sha256':q['scene_sha256']}
(dest/'atlas_provenance.json').write_text(json.dumps(report,indent=2));print('APPROVED STUDIO ATLAS EXTRACTION PASS')
