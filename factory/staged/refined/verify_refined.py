import base64,hashlib,io,json,struct,sys,zipfile
from pathlib import Path
from PIL import Image,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import gate
base=Path(sys.argv[1]);atlases=Path(sys.argv[2]);reports={};order=[]
thresholds={'entrance':9307,'lab_inked':4413,'heavy':10458}
for sector,prev in thresholds.items():
    p=base/sector;q=gate(p);b=json.loads((p/'compiled.json').read_text());raw=(p/q['scene']).read_bytes();m=json.loads(raw);g=base64.b64decode(m['glb']);n=struct.unpack_from('<I',g,12)[0];d=json.loads(g[20:20+n]);blob=g[28+n:]
    for name in ('bench','console','locker'):
        im=next(x for x in d['images'] if x['name']=='studio_'+name);v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);a=Image.open(io.BytesIO(blob[o:o+v['byteLength']])).convert('RGB');s=Image.open(atlases/('studio_'+name+'.png')).convert('RGB');assert a.size==s.size and ImageChops.difference(a,s).getbbox() is None
    proof=json.loads((p/'godot_render_provenance.json').read_text());assert proof['scene_sha256']==q['scene_sha256'] and proof['renderer']=='gl_compatibility';assert len(proof['images'])==2 and all(hashlib.sha256((p/f).read_bytes()).hexdigest()==h for f,h in proof['images'].items())
    import re
    count=int(re.search(r'(\d+) reachable cells',q['runtime']).group(1));assert count>=prev*.80,'navigation capacity regression';q['prior_reachable_cells']=prev;q['actual_reachable_cells']=count;q['props']=len(b['props']);reports[sector]=q;order.append(q['scene'])
pack=base/'SCP_Complexo_C07_Refinado.vcampaign';log=(base/'campaign46.log').read_text();assert 'STAGED CAMPAIGN PASS:' in log and 'SCRIPT ERROR' not in log;assert 'COMPLEX ACTUAL GODOT RENDER PASS' in (base/'complex_render.log').read_text()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None;index=json.loads(z.read('campaign.json'));assert [m['path'] for m in index['maps']]==order;assert all(hashlib.sha256(z.read(m['path'])).hexdigest()==m['sha256'] for m in index['maps'])
summary={'campaign':pack.name,'sha256':hashlib.sha256(pack.read_bytes()).hexdigest(),'bytes':pack.stat().st_size,'sectors':reports,'props':sum(q['props'] for q in reports.values()),'artistic_approval':'pending','device_test':'not performed'};(base/'refined_verified.json').write_text(json.dumps(summary,indent=2));print('REFINED COMPLEX PASS',summary['sha256'],summary['props'])
