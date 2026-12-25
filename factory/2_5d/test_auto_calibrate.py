import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from auto_calibrate import propose
from hybrid_art import fit, register


def fixture(seed):
    im = Image.new('RGB', (800, 640), '#918676')
    rng = np.random.default_rng(seed)
    draw = ImageDraw.Draw(im)
    for cy in range(50,640,60):
        for cx in range(50,800,60):
            x,y = cx+int(rng.integers(-16,16)),cy+int(rng.integers(-16,16))
            shade = int(rng.integers(20,180))
            # Distinct local silhouettes with different orientations and widths.
            pts=[(x-18,y-17),(x+int(rng.integers(8,22)),y-12),
                 (x+15,y+int(rng.integers(7,20))),(x-16,y+9)]
            draw.polygon(pts,fill=(shade,shade,shade))
            draw.line([(x-6,y-10),(x+int(rng.integers(-9,11)),y+8)],
                      fill='#efefef',width=3)
    return im


class AutoCalibrationTests(unittest.TestCase):
    def test_known_translation_and_resolution(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            im=fixture(41)
            im.save(d/'beauty.png')
            im.transform(im.size,Image.Transform.AFFINE,(1,0,-3,0,1,2),
                         fillcolor='#918676').resize((600,480)).save(d/'art.png')
            p=propose(d/'beauty.png',d/'art.png')
            self.assertFalse(p['silhouettes_reviewed'])
            self.assertFalse(p['walk_surfaces_reviewed'])
            mat,_=fit(p['landmarks'],12)
            anchors=np.array([[100,100,1],[500,350,1],[250,250,1]])
            truth=anchors[:,:2]*4/3+[-3,2]
            self.assertLess(np.max(np.linalg.norm(anchors@mat-truth,axis=1)),2.5)
            (d/'proposal.json').write_text(json.dumps(p))
            with self.assertRaisesRegex(ValueError,'semantic review'):
                register(d,d/'art.png',d/'proposal.json',d/'out')
            self.assertFalse((d/'out').exists())

    def test_reject_unrelated_and_wrong_aspect(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            im=fixture(41)
            im.save(d/'beauty.png')
            for other in (fixture(1234), im.transpose(Image.Transpose.ROTATE_90),
                          Image.new('RGB', im.size, '#000000')):
                other.save(d/'art.png')
                with self.assertRaises(ValueError):
                    propose(d/'beauty.png',d/'art.png')

if __name__=='__main__':
    unittest.main()
