"""Verify the exact native campaign, embedded themed atlases and real engine captures."""
import base64,hashlib,io,json,struct,sys,zipfile
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import gate
base=Path(sys.argv[1]);reports={};order=[];sha=lambda b:hashlib.sha256(b).hexdigest()
for sector,indoor in [('exterior',False),('interior',True)]:
    p=base/sector;q=gate(p);b=json.loads((p/'compiled.json').read_text())
    m=json.loads((p/q['scene']).read_text());g=base64.b64decode(m['glb']);n=struct.unpack_from('<I',g,12)[0];d=json.loads(g[20:20+n]);blob=g[28+n:]
    assert m['lighting']['indoor']==indoor
    assert (m['lighting']['sun_energy']==0)==indoor
    for name in ('sandstone','cargo','machine'):
        key='studio_dune_'+name;im=next(x for x in d['images'] if x['name']==key);v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0)
        a=Image.open(io.BytesIO(blob[o:o+v['byteLength']])).convert('RGB');s=Image.open(p/(key+'.png')).convert('RGB')
        assert a.size==s.size and ImageChops.difference(a,s).getbbox() is None
    proof=json.loads((p/'godot_render_provenance.json').read_text());assert proof['scene_sha256']==q['scene_sha256'] and proof['renderer']=='gl_compatibility'
    assert len(proof['images'])==3 and len(set(proof['images'].values()))==3
    for f,h in proof['images'].items():
        assert sha((p/f).read_bytes())==h
        with Image.open(p/f) as im:assert min(im.size)>=720 and max(ImageStat.Stat(im.convert('RGB')).stddev)>7
    q['props']=len(b['props']);q['area_m2']=b['size'][0]*b['size'][1];reports[sector]=q;order.append(q['scene'])
pack=base/'Entreposto_das_Dunas.vcampaign';log=(base/'campaign46.log').read_text();assert 'DUNES CAMPAIGN PASS:' in log and 'SCRIPT ERROR' not in log
log=(base/'actual_render.log').read_text();assert 'DUNES ACTUAL GODOT RENDER PASS' in log and 'SCRIPT ERROR' not in log
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None;index=json.loads(z.read('campaign.json'));assert [m['path'] for m in index['maps']]==order
    assert all(sha(z.read(m['path']))==m['sha256'] for m in index['maps'])
summary={'campaign':pack.name,'sha256':sha(pack.read_bytes()),'bytes':pack.stat().st_size,'sectors':reports,'props':sum(q['props'] for q in reports.values()),'area_m2':sum(q['area_m2'] for q in reports.values()),'artistic_approval':'pending','device_test':'not performed'}
(base/'desert_verified.json').write_text(json.dumps(summary,indent=2));print('DESERT CAMPAIGN VERIFIED',summary['sha256'],summary['props'],summary['area_m2'])
