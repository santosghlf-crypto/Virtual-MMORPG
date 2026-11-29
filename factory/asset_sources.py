#!/usr/bin/env python3
"""Scene Factory's optional, cached public asset sources."""
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile, urllib.request, zipfile
from pathlib import Path
from urllib.parse import urlparse

UA = "VirtualTabletopSceneFactory/0.2"
PACKS = {
    "quaternius": ("https://opengameart.org/sites/default/files/modular_scifi_megakitstandard.zip", "https://quaternius.com/packs/modularscifimegakit.html"),
    "kenney": ("https://kenney.nl/media/pages/assets/modular-space-kit/8261428a47-1771146076/kenney_modular-space-kit_1.0.zip", "https://kenney.nl/assets/modular-space-kit"),
}
CACHE = Path(os.environ.get("SCENE_FACTORY_CACHE", ".scene-cache")).resolve()
def fetch(url, limit, target=None, md5=None):
    if urlparse(url).scheme != "https":
        raise ValueError("HTTPS only")
    if target and target.is_file():
        if target.stat().st_size <= limit and (not md5 or hashlib.md5(target.read_bytes()).hexdigest()==md5):
            return target
    req=urllib.request.Request(url, headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=45) as response:
        if urlparse(response.geturl()).scheme!="https": raise ValueError("Unsafe redirect")
        raw=response.read(limit+1)
    if len(raw)>limit: raise ValueError("Download exceeded budget")
    if md5 and hashlib.md5(raw).hexdigest()!=md5: raise ValueError("Hash mismatch")
    if target:
        target.parent.mkdir(parents=True,exist_ok=True)
        tmp=target.with_suffix(target.suffix+".tmp");tmp.write_bytes(raw);tmp.replace(target)
        return target
    return raw

def poly_texture(slug):
    if not re.fullmatch(r"[a-z0-9_-]+",slug): raise ValueError("Bad asset ID")
    print("Powered by Poly Haven —",slug)
    folder=CACHE/"polyhaven"/slug
    existing=list(folder.glob("color.*"))
    if existing and (folder/"source.json").exists(): return existing[0]
    data=json.loads(fetch("https://api.polyhaven.com/files/"+slug,4*1024*1024))
    maps={k.lower():v for k,v in data.items()}
    choices=next((maps[key].get("1k",{}) for key in ("diff","diffuse","albedo","basecolor") if key in maps),{})
    if not choices: print("Available maps:",list(data))
    for fmt in ("jpg","png"):
        rec=choices.get(fmt)
        if rec:
            result=fetch(rec["url"],8*1024*1024,folder/("color."+fmt),rec.get("md5"))
            (folder/"source.json").write_text(json.dumps({"source":"https://polyhaven.com/a/"+slug,"license":"CC0","sha256":hashlib.sha256(result.read_bytes()).hexdigest()}))
            return result
    raise ValueError("No supported 1k diffuse map")

def unpack_pack(name):
    url,source=PACKS[name]
    root=CACHE/name
    marker=root/"source.json"
    if marker.exists(): return root/"files"
    archive_path=root/"pack.zip"
    if archive_path.exists() and not zipfile.is_zipfile(archive_path): archive_path.unlink()
    archive=fetch(url,100*1024*1024,archive_path)
    if not zipfile.is_zipfile(archive):
        archive.unlink()
        raise ValueError("Provider did not return a ZIP: "+name)
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist()
        if len(infos)>10000 or sum(i.file_size for i in infos)>400*1024*1024: raise ValueError("Pack exceeds budget")
        output=root/"files"
        for info in infos:
            path=(output/info.filename).resolve()
            if not path.is_relative_to(output.resolve()) or (info.external_attr>>16)&0o170000==0o120000:
                raise ValueError("Unsafe archive")
            if info.is_dir(): continue
            path.parent.mkdir(parents=True,exist_ok=True)
            with z.open(info) as src,path.open("wb") as dst: shutil.copyfileobj(src,dst)
    marker.write_text(json.dumps({"source":source,"license":"CC0","sha256":hashlib.sha256(archive.read_bytes()).hexdigest()}))
    return root/"files"

def list_models(root):
    # Prefer glTF; keep sibling textures intact in the extracted pack.
    paths=sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".glb",".gltf",".fbx",".obj"))
    found={}
    priority={".glb":0,".gltf":1,".fbx":2,".obj":3}
    for p in paths:
        key=p.stem.lower()
        if key not in found or priority[p.suffix.lower()]<priority[found[key].suffix.lower()]: found[key]=p
    return list(found.values())

def material_maker(executable,graph,output):
    output.mkdir(parents=True,exist_ok=True)
    subprocess.run([executable,"--export-material","--target","Blender","-o",str(output.resolve()),str(graph.resolve())],check=True,timeout=180)
    files=sorted(output.rglob("*.png"))
    if not files: raise RuntimeError("Material Maker did not export PNGs")
    return files

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("pack");a.add_argument("name",choices=PACKS)
    a=s.add_parser("texture");a.add_argument("slug")
    a=s.add_parser("material");a.add_argument("graph",type=Path);a.add_argument("--exe",default="material_maker");a.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.cmd=="pack": print("\n".join(map(str,list_models(unpack_pack(args.name)))))
    elif args.cmd=="texture": print(poly_texture(args.slug))
    else: print("\n".join(map(str,material_maker(args.exe,args.graph,args.out))))
if __name__=="__main__": main()
