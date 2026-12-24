#!/usr/bin/env python3
"""Deterministic offline scene compiler. Standard library only; glTF Y up."""
import argparse, base64, collections, html, json, math, re, struct, zlib, random
from pathlib import Path
from lighting import validate_lighting

ROOT = Path(__file__).resolve().parent
CAT = json.loads((ROOT / "catalog.json").read_text())
def require(condition, message):
    if not condition:
        raise ValueError(message)

def geometry(kind):
    if kind == "box":
        verts, norms, indices = [], [], []
        for n, u, v in [((1,0,0),(0,1,0),(0,0,1)),((-1,0,0),(0,-1,0),(0,0,1)),((0,1,0),(0,0,1),(1,0,0)),((0,-1,0),(0,0,-1),(1,0,0)),((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0))]:
            j=len(verts)
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                verts.append(tuple((n[k]+a*u[k]+b*v[k])*.5 for k in range(3)))
                norms.append(n)
            indices.extend([j,j+1,j+2,j,j+2,j+3])
        return verts,norms,indices
    if kind == "ring":
        verts,norms,indices=[],[],[]
        for i in range(32):
            a=2*math.pi*i/32
            for j in range(8):
                b=2*math.pi*j/8
                n=(math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))
                verts.append(((.42+.08*math.cos(b))*math.cos(a),(.42+.08*math.cos(b))*math.sin(a),.08*math.sin(b)))
                norms.append(n)
        for i in range(32):
            for j in range(8):
                a=i*8+j; b=((i+1)%32)*8+j; c=((i+1)%32)*8+(j+1)%8; d=i*8+(j+1)%8
                indices.extend([a,b,c,a,c,d])
        return verts,norms,indices
    # Cylinder with separate flat caps; disc is the same mesh rotated to face Z.
    verts,norms,indices=[],[],[]
    for i in range(24):
        a=2*math.pi*i/24
        for y in [-.5,.5]:
            verts.append((.5*math.cos(a),y,.5*math.sin(a)))
            norms.append((math.cos(a),0,math.sin(a)))
    for i in range(24):
        a=2*i; b=2*((i+1)%24)
        indices.extend([a,a+1,b+1,a,b+1,b])
    for y in [-.5,.5]:
        j=len(verts)
        verts.append((0,y,0)); norms.append((0,2*y,0))
        for i in range(24):
            a=2*math.pi*i/24
            verts.append((.5*math.cos(a),y,.5*math.sin(a))); norms.append((0,2*y,0))
        for i in range(24):
            a=j+1+i; b=j+1+(i+1)%24
            indices.extend([j,a,b] if y<0 else [j,b,a])
    if kind=="disc":
        verts=[(x,-z,y) for x,y,z in verts]; norms=[(x,-z,y) for x,y,z in norms]
    return verts,norms,indices

# Stable procedural materials; embedded PNGs, no external URLs.
def texture_png(material, color, size=256):
    rng=random.Random(material)
    phases=[rng.random()*2*math.pi for _ in range(5)]
    rgb=[int(color[i:i+2],16) for i in (0,2,4)]
    metal=material in ("floor","wall","steel","trim","dark")
    cloth=material=="cloth"
    organic=material=="organic"
    rows=bytearray()
    for y in range(size):
        rows.append(0)
        v=y/size
        for x in range(size):
            u=x/size
            n=math.sin(2*math.pi*(3*u+2*v)+phases[0])*8+math.sin(2*math.pi*(7*u-5*v)+phases[1])*5+math.sin(2*math.pi*(13*u+11*v)+phases[2])*3+rng.uniform(-5,5)
            if metal:
                edge=min(x,y,size-1-x,size-1-y)
                n+=-26 if edge<3 else 10 if edge<6 else 0
                if (x%64)<2: n-=8
                if math.sin(2*math.pi*(31*u+v)+phases[3])>.985: n+=18
                rust=max(0,math.sin(2*math.pi*(2*u+3*v)+phases[4])-.67)*.7
            else: rust=0
            if cloth: n+=4*math.sin(2*math.pi*64*u)+4*math.sin(2*math.pi*64*v)
            if organic: n+=24*math.sin(2*math.pi*(4*u+3*v)+.8*math.sin(2*math.pi*3*v))
            rows.extend(int(max(0,min(255,base+n*(.6+base/255)+rust*(target-base)))) for base,target in zip(rgb,(135,76,43)))
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b"")

class GLB:
    def __init__(self):
        self.binary=bytearray()
        self.d={"asset":{"version":"2.0","generator":"Virtual Tabletop Scene Factory"},"scene":0,"scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"materials":[],"accessors":[],"bufferViews":[],"buffers":[]}
        self.geo={}; self.meshes={}; self.mats={}; self.d.update(images=[],textures=[],samplers=[{"magFilter":9729,"minFilter":9987,"wrapS":10497,"wrapT":10497}])
    def accessor(self, values, vector):
        while len(self.binary)%4: self.binary.append(0)
        start=len(self.binary)
        if vector:
            for v in values: self.binary.extend(struct.pack("<3f",*v))
        else:
            for v in values: self.binary.extend(struct.pack("<H",v))
        view=len(self.d["bufferViews"])
        self.d["bufferViews"].append({"buffer":0,"byteOffset":start,"byteLength":len(self.binary)-start,"target":34962 if vector else 34963})
        a={"bufferView":view,"componentType":5126 if vector else 5123,"count":len(values),"type":"VEC3" if vector else "SCALAR"}
        if vector:
            a["min"]=[min(v[i] for v in values) for i in range(3)]
            a["max"]=[max(v[i] for v in values) for i in range(3)]
        self.d["accessors"].append(a)
        return len(self.d["accessors"])-1
    def uv_accessor(self, uv):
        while len(self.binary)%4: self.binary.append(0)
        start=len(self.binary)
        for u,v in uv: self.binary.extend(struct.pack("<2f",u,v))
        view=len(self.d["bufferViews"])
        self.d["bufferViews"].append({"buffer":0,"byteOffset":start,"byteLength":len(self.binary)-start,"target":34962})
        self.d["accessors"].append({"bufferView":view,"componentType":5126,"count":len(uv),"type":"VEC2"})
        return len(self.d["accessors"])-1
    def texture(self, material, color):
        png=texture_png(material,color)
        while len(self.binary)%4: self.binary.append(0)
        start=len(self.binary); self.binary.extend(png)
        view=len(self.d["bufferViews"])
        self.d["bufferViews"].append({"buffer":0,"byteOffset":start,"byteLength":len(png)})
        idx=len(self.d["images"])
        self.d["images"].append({"name":material,"mimeType":"image/png","bufferView":view})
        self.d["textures"].append({"source":idx,"sampler":0})
        return idx
    def mesh(self, kind, material, scale):
        # Repeat texture in world-scale units; round UV density to limit mesh variants.
        repeats=tuple(max(1,round(float(v)/2)) for v in scale) if kind=="box" else (1,1,1)
        key=(kind,material,repeats)
        if key in self.meshes: return self.meshes[key]
        if kind not in self.geo:
            v,n,i=geometry(kind)
            self.geo[kind]=(self.accessor(v,True),self.accessor(n,True),self.accessor(i,False))
        if material not in self.mats:
            c=CAT["materials"][material].lstrip("#")
            rgb=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]
            m={"name":material,"pbrMetallicRoughness":{"baseColorTexture":{"index":self.texture(material,c)},"metallicFactor":.18,"roughnessFactor":.82}}
            if material in ("cyan","violet","red","amber"): m["emissiveFactor"]=[v*.65 for v in rgb]
            self.mats[material]=len(self.d["materials"]);self.d["materials"].append(m)
        p,n,i=self.geo[kind]
        verts,norms,_=geometry(kind)
        if kind=="box":
            uv=[]
            for a,b in [(1,2),(1,2),(2,0),(2,0),(0,1),(0,1)]:
                u,v=repeats[a],repeats[b]
                uv.extend([(0,0),(u,0),(u,v),(0,v)])
        else:
            uv=[(x+.5,y+.5) if kind in ("ring","disc") else (math.atan2(z,x)/(2*math.pi)+.5,y+.5) for x,y,z in verts]
        t=self.uv_accessor(uv)
        idx=len(self.d["meshes"])
        self.d["meshes"].append({"primitives":[{"attributes":{"POSITION":p,"NORMAL":n,"TEXCOORD_0":t},"indices":i,"material":self.mats[material]}]})
        self.meshes[key]=idx
        return idx
    def node(self, name, kind, pos, scale, mat, yaw=0):
        self.d["scenes"][0]["nodes"].append(len(self.d["nodes"]))
        a=math.radians(yaw)/2
        self.d["nodes"].append({"name":name,"mesh":self.mesh(kind,mat,scale),"translation":pos,"scale":scale,"rotation":[0,math.sin(a),0,math.cos(a)]})
    def bytes(self):
        while len(self.binary)%4: self.binary.append(0)
        self.d["buffers"]=[{"byteLength":len(self.binary)}]
        j=json.dumps(self.d,separators=(",",":")).encode()
        j+=b" "*((-len(j))%4)
        result=struct.pack("<III",0x46546c67,2,28+len(j)+len(self.binary))
        return result+struct.pack("<II",len(j),0x4e4f534a)+j+struct.pack("<II",len(self.binary),0x004e4942)+self.binary

def build(spec):
    w,d=spec["size"]; hx,hz=w/2,d/2
    require(8<=w<=80 and 8<=d<=80,"Map size out of range")
    require(len(spec["name"])<=80 and re.fullmatch("[a-z0-9_]+",spec["id"]),"Invalid name/id")
    glb=GLB(); obstacles=[]; preview=[]
    def part(name,kind,p,s,m,yaw=0):
        glb.node(name,kind,p,s,m,yaw)
    def wall(x,z,sx,sz):
        part("wall","box",[x,.9,z],[sx,1.8,sz],"wall")
        part("wall_trim","box",[x,1.83,z],[sx,.09,sz],"trim")
        obstacles.append([x-sx/2,z-sz/2,sx,sz])
    part("floor","box",[0,-.2,0],[w,.4,d],"floor")
    wall(0,-hz+.18,w,.36)
    wall(-hx+.18,0,.36,d)
    wall(hx-.18,0,.36,d)
    # Cutaway front, 3m entrance.
    for side in (-1,1):
        length=hx-1.5
        x=side*(1.5+length/2)
        part("front_rail","box",[x,.23,hz-.18],[length,.46,.36],"wall")
        obstacles.append([x-length/2,hz-.36,length,.36])
    for x in range(-int(hx)+2,int(hx),2):
        part("floor_seam","box",[x,.006,0],[.025,.012,d-.8],"dark")
    for z in range(-int(hz)+2,int(hz),2):
        part("floor_seam","box",[0,.007,z],[w-.8,.012,.025],"dark")
    for x in (-1.5,1.5):
        part("guide","box",[x,.018,0],[.045,.015,d-1],"amber")
    for idx,(kind,x,z,yaw) in enumerate(spec["props"]):
        asset=CAT["assets"][kind]
        a=math.radians(yaw); c,s=math.cos(a),math.sin(a)
        sx,sz=asset["footprint"]; fx=abs(c)*sx+abs(s)*sz; fz=abs(s)*sx+abs(c)*sz
        require(abs(x)+fx/2<hx-.36 and abs(z)+fz/2<hz-.36,"Prop outside floor: "+kind)
        rect=[x-fx/2,z-fz/2,fx,fz]
        for ox,oz,ow,od in obstacles:
            require(rect[0]+rect[2]<=ox+1e-5 or ox+ow<=rect[0]+1e-5 or rect[1]+rect[3]<=oz+1e-5 or oz+od<=rect[1]+1e-5,"Overlapping prop: "+kind)
        obstacles.append(rect);preview.append((kind,rect))
        for j,(shape,p,scale,mat) in enumerate(asset["parts"]):
            px,py,pz=p
            part(f"{kind}_{idx}_{j}",shape,[x+c*px+s*pz,py,z-s*px+c*pz],scale,mat,yaw)
    require(len(glb.d["nodes"])<=480 and len(glb.d["meshes"])<=256 and len(obstacles)<=256,"Mobile scene budget exceeded")
    validate_walk(hx,hz,spec["spawn"],obstacles)
    data=glb.bytes()
    require(len(data)<16*1024*1024,"GLB too large")
    manifest={"format":"virtual-tabletop","version":1,"name":spec["name"],"bounds":[hx,hz],"spawn":spec["spawn"],"boxes":[],"obstacles":obstacles,"glb":base64.b64encode(data).decode()}
    if "lighting" in spec:
        manifest["lighting"]=validate_lighting(spec["lighting"])
    return manifest,data,preview,len(glb.d["nodes"]),len(glb.d["meshes"])

def validate_walk(hx,hz,spawn,obstacles):
    def clear(x,z):
        return abs(x)<hx-.35 and abs(z)<hz-.35 and not any(a-.32<=x<=a+w+.32 and b-.32<=z<=b+d+.32 for a,b,w,d in obstacles)
    require(clear(*spawn),"Blocked spawn")
    start=tuple(round(v*2) for v in spawn)
    require(clear(start[0]/2,start[1]/2),"Spawn off navigation grid")
    reached={start}; q=collections.deque([start])
    while q:
        x,z=q.popleft()
        for i,j in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if (i,j) not in reached and clear(i/2,j/2):
                reached.add((i,j));q.append((i,j))
    free=sum(clear(x/2,z/2) for x in range(-int(hx*2),int(hx*2)+1) for z in range(-int(hz*2),int(hz*2)+1))
    require(len(reached)>=free*.85,"Disconnected walkable floor")

def svg(spec,preview):
    w,d=spec["size"]; hx,hz=w/2,d/2; k=24
    W,H=w*k+40,d*k+70
    items=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#111722"/><text x="20" y="25" font-family="sans-serif" font-size="17" fill="#fff">{html.escape(spec["name"])}</text><rect x="20" y="40" width="{w*k}" height="{d*k}" fill="#394453" stroke="#8293a2" stroke-width="3"/>']
    for kind,(x,z,sx,sz) in preview:
        px=20+(x+hx)*k; py=40+(z+hz)*k
        items.append(f'<rect x="{px}" y="{py}" width="{sx*k}" height="{sz*k}" rx="2" fill="#577486" stroke="#8bd4db"/><text x="{px+sx*k/2}" y="{py+sz*k/2+3}" font-family="sans-serif" font-size="9" fill="white" text-anchor="middle">{html.escape(kind)}</text>')
    x,z=spec["spawn"];items.append(f'<circle cx="{20+(x+hx)*k}" cy="{40+(z+hz)*k}" r="6" fill="#6ee7a6"/><text x="20" y="{H-8}" fill="#aab9c8" font-family="sans-serif" font-size="11">Planta de validação — ponto verde: entrada</text></svg>')
    return "".join(items)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("campaign",type=Path);ap.add_argument("--out",type=Path,default=Path("dist/scenes"))
    args=ap.parse_args();maps=json.loads(args.campaign.read_text())["maps"]
    require(1<=len(maps)<=50,"Expected 1–50 maps")
    require(len({m["id"] for m in maps})==len(maps),"Duplicate map IDs")
    results=[]
    for spec in maps:
        manifest,glb,preview,nodes,meshes=build(spec)
        raw=json.dumps(manifest,ensure_ascii=False,separators=(",",":")).encode()
        require(len(raw)<24*1024*1024,"VSCENE too large")
        results.append((spec,raw,glb,svg(spec,preview),nodes,meshes))
    args.out.mkdir(parents=True,exist_ok=True)
    index=[]
    for spec,raw,glb,plan,nodes,meshes in results:
        id=spec["id"]
        (args.out/(id+".vscene")).write_bytes(raw)
        (args.out/(id+".glb")).write_bytes(glb)
        (args.out/(id+".svg")).write_text(plan,encoding="utf8")
        index.append({"id":id,"name":spec["name"],"bytes":len(raw),"nodes":nodes,"shared_meshes":meshes})
    (args.out/"index.json").write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(index,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
