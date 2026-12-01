"""Independent scene evidence gate. Passing is NOT artistic approval."""
import argparse, base64, hashlib, io, json, math, struct
from pathlib import Path
from PIL import Image, ImageStat

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def texture_cost(w, h):
    total = 0
    while True:
        total += w*h*4
        if w == h == 1:
            return total
        w, h = max(1,w//2), max(1,h//2)

def technical(folder, policy):
    path = folder / policy["scene"]
    raw = path.read_bytes()
    m = json.loads(raw)
    require(m.get("format")=="virtual-tabletop" and m.get("version")==1, "Wrong scene format")
    require(len(raw)<=policy["max_scene_bytes"], "Scene byte budget exceeded")
    require(len(m["bounds"])==2 and all(3<=x<=40 for x in m["bounds"]), "Bounds out of range")
    require(len(m.get("obstacles",[]))<=256 and len(m.get("boxes",[]))<=256, "Collision budget exceeded")
    glb = base64.b64decode(m["glb"],validate=True)
    require(glb==(folder/"CG42_Estacao_Astral.glb").read_bytes(), "GLB differs from embedded model")
    require(len(glb)<=policy["max_glb_bytes"], "GLB byte budget exceeded")
    require(struct.unpack_from("<III",glb)==(0x46546c67,2,len(glb)), "Invalid GLB header")
    n,t=struct.unpack_from("<II",glb,12)
    require(t==0x4e4f534a and n<=2*1024*1024, "Invalid GLB JSON")
    d=json.loads(glb[20:20+n]); length,t=struct.unpack_from("<II",glb,20+n)
    binary=glb[28+n:]
    require(t==0x004e4942 and length==len(binary), "Invalid GLB binary")
    require(len(d["images"])<=16 and len(d["nodes"])<=512 and len(d["meshes"])<=256, "GLB count budget exceeded")
    require(sum(a["count"] for a in d["accessors"])<=1200000, "Accessor budget exceeded")
    require(not any("uri" in item for key in ("images","buffers") for item in d[key]), "External dependency")
    def view(i):
        v=d["bufferViews"][i]; start=v.get("byteOffset",0); end=start+v["byteLength"]
        require(v["buffer"]==0 and 0<=start<=end<=len(binary), "Invalid buffer view")
        return binary[start:end]
    def values(i, dimensions):
        a=d["accessors"][i]
        require(a["type"]==("SCALAR" if dimensions==1 else "VEC"+str(dimensions)), "Invalid accessor type")
        code={5126:"f",5125:"I",5123:"H"}.get(a["componentType"])
        require(code is not None, "Unsupported accessor component")
        size=struct.calcsize("<"+code); start=a.get("byteOffset",0)
        data=view(a["bufferView"])
        stride=d["bufferViews"][a["bufferView"]].get("byteStride",size*dimensions)
        require(stride>=size*dimensions and start>=0 and (a["count"]==0 or start+(a["count"]-1)*stride+size*dimensions<=len(data)), "Accessor exceeds view")
        return [struct.unpack_from("<"+code*dimensions,data,start+j*stride) for j in range(a["count"])]
    for mesh in d["meshes"]:
        for prim in mesh["primitives"]:
            attrs=prim["attributes"]
            positions=values(attrs["POSITION"],3); normals=values(attrs["NORMAL"],3); uv=values(attrs["TEXCOORD_0"],2)
            require(len(positions)==len(normals)==len(uv)>0, "Vertex attribute mismatch")
            require(all(math.isfinite(x) for a in positions+normals+uv for x in a), "Non-finite mesh values")
            require(all(-1e-5<=x<=1.00001 for a in uv for x in a), "UV out of atlas")
            indices=values(prim["indices"],1)
            require(len(indices)%3==0 and all(0<=x[0]<len(positions) for x in indices), "Invalid triangle indices")
    sizes={}; memory=0
    for item in d["images"]:
        with Image.open(io.BytesIO(view(item["bufferView"]))) as im:
            require(im.format=="PNG", "Unexpected image format")
            require(max(im.size)<=4096, "Texture exceeds 4096 pixels")
            im.load()
            require(item["name"] not in sizes, "Duplicate image name")
            sizes[item["name"]]=list(im.size)
            memory+=texture_cost(*im.size)
    for name, minimum in policy["min_texture_dimensions"].items():
        require(name in sizes and all(a>=b for a,b in zip(sizes[name],minimum)), "Texture resolution regression: "+name)
    require(memory<=policy["max_texture_memory_mib"]*1024*1024, "Decoded texture memory budget exceeded")
    report=json.loads((folder/"report.json").read_text())
    require(report.get("failed") is False and report.get("spawnClear") is True, "Generator checks failed")
    require(report["reachableFraction"]>=policy["min_reachable_fraction"], "Reachability regression")
    require(len(report["waypoints"])>=policy["min_waypoints"] and all(x["reached"] is True for x in report["waypoints"]), "Unreachable waypoint")
    require(0<report["maxArchitecturalPanelMeters"]<=policy["max_architectural_panel_m"]+1e-5, "Architecture panel length regression")
    require("CG42_IMPORT: PASS" in (folder/"godot.log").read_text() and "SCRIPT ERROR" not in (folder/"godot.log").read_text(), "Godot import not proven")
    return {"scene_sha256":digest(raw),"glb_sha256":digest(glb),"dimensions":sizes,"estimated_texture_mib":round(memory/1048576,2),"technical":"passed","visual_review":"pending","user_approval":"not_established","art_method":policy["art_method"],"limits_note":"Texture memory estimate only; device profiling not performed"}

def preview_gate(folder, policy):
    evidence=technical(folder,policy)
    provenance=json.loads((folder/"render_provenance.json").read_text())
    require(provenance["glb_sha256"]==evidence["glb_sha256"], "Previews are not bound to the delivered GLB")
    views={}
    for name in policy["required_views"]:
        p=folder/("preview_"+name+".png")
        data=p.read_bytes()
        require(digest(data)==provenance["views"].get(name), "Preview hash mismatch: "+name)
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            require(im.format=="PNG" and min(im.size)>=720, "Preview invalid or undersized: "+name)
            require(max(ImageStat.Stat(im.convert("RGB")).stddev)>5, "Blank preview: "+name)
        views[name]=digest(data)
    require(len(set(views.values()))==len(views), "Duplicate previews")
    evidence["render_evidence"]="passed"
    evidence["views"]=views
    # Rendering is evidence for manual inspection, not a machine decision about art.
    return evidence

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("--policy",type=Path,required=True)
    ap.add_argument("--previews",action="store_true")
    args=ap.parse_args()
    policy=json.loads(args.policy.read_text())
    result=(preview_gate if args.previews else technical)(args.folder,policy)
    (args.folder/("quality_visual_evidence.json" if args.previews else "quality_technical.json")).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
