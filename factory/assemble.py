#!/usr/bin/env python3
"""Compose optional external models/textures into existing VSCENE, retaining collision validation."""
import argparse,base64,json,math,struct,subprocess,tempfile
from pathlib import Path
from build import validate_walk,require

def check_glb(raw):
    require(len(raw)<=16*1024*1024 and raw[:4]==b"glTF","GLB size/header")
    length=struct.unpack_from("<I",raw,12)[0]
    d=json.loads(raw[20:20+length])
    require(len(d.get("nodes",[]))<=512 and len(d.get("meshes",[]))<=256 and len(d.get("images",[]))<=16,"Mobile model budget")
    require(sum(a["count"] for a in d.get("accessors",[]))<=1200000,"Accessor budget")
    require(not d.get("extensionsRequired"),"Unsupported required extension")
    require(not any("uri" in x for key in ("images","buffers") for x in d.get(key,[])),"External resource")
    return d

def assemble(scene_path,spec_path,out,blender="blender"):
    scene=json.loads(scene_path.read_text());spec=json.loads(spec_path.read_text())
    props=spec.get("props",[])
    require(len(props)<=32,"Prop budget")
    for prop in props:
        require(prop.get("license") in ("CC0","CC-BY-4.0","original"),"Missing permitted license")
        require(prop.get("source"),"Missing asset source")
        require(0.1<=prop["size"]<=12 and len(prop["position"])==2 and all(math.isfinite(x) for x in prop["position"]),"Invalid prop")
    def local(p): return str((spec_path.parent/p).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);base=tmp/"base.glb";model=tmp/"out.glb";rects=tmp/"rects.json";job=tmp/"job.json"
        base.write_bytes(base64.b64decode(scene["glb"],validate=True))
        job.write_text(json.dumps({"base":str(base),"output":str(model),"rects":str(rects),"textures":{k:local(v["file"]) for k,v in spec.get("textures",{}).items()},"props":[dict(p,file=local(p["file"])) for p in props]}))
        for tex in spec.get("textures",{}).values(): require(tex.get("license") in ("CC0","CC-BY-4.0","original","test-only") and tex.get("source"),"Texture provenance required")
        subprocess.run([blender,"--background","--python-exit-code","1","--python",str(Path(__file__).with_name("blender_assemble.py")),"--",str(job)],check=True,timeout=240)
        raw=model.read_bytes();check_glb(raw)
        hx,hz=scene["bounds"]
        obstacles=scene.setdefault("obstacles",[])
        for rect in json.loads(rects.read_text()):
            x,z,w,d=rect
            require(w>0 and d>0 and -hx<=x<=x+w<=hx and -hz<=z<=z+d<=hz,"Prop outside map")
            require(not any(x+w>a and a+c>x and z+d>b and b+e>z for a,b,c,e in obstacles),"Prop overlap")
            obstacles.append(rect)
        require(len(obstacles)<=256,"Collision budget")
        validate_walk(hx,hz,scene["spawn"],obstacles)
        scene["glb"]=base64.b64encode(raw).decode()
        scene["credits"]=scene.get("credits",[])+[{k:v.get(k) for k in ("source","license","author")} for v in [*props,*spec.get("textures",{}).values()]]
        payload=json.dumps(scene,ensure_ascii=False,separators=(",",":")).encode()
        require(len(payload)<=24*1024*1024,"Package too large")
        out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload)
        out.with_suffix(".glb").write_bytes(raw)
        out.with_suffix(".credits.json").write_text(json.dumps(scene["credits"],ensure_ascii=False,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("scene",type=Path);p.add_argument("spec",type=Path);p.add_argument("output",type=Path);p.add_argument("--blender",default="blender")
    a=p.parse_args();assemble(a.scene,a.spec,a.output,a.blender)
