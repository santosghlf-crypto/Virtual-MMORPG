"""Merge measured real Brushstroke pigment residue with exact SVG-exported face drawings.
This preserves typography/ink contours instead of replacing them with random brush meshes.
"""
import sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
root=Path(sys.argv[1]);final=Path(sys.argv[2]);final.mkdir(parents=True,exist_ok=True)
faces=('front','back','left','right','top','bottom');report={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for kind in ('bench','console','locker'):
    original=Image.open(root/(kind+'_vector.png')).convert('RGB');assert original.size==(1536,1024)
    before_after=json.loads((root/kind/'brush_report.json').read_text());assert before_after['status']=='brush_projection_pass' and before_after['brush_layers'] and len(before_after['faces'])==12
    atlas=Image.new('RGB',(1152,768));stats=[]
    for i,face in enumerate(faces):
        paths=[root/kind/f'{category}_{face}.png' for category in ('before','after')]
        for path,cat in zip(paths,('before','after')):
            assert sha(path)==next(f['sha256'] for f in before_after['faces'] if f['name']==face and f['category']==cat)
        # Projection includes a 2% guard margin; discard it and avoid atlas bleeding.
        a,b=[np.asarray(Image.open(path).convert('RGB').crop((5,5,507,507)).resize((512,512)),dtype=np.float32) for path in paths]
        delta=(b-a).mean(axis=2);changed=float((np.abs(delta)>8).mean());assert changed>.025, f'brush layer did not affect {kind}/{face}'
        # Use real measured difference, normalized by robust per-face range; no fake noise substitute.
        lo,hi=np.percentile(delta,[4,96]);mid=np.median(delta);span=max(7,float(max(mid-lo,hi-mid)))
        res=np.clip((delta-mid)/span,-1,1)
        res_img=Image.fromarray(np.uint8(127+res*126)).filter(ImageFilter.GaussianBlur(.75));res=(np.asarray(res_img,dtype=np.float32)-127)/126
        X,Y=(i%3)*512,(i//3)*512;tile=np.asarray(original.crop((X,Y,X+512,Y+512)),dtype=np.float32)
        gray=tile.mean(axis=2);weight=np.where(gray<55,.18,np.where(gray>207,.35,1.0))
        # Dark ink and text remain legible; brush marks are visible within large color shapes.
        result=np.clip(tile+res[:,:,None]*weight[:,:,None]*31,0,255).astype(np.uint8)
        atlas.paste(Image.fromarray(result).resize((384,384),Image.Resampling.LANCZOS),(i%3*384,i//3*384))
        stats.append({'face':face,'actual_changed_fraction':round(changed,4),'residual_mean_absolute_delta':round(float(np.abs(result.astype(float)-tile).mean()),2)})
    out=final/('studio_'+kind+'.png');atlas.save(out);report[kind]={'vector_sha256':sha(root/(kind+'_vector.png')),'brush_report_sha256':sha(root/kind/'brush_report.json'),'atlas_sha256':sha(out),'faces':stats}
(final/'studio_art_report.json').write_text(json.dumps(report,indent=2));print('STUDIO ATLAS PASS',json.dumps(report))
