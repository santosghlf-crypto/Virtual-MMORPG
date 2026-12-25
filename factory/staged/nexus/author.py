"""Three themed six-face Inkscape atlases using verified neutral Brushstroke projections."""
from pathlib import Path
import random,sys,math,subprocess,shutil
base=Path(__file__).resolve().parents[1];out=Path(sys.argv[1]);neutral=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def rect(x,y,w,h,c,st='none',sw=0,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>'
def path(d,c='none',st='#304256',sw=4):return f'<path d="{d}" fill="{c}" stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def circ(x,y,r,c,st='none',sw=0):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>'
palette={'bench':('#869eb7','#c3d4e4','#34455c','#6ce3fa'),'console':('#475c78','#9fb5ce','#263346','#b7a4ef'),'locker':('#24374c','#88adc8','#101f35','#5fe1ff')}
for k,(bg,hi,dk,glow) in palette.items():
 rnd=random.Random(890+len(k));groups=[]
 for i in range(6):
  s=[rect(0,0,512,512,bg),path('M0 0 H512 V23 L420 40 H42 L0 74Z',hi,'none',0),path('M0 438 L126 472 H512 V512 H0Z',dk,'none',0)]
  for j in range(115):
   x,y=rnd.randrange(512),rnd.randrange(512);L=rnd.randrange(14,87);s.append(path(f'M{x} {y} l{L} -2 l-4 5 l-{L-4} 4Z',rnd.choice([hi,dk,bg]),'none',0).replace('/>',' opacity=".16"/>'))
  s+=[rect(13,13,486,486,'none',dk,8,14),path('M27 34 H452 L478 61 V448 L449 476 H54 L26 449Z','none',hi,5),path('M40 48 H177 M335 48 H470 M40 464 H177 M335 464 H470','none',glow,7)]
  if k=='bench':
   s+=[path('M55 91 H457 L429 152 H83Z',dk),path('M69 166 H443 V407 L413 433 H99 L69 407Z',bg,dk,7),path('M89 186 H423 M89 414 H423','none',hi,4)]
   for x in (100,256,412):
    s+=[path(f'M{x-21} 216 H{x+21} L{x+31} 229 V368 L{x+21} 382 H{x-21} L{x-31} 368 V229Z',dk),path(f'M{x} 231 V366','none',glow,7)]
   s+=[path('M110 116 H400','none',glow,8)]
  elif k=='console':
   s+=[rect(55,72,402,373,dk,hi,5,15),rect(80,98,352,320,bg,dk,7,12),path('M85 192 H425 M85 321 H425','none',dk,10)]
   for x in (120,347):
    s+=[rect(x,106,49,304,hi,dk,5,8),rect(x+13,137,23,58,dk),rect(x+13,327,23,58,dk)]
   s+=[rect(191,205,130,100,dk,hi,4,8),path('M210 230 H302 M210 257 H275 M210 282 H296','none',glow,6)]
  else:
   s+=[rect(50,62,412,388,dk,hi,5,16),rect(69,82,374,341,bg,dk,7,9),circ(256,253,126,dk,hi,7),circ(256,253,97,bg,glow,7),circ(256,253,64,dk,hi,4),path('M256 211 L300 253 L256 295 L212 253Z',glow)]
   for j in range(12):
    a=j*math.pi/6;X=256+107*math.cos(a);Y=253+107*math.sin(a);xx=256+121*math.cos(a);yy=253+121*math.sin(a);s+=[path(f'M{X:.1f} {Y:.1f} L{xx:.1f} {yy:.1f}','none',glow,5)]
   s+=[path('M87 110 H148 L182 146 M425 110 H364 L330 146 M87 395 H148 L182 361 M425 395 H364 L330 361','none',glow,6)]
  groups.append(f'<g transform="translate({i%3*512},{i//3*512})">'+''.join(s)+'</g>')
 f=out/(k+'.svg');f.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024">'+''.join(groups)+'</svg>')
 subprocess.run(['inkscape',str(f),'--export-type=png','--export-filename='+str(out/(k+'_vector.png'))],check=True)
 shutil.copytree(neutral/k,out/k,dirs_exist_ok=True)
subprocess.run([sys.executable,str(base/'studio/blend_atlas.py'),str(out),str(out/'atlases')],check=True)
for k,n in [('bench','alloy'),('console','freight'),('locker','tech')]:shutil.copy2(out/'atlases'/('studio_'+k+'.png'),out/'atlases'/('studio_nexus_'+n+'.png'))
