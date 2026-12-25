"""Calibrate external AI artwork to an existing physical 2.5D render.

This stage never calls an AI provider or infers collisions from artistic pixels.
Explicit landmarks pair reference and artwork coordinates. Unverified or
inconsistent artwork fails closed instead of borrowing an unrelated Z buffer.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
import numpy as np
from PIL import Image
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fit(pairs,limit):
 if len(pairs)<8:raise ValueError('at least eight distributed landmark pairs required')
 source=np.array([p['art'] for p in pairs],float);target=np.array([p['reference'] for p in pairs],float)
 if not np.isfinite(source).all() or not np.isfinite(target).all():raise ValueError('nonfinite landmark')
 X=np.column_stack((source,np.ones(len(pairs))))
 if np.linalg.matrix_rank(X)!=3:raise ValueError('degenerate landmarks')
 A=np.linalg.lstsq(X,target,rcond=None)[0]
 err=np.linalg.norm(X@A-target,axis=1)
 # Leave-one-out detects a fit which only looks good because it used the same points.
 hold=[]
 for i in range(len(pairs)):
  keep=np.arange(len(pairs))!=i
  a=np.linalg.lstsq(X[keep],target[keep],rcond=None)[0];hold.append(float(np.linalg.norm(X[i]@a-target[i])))
 if max(hold)>limit:raise ValueError('artwork geometry mismatch: max holdout residual %.2f px (limit %.2f)'%(max(hold),limit))
 return A,dict(rmse=float(np.sqrt(np.mean(err**2))),max_error=float(max(err)),max_holdout=float(max(hold)),landmarks=len(pairs))
def align_image(image,size,a):
 W,H=size;sw,sh=image.size
 # Inverse map into source pixels. Refuse black-padding or mismatched crop beyond 3% of edge.
 linear=a[:2,:].T;offset=a[2];inv=np.linalg.inv(linear);shift=-inv@offset
 matrix=(inv[0,0],inv[0,1],shift[0],inv[1,0],inv[1,1],shift[1])
 corner=np.array([[0,0],[W,0],[0,H],[W,H]])@inv.T+shift
 if corner[:,0].min() < -sw*.03 or corner[:,0].max()>sw*1.03 or corner[:,1].min() < -sh*.03 or corner[:,1].max()>sh*1.03:raise ValueError('artwork does not cover full reference')
 # Edge padding prevents tiny affine-fit crop discrepancies from adding black pixels.
 padding=int(max(sw,sh)*.035)+3
 image=Image.fromarray(np.pad(np.asarray(image),((padding,padding),(padding,padding),(0,0)),mode='edge'))
 matrix=(matrix[0],matrix[1],matrix[2]+padding,matrix[3],matrix[4],matrix[5]+padding)
 aligned=image.transform((W,H),Image.Transform.AFFINE,matrix,Image.Resampling.BICUBIC)
 return aligned
def register(reference,art,cal,out):
 reference=Path(reference);art=Path(art);out=Path(out);cal=json.loads(Path(cal).read_text())
 if cal['reference_sha256']!=sha(reference/'beauty.png') or cal['art_sha256']!=sha(art):raise ValueError('calibration input hash mismatch')
 if not cal.get('silhouettes_reviewed') or not cal.get('walk_surfaces_reviewed'):raise ValueError('semantic review not complete')
 ref=Image.open(reference/'beauty.png');image=Image.open(art).convert('RGB')
 W,H=ref.size;sw,sh=image.size
 pairs=cal['landmarks']
 for p in pairs:
  x,y=p['art'];u,v=p['reference']
  if not(0<=x<sw and 0<=y<sh and 0<=u<W and 0<=v<H):raise ValueError('landmark outside image')
 a,metrics=fit(pairs,limit=12)
 # Reference locations must cover most of the scene rather than one local detail.
 coords=np.array([p['reference'] for p in pairs])
 if np.ptp(coords[:,0])<W*.55 or np.ptp(coords[:,1])<H*.50:raise ValueError('insufficient landmark coverage')
 aligned=align_image(image,(W,H),a)
 if out.exists():raise ValueError('use fresh output directory')
 out.mkdir(parents=True)
 for n in ('compiled.json','depth.u16','ids.u16','render.json'):shutil.copy2(reference/n,out/n)
 aligned.save(out/'beauty.png')
 b=json.loads((out/'compiled.json').read_text());b['id']=b['id']+'_hybrid';b['title']=(b['title']+' | Arte IA')[:90];(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 r=json.loads((out/'render.json').read_text());r['beauty.png_sha256']=sha(out/'beauty.png');r['art_provenance']={'kind':'AI registered artwork','source_sha256':sha(art),'calibration':metrics,'semantic_review':'authored, not inferred','landmark_method':'automatic-proposal' if cal.get('automatic_alignment') else 'manual'}
 (out/'render.json').write_text(json.dumps(r,indent=2));(out/'registration.json').write_text(json.dumps(r['art_provenance'],indent=2))
 print('HYBRID REGISTRATION PASS',metrics)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('reference','art','calibration','out'):p.add_argument(n)
 q=p.parse_args();register(q.reference,q.art,q.calibration,q.out)
