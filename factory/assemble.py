#!/usr/bin/env python3
"""Compose optional external models/textures into existing VSCENE, retaining collision validation."""
import argparse,base64,hashlib,json,math,struct,subprocess,tempfile,shutil
from urllib.parse import unquote,urlsplit
from pathlib import Path
from build import validate_walk,require

def verify_vertex_colors(raw,d,json_length):
    """glTF floating vertex colors must stay within [0,1]."""
    start=28+json_length
    for mesh in d.get("meshes",[]):
        for primitive in mesh.get("primitives",[]):
            index=primitive.get("attributes",{}).get("COLOR_0")
            if index is None: continue
            a=d["accessors"][index]
            if a["componentType"]!=5126:
                require(a.get("normalized",False),"Integer vertex colors must be normalized")
                continue
            require("sparse" not in a,"Sparse vertex colors unsupported")
            width={"VEC3":3,"VEC4":4}.get(a["type"])
            require(width is not None,"Invalid vertex color type")
            v=d["bufferViews"][a["bufferView"]]
            offset=start+v.get("byteOffset",0)+a.get("byteOffset",0)
            stride=v.get("byteStride",4*width)
            for i in range(a["count"]):
                values=struct.unpack_from("<"+str(width)+"f",raw,offset+i*stride)
                require(all(math.isfinite(x) and 0<=x<=1 for x in values),"Vertex color outside [0,1]")

def check_glb(raw):
    require(len(raw)<=16*1024*1024 and raw[:4]==b"glTF","GLB size/header")
    length=struct.unpack_from("<I",raw,12)[0]
    d=json.loads(raw[20:20+length])
    require(len(d.get("nodes",[]))<=512 and len(d.get("meshes",[]))<=256 and len(d.get("images",[]))<=16,"Mobile model budget")
    require(sum(a["count"] for a in d.get("accessors",[]))<=1200000,"Accessor budget")
    require(not d.get("extensionsRequired"),"Unsupported required extension")
    require(not any("uri" in x for key in ("images","buffers") for x in d.get(key,[])),"External resource")
    verify_vertex_colors(raw,d,length)
    return d

def prepare_gltf(source, destination):
    """Resolve the pack's external resources without changing the original files.
    A missing or ambiguous resource is a hard failure, never a blank texture.
    """
    source=Path(source).resolve()
    if source.suffix.lower()!=".gltf": return str(source)
    root=next((p for p in source.parents if p.name=="files"),source.parent)
    model=json.loads(source.read_text(encoding="utf-8"))
    destination.mkdir(parents=True,exist_ok=True)
    for kind in ("images","buffers"):
        for index,entry in enumerate(model.get(kind,[])):
            uri=entry.get("uri")
            if not uri or uri.startswith("data:"): continue
            url=urlsplit(uri)
            require(not url.scheme and not url.netloc and not url.query and not url.fragment,"Unsafe external asset URI")
            relative=unquote(url.path).replace(chr(92),"/")
            require(not Path(relative).is_absolute(),"Absolute asset path")
            target=(source.parent/relative).resolve()
            require(target.is_relative_to(root),"Asset path outside pack")
            if not target.is_file():
                # Some packs reference shared textures as if they were next to each mesh.
                matches=sorted(p for p in root.rglob("*") if p.is_file() and p.name.casefold()==Path(relative).name.casefold())
                require(matches,"Missing "+kind+" resource: "+relative)
                hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in matches}
                require(len(hashes)==1,"Ambiguous "+kind+" resource: "+relative)
                target=matches[0]
                print("Resolved shared resource:",relative,"->",target.relative_to(root),flush=True)
            require(target.stat().st_size>0,"Empty resource: "+str(target))
            dest=destination/(kind+"_"+str(index)+target.suffix.lower())
            shutil.copyfile(target,dest)
            entry["uri"]=dest.name
    result=destination/"model.gltf"
    result.write_text(json.dumps(model),encoding="utf-8")
    return str(result)

def verify_material_maps(before,after,requested):
    previous={m.get("name"):m for m in before.get("materials",[]) if m.get("name")}
    result={m.get("name"):m for m in after.get("materials",[]) if m.get("name")}
    def has(m,key):
        return key in (m.get("pbrMetallicRoughness",{}) if key=="baseColorTexture" else m)
    for name,material in previous.items():
        # Unused materials may be legitimately removed by the exporter.
        if name not in result: continue
        for key in ("baseColorTexture","normalTexture","occlusionTexture"):
            require(not has(material,key) or has(result[name],key),"Lost "+key+" on "+name)
    for name,material in requested.items():
        require(name in result and has(result[name],"baseColorTexture"),"Missing exported color: "+name)
        if material.get("normal"): require(has(result[name],"normalTexture"),"Missing exported normal: "+name)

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
        before=check_glb(base.read_bytes())
        job.write_text(json.dumps({"base":str(base),"output":str(model),"rects":str(rects),"textures":{k:{"file":local(v["file"]),**({"normal":local(v["normal"])} if v.get("normal") else {})} for k,v in spec.get("textures",{}).items()},"props":[dict(p,file=prepare_gltf(local(p["file"]),tmp/("prop_"+str(i)))) for i,p in enumerate(props)]}))
        for tex in spec.get("textures",{}).values(): require(tex.get("license") in ("CC0","CC-BY-4.0","original","test-only") and tex.get("source"),"Texture provenance required")
        subprocess.run([blender,"--background","--python-exit-code","1","--python",str(Path(__file__).with_name("blender_assemble.py")),"--",str(job)],check=True,timeout=240)
        raw=model.read_bytes();after=check_glb(raw)
        verify_material_maps(before,after,spec.get("textures",{}))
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
