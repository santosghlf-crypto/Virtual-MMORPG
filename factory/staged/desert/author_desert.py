"""New authored SVG motifs for a desert setting, using the proven neutral brush response.
The brush residue is from verified six-face projections; no SCP art assets reused.
"""
from pathlib import Path
import sys,random,math,subprocess,shutil,json
# Share SVG drawing primitives from the existing Studio source without executing its main program.
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'studio'))
# Local primitives deliberately define art independent of the SCP authoring script.
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True);proof=Path(sys.argv[2]);
def r(x,y,w,h,c,stroke='#594630',sw=4,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
def p(d,c='none',stroke='#594630',sw=4):return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def circ(x,y,R,c,stroke='#594630',sw=4):return f'<circle cx="{x}" cy="{y}" r="{R}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
PALS={'bench':('#bd9863','#e7c58b','#806041','#6a746b'),'console':('#b08653','#dbbd82','#563c2a','#4e8079'),'locker':('#716049','#b7ab80','#343f3c','#6bb7aa')}
for k,(base,light,dark,accent) in PALS.items():
 groups=[];rnd=random.Random(72+len(k))
 for face in range(6):
  art=[r(0,0,512,512,base,'none',0),p('M0 0 L512 0 L501 36 Q256 17 0 55Z',light,'none',0),p('M0 476 Q238 441 512 467 L512 512 L0 512Z',dark,'none',0)]
  for i in range(90):
   x,y=rnd.randrange(512),rnd.randrange(512);L=rnd.randrange(20,95);art.append(p(f'M{x} {y} L{x+L*.65} {y-3} L{x+L} {y+4} L{x+L*.15} {y+8}Z',rnd.choice([light,dark,base]),'none',0).replace('/>',' opacity=".19"/>'))
  art += [r(9,9,494,494,'none',dark,8,10),p('M24 24 Q264 34 488 23 M24 483 Q246 477 487 488', 'none',light,5)]
  if k=='bench': # sandstone: incised architectural motifs, deliberate asymmetry.
   art += [r(36,45,440,421,'none',dark,6,8),p('M72 420 V175 L137 102 L205 175 V420 M305 420 V175 L377 102 L447 175 V420','none',dark,12),p('M89 416 V190 L137 135 L185 190 V416 M322 415 V190 L377 135 L429 190 V415','none',light,5),p('M209 246 L256 181 L303 246 L256 311Z',accent,dark,4),p('M256 205 L279 246 L256 287 L233 246 Z',light,dark,3)]
   for j in range(5):art += [p(f'M40 {62+j*18} L460 {62+j*18}',stroke=light if j%2 else dark,sw=3)]
   for j in range(9):
    x,y=rnd.randrange(60,450),rnd.randrange(330,450);art += [p(f'M{x} {y} l15 -11 l10 16 l-6 11',stroke=dark,sw=2)]
  elif k=='console': # sealed cargo with straps and embossed transit seal
   art += [r(45,49,422,414,base,dark,8,14),r(67,44,71,426,dark,dark,5,6),r(374,44,71,426,dark,dark,5,6),p('M83 56 V456 M390 56 V456','none',light,5),r(167,146,178,220,light,dark,6,13),circ(256,256,64,accent,dark,5),p('M256 198 L300 256 L256 314 L212 256Z',light,dark,5),p('M229 256 H283 M256 230 V283','none',dark,4)]
   for x,y in ((102,90),(411,90),(102,420),(411,420)):art += [circ(x,y,11,light,dark,3),p(f'M{x-5} {y+4} L{x+5} {y-4}',stroke=dark,sw=3)]
  else: # ancient machine: turquoise geometric circuitry and brass radial control dial
   art += [r(45,45,422,422,dark,base,7,16),r(67,67,377,377,'#466b63',light,5,12),circ(256,256,128,base,dark,7),circ(256,256,105,'#2d5552',accent,7),circ(256,256,58,accent,dark,5)]
   for j in range(12):
    a=j*math.pi/6;x=256+91*math.cos(a);y=256+91*math.sin(a);xx=256+118*math.cos(a);yy=256+118*math.sin(a);art += [p(f'M{x:.1f} {y:.1f} L{xx:.1f} {yy:.1f}',stroke=light,sw=6)]
   art += [p('M256 212 L294 256 L256 300 L218 256 Z',light,dark,3),p('M86 113 H165 L198 145 M426 113 H347 L314 145 M86 399 H165 L198 364 M426 399 H347 L314 364',stroke=accent,sw=6),p('M88 92 H145 M367 92 H425 M88 420 H145 M367 420 H425',stroke=light,sw=5)]
  groups.append(f'<g transform="translate({face%3*512},{face//3*512})">'+''.join(art)+'</g>')
 svg=O/(k+'.svg');svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 1536 1024">'+''.join(groups)+'</svg>');subprocess.run(['inkscape',str(svg),'--export-type=png','--export-filename='+str(O/(k+'_vector.png'))],check=True)
 shutil.copytree(proof/k,O/k,dirs_exist_ok=True)
subprocess.run([sys.executable,str(root/'studio/blend_atlas.py'),str(O),str(O/'atlases')],check=True)
for k,n in [('bench','sandstone'),('console','cargo'),('locker','machine')]:shutil.copy2(O/'atlases'/('studio_'+k+'.png'),O/'atlases'/('studio_dune_'+n+'.png'))
print('DESERT ORIGINAL ATLAS PASS')
