"""Authored SVG artwork for six UV faces. Inkscape rasterizes the actual source."""
from pathlib import Path
import sys,random,html,subprocess
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
FACE=512
specs={
 'bench':{'title':'C-07 / ANALISE','base':'#82988a','light':'#b9c6a3','dark':'#3a615a','accent':'#ccad6d','id':'LAB-07'},
 'console':{'title':'OBSERVACAO','base':'#597d78','light':'#a3c4a9','dark':'#263a42','accent':'#a6dbac','id':'MON-04'},
 'locker':{'title':'PPE / ACESSO','base':'#627f85','light':'#a4c3bf','dark':'#374a55','accent':'#d4ad6d','id':'EPI-21'}
}
def rect(x,y,w,h,fill,stroke='#263138',sw=3,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,fill='none',stroke='#29383c',sw=3):return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def text(x,y,s,size=24,fill='#dfe3c3'):return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{fill}">{html.escape(s)}</text>'
def circle(x,y,r,fill,stroke='#29383c'):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def panel(x,y,w,h,c):return rect(x,y,w,h,c,rx=11,sw=5)+path(f'M{x+10} {y+12} Q{x+w*.55} {y+6} {x+w-12} {y+11}',stroke='#d4dbb7',sw=3)
def artwork(kind,face,s,seed):
 r=random.Random(seed);base,light,dark,accent=s['base'],s['light'],s['dark'],s['accent'];a=[rect(0,0,512,512,base,'none',0)]
 # Larger intentional pigment shapes, visible rough edges and cross-hatching.
 a += [path('M0 0 L512 0 L503 35 Q333 18 168 30 L0 51 Z',light,'none',0),path('M0 458 Q169 475 310 451 L512 464 L512 512 L0 512 Z',dark,'none',0),path('M8 32 L57 12 L27 393 L11 473 Z',light,'none',0),path('M459 48 L505 20 L505 475 L469 453 Z',dark,'none',0)]
 for j in range(85):
  x,y=r.randrange(8,480),r.randrange(8,480);l=r.randrange(15,85);h=r.randrange(3,14);color=r.choice([light,dark,base]);a.append(path(f'M{x} {y} q{l*.35:.1f} {-h:.1f} {l} {-h*.2:.1f} l{-l*.12:.1f} {h*.5:.1f} l{-l*.7:.1f} {h*.7:.1f} Z',color,'none',0).replace('/>',' opacity=".21"/>'))
 a += [rect(7,7,498,498,'none','#1d292e',9,13),path('M25 25 Q260 31 487 22 M24 488 Q258 481 486 490',stroke=light,sw=5)]
 if face==0: # front, completely unique for each functional role
  if kind=='bench':
   a += [panel(37,49,441,88,dark),text(52,87,s['title'],29),text(54,116,'REAGENTES / FRAGIL',18), panel(37,162,215,287,base),panel(265,162,210,287,base)]
   for x in (58,286):
    for y in (182,270,358):a += [rect(x,y,166,66,base,dark,3,7),path(f'M{x+34} {y+21} Q{x+80} {y+17} {x+131} {y+21}',stroke='#20383b',sw=11),path(f'M{x+37} {y+18} L{x+129} {y+19}',stroke=light,sw=2)]
   a += [rect(402,55,61,65,accent,rx=7),path('M413 103 L431 65 L449 103 Z','#334748',sw=2)]
  elif kind=='console':
   a += [panel(36,45,440,120,dark),text(55,85,'CENTRAL DE CONTROLE',27),text(55,122,'PULSO / ESTAVEL',22,accent),panel(46,186,420,260,dark)]
   for i in range(5):
    y=207+i*40;a += [rect(70,y,355,17,'#20383c',rx=7),path(f'M73 {y+2} L421 {y+3}',stroke=light,sw=2)]
   for i in range(4):a += [circle(79+i*28,419,7,accent)]
   a += [path('M345 76 q24 7 32 22 t28 0 t27 0',stroke=accent,sw=4)]
  else:
   a += [panel(34,37,444,443,dark),panel(48,50,416,416,base),rect(70,71,302,65,'#2e444a',rx=6),text(84,99,'EPI / ACESSO',26),text(87,123,'SOMENTE PESSOAL',15)]
   for y in (170,201,232,263):a += [rect(93,y,325,15,dark,rx=5),path(f'M103 {y+2} L409 {y+2}',stroke=light,sw=2)]
   a += [rect(380,317,45,106,dark,rx=8),path('M393 332 L393 409',stroke=light,sw=7),circle(394,438,10,accent),rect(78,342,174,77,accent,rx=7),text(91,371,s['id'],29,'#29383c'),text(91,399,'HIGIENIZADO',18,'#29383c')]
 elif face==4: # top, inked schematics rather than repeated wallpaper
  if kind=='console':
   a += [panel(34,33,445,443,dark),panel(60,55,393,201,'#173039')]
   for n in range(80,450,48):a += [path(f'M{n} 82 L{n} 232',stroke='#426c66',sw=2)]
   a += [text(81,90,'TELEMETRIA',27,accent),path('M80 178 Q139 178 157 156 L187 214 L225 125 L252 179 L319 179 Q341 112 367 168 L423 171',stroke=accent,sw=8)]
   for i in range(7):a += [panel(49+i*59,283,46,72,base),rect(57+i*59,295,30,30,accent,rx=6)]
   a += [text(61,425,'C-07 / ANALISE LOCAL',27)]
  elif kind=='bench':
   a += [panel(37,36,438,438,light),rect(57,54,398,77,'#779587',rx=8),text(71,104,'BANCADA DE ANALISE',23,'#233f3e')]
   for i in range(6):a += [path(f'M{78+i*65} 146 L{78+i*65} 178',stroke=dark,sw=3)]
   a += [panel(59,207,270,204,'#d6d6ad'),text(76,243,'AMOSTRA 07',24,'#2d5652')]
   for y in range(263,389,24):a += [path(f'M79 {y} Q164 {y-4} 301 {y+1}',stroke='#759286',sw=3)]
   a += [rect(354,232,94,152,dark,rx=14),circle(401,277,27,accent),circle(401,337,17,base),text(64,453,'HIGIENE / N2',21,'#2d5652')]
  else:
   a += [panel(35,37,442,438,dark),rect(62,64,388,74,base,rx=7),text(88,110,'EPI • 21',30),path('M73 196 Q258 185 437 195 M75 223 L438 219 M75 257 Q256 272 439 258',stroke=light,sw=5),rect(124,347,267,79,accent,rx=8),text(147,394,'ACESSO',38,'#29383c')]
 else: # side/back/bottom: seam plates, rivets, unique numbering, no repeated front label
  a += [panel(52,49,412,414,base),rect(79,75,354,63,dark,rx=7),text(97,117,s['id']+f' / {face+1}',29)]
  for j in range(6):a += [rect(112,170+j*34,285,18,dark,rx=6),path(f'M119 {173+j*34} L391 {174+j*34}',stroke=light,sw=2)]
  a += [rect(114,410,287,33,accent,rx=4),path('M121 417 l19 18 m20 -18 l19 18 m20 -18 l19 18 m20 -18 l19 18 m20 -18 l19 18 m20 -18 l19 18',stroke=dark,sw=4)]
 for x,y in [(31,31),(480,31),(31,480),(480,480)]:a += [circle(x,y,8,dark),path(f'M{x-4} {y+3} L{x+4} {y-3}',stroke=light,sw=2)]
 return ''.join(a)
for i,(kind,sp) in enumerate(specs.items()):
    groups=[]
    for face in range(6):groups.append(f'<g transform="translate({face%3*FACE},{face//3*FACE})">'+artwork(kind,face,sp,100+i*11+face)+'</g>')
    svg=OUT/(kind+'.svg');svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 1536 1024">'+''.join(groups)+'</svg>')
    subprocess.run(['inkscape',str(svg),'--export-type=png','--export-filename='+str(OUT/(kind+'_vector.png'))],check=True)
    print('INKSCAPE ATLAS PASS',kind)
