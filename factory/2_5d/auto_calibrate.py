"""Find distributed alignment landmarks; semantic sign-off is always separate.

Uses local unsigned gradient correlation on normalized image coordinates.
Conservative gates reject weak or ambiguous matches. No provider calls.
Produces a hash-bound *proposal*, not approval of collision silhouettes.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel
from scipy.signal import fftconvolve

from hybrid_art import align_image, fit, sha


def descriptor(image):
    x = gaussian_filter(np.asarray(image.convert('L'), float) / 255, 2)
    gx, gy = sobel(x, axis=1), sobel(x, axis=0)
    mag = np.hypot(gx, gy)
    den = mag + .02
    return np.stack([gaussian_filter(v, 1.5) for v in
                     ((gx*gx-gy*gy)/den, 2*gx*gy/den, mag)], axis=2)


def propose(reference, artwork):
    reference, artwork = Path(reference), Path(artwork)
    with Image.open(reference) as img:
        width, height = img.size
        if min(width, height) < 320:
            raise ValueError('reference too small for distributed registration')
        # Bounded matching resolution makes cost independent of artwork resolution.
        scale = min(1., 1600 / max(width, height))
        w, h = round(width*scale), round(height*scale)
        r = descriptor(img.resize((w, h), Image.Resampling.LANCZOS))
    with Image.open(artwork) as img:
        aw, ah = img.size
        if abs((aw/ah)/(width/height)-1) > .035:
            raise ValueError('aspect ratio mismatch')
        a = descriptor(img.resize((w, h), Image.Resampling.LANCZOS))
    patch, search = max(16, round(min(w,h)*.026)), max(12, round(min(w,h)*.019))
    step, start = max(48, round(min(w,h)*.096)), patch+search+8
    candidates = []
    for cy in range(start, h-start, step):
        for cx in range(start, w-start, step):
            t = r[cy-patch:cy+patch+1, cx-patch:cx+patch+1]
            if np.mean(t[:,:,2]) < .05:
                continue
            s = patch+search
            v = a[cy-s:cy+s+1, cx-s:cx+s+1]
            corr = sum(fftconvolve(v[:,:,k], t[::-1,::-1,k], mode='valid') for k in range(3))
            energy = fftconvolve(np.sum(v*v,axis=2), np.ones(t.shape[:2]), mode='valid')
            corr /= np.sqrt(np.sum(t*t)*np.maximum(energy,1e-10))
            y,x = np.unravel_index(corr.argmax(),corr.shape)
            yy,xx = np.indices(corr.shape)
            outside = (yy-y)**2+(xx-x)**2 > max(4,round(patch/4))**2
            quality = float(corr[y,x])
            margin = quality-float(corr[outside].max())
            if quality >= .70 and margin >= .035 and min(x,y,2*search-x,2*search-y)>0:
                candidates.append((cx,cy,cx+x-search,cy+y-search,quality))
    if len(candidates)<12:
        raise ValueError('insufficient distinctive local matches')
    c = np.asarray(candidates)
    X = np.column_stack((c[:,2:4],np.ones(len(c))))
    Y = c[:,:2]
    # Robust affine fit with a deterministic independent hold-out subset.
    rng = np.random.default_rng(20261224)
    order = rng.permutation(len(c))
    train, hold = order[::2], order[1::2]
    limit = max(3., min(6., min(w,h)*.0048))
    best = None
    for _ in range(400):
        ii = rng.choice(train,3,replace=False)
        if np.linalg.matrix_rank(X[ii])!=3: continue
        mat = np.linalg.lstsq(X[ii],Y[ii],rcond=None)[0]
        errs = np.linalg.norm(X[train]@mat-Y[train],axis=1)
        good = train[errs<=limit]
        key = (len(good),-float(np.sum(np.minimum(errs,limit))))
        if best is None or key>best[0]:
            best = (key,good)
    if not best or len(best[1])<6:
        raise ValueError('no robust affine consensus')
    mat = np.linalg.lstsq(X[best[1]],Y[best[1]],rcond=None)[0]
    errors = np.linalg.norm(X@mat-Y,axis=1)
    valid = errors<=limit
    if valid.sum()<12 or np.mean(valid)<.70 or np.mean(valid[hold])<.65:
        raise ValueError('independent matches disagree with alignment')
    d = c[valid]
    quadrants = {(int(x>=w/2),int(y>=h/2)) for x,y in d[:,:2]}
    if len(quadrants)<4 or np.ptp(d[:,0])<w*.55 or np.ptp(d[:,1])<h*.50:
        raise ValueError('insufficient spatial coverage')
    pairs = [{'reference':[float(x*width/w),float(y*height/h)],
              'art':[float(u*aw/w),float(v*ah/h)]} for x,y,u,v,_ in d]
    mat, metrics = fit(pairs,limit=12)
    # Check crop and edge padding using the exact production transformation.
    with Image.open(artwork) as img:
        align_image(img.convert("RGB"), (width,height), mat)
    return dict(reference_sha256=sha(reference),art_sha256=sha(artwork),
                silhouettes_reviewed=False,walk_surfaces_reviewed=False,
                landmarks=pairs,automatic_alignment=dict(
                    method='unsigned-gradient-grid-v1', candidates=len(c),
                    inliers=int(valid.sum()), held_out=len(hold),
                    held_out_inliers=int(valid[hold].sum()),
                    **metrics))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference',help='physical beauty.png')
    p.add_argument('artwork')
    p.add_argument('proposal')
    p.add_argument('--overlay', help='optional object-ID outline PNG for visual review')
    args=p.parse_args()
    result=propose(args.reference,args.artwork)
    if args.overlay:
        mat,_ = fit(result['landmarks'],12)
        with Image.open(args.reference) as img:
            width,height = img.size
        with Image.open(args.artwork) as img:
            aligned = align_image(img.convert('RGB'), (width,height), mat)
        ids = np.fromfile(Path(args.reference).parent/'ids.u16',dtype='<u2').reshape(height,width)
        edge = np.zeros(ids.shape,bool)
        edge[:,1:] |= ids[:,1:] != ids[:,:-1]
        edge[1:,:] |= ids[1:,:] != ids[:-1,:]
        pixels = np.array(aligned)
        pixels[edge] = [64,255,255]
        with Path(args.overlay).open('xb') as f:
            Image.fromarray(pixels).save(f,format='PNG')
    with Path(args.proposal).open('x') as f:
        json.dump(result,f,indent=2)
    print('ALIGNMENT PROPOSAL',result['automatic_alignment'])
    print('Review obstacle silhouettes and walkable surfaces before packaging.')


if __name__=='__main__':
    main()
