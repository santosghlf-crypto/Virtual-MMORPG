"""Convert validated output to standalone web player and versioned portable 2.5D map."""
import hashlib,json,sys,shutil,zipfile,base64
from pathlib import Path
base=Path(__file__).parent;out=Path(sys.argv[1]);b=json.loads((out/'compiled.json').read_text());r=json.loads((out/'render.json').read_text());W,H=r['dimensions'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ('beauty.png','depth.u16','ids.u16'):
 assert sha(out/name)==r[name+'_sha256']
for name in ('depth.u16','ids.u16'):assert (out/name).stat().st_size==W*H*2
dist=out/'dist';dist.mkdir(exist_ok=True)
for p in (base/'player').glob('*'):
 if p.is_file():shutil.copy2(p,dist/p.name)
for n in ('beauty.png','depth.u16','ids.u16'):shutil.copy2(out/n,dist/n)
scene={'schema':1,'format':'virtual-tabletop-25d','id':b['id'],'title':b['title'],'size':b['size'],'spawn':b['spawn'],'nav':b['nav'],'resolution':r['dimensions'],'projection':r['projection'],'depth_linear':r['depth_linear'],'depth_quantization':r['depth_quantization'],'beauty':'beauty.png','depth':'depth.u16','object_index':'ids.u16','object_ids':r['object_ids'],'hashes':{n:sha(dist/n) for n in ['beauty.png','depth.u16','ids.u16']},'render':{'engine':r['engine'],'blender':r['blender']},'levels':[{'id':'ground','z':0}]}
if 'art_provenance' in r:scene['render']['art_provenance']=r['art_provenance']
(dist/'scene.json').write_text(json.dumps(scene,ensure_ascii=False,indent=2))
# Fully self-contained offline player, no fetch, API or server required.
payload={'scene':scene,'depth':base64.b64encode((dist/'depth.u16').read_bytes()).decode(),'beauty':'data:image/png;base64,'+base64.b64encode((dist/'beauty.png').read_bytes()).decode()}
html=(dist/'index.html').read_text().replace('<script src="core.js"></script><script src="player.js"></script>', '<script>window.VTT25D_BUNDLE='+json.dumps(payload,ensure_ascii=False).replace('</','<\\/')+';</script><script>'+(dist/'core.js').read_text()+'</script><script>'+(dist/'player.js').read_text()+'</script>')
(out/(b['id']+'.html')).write_text(html)
archive=out/(b['id']+'.vmap25d')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(dist.iterdir()):z.write(p,p.name)
print('PACKAGE PASS',archive,archive.stat().st_size,sha(archive))
