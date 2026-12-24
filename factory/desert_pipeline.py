"""Chronus Gate desert airport: deterministic layout + actual external art sources."""
import argparse,base64,json,math,random,shutil
from pathlib import Path
from build import GLB,CAT,validate_walk
from assemble import assemble,check_glb
from asset_sources import poly_texture,unpack_pack,list_models,PACKS

def base_scene(out):
    CAT["materials"].update(floor="#b99a62",cloth="#8c7961",wall="#555d60",trim="#746c58",dark="#393a37",steel="#7e7b6c",amber="#d69a48")
    g=GLB();obs=[]
    def part(name,pos,size,mat="wall",solid=False,kind="box",yaw=0):
        g.node(name,kind,pos,size,mat,yaw)
        if solid:
            x,y,z=pos;w,h,d=size;a=math.radians(yaw)
            w,d=abs(math.cos(a))*w+abs(math.sin(a))*d,abs(math.sin(a))*w+abs(math.cos(a))*d
            obs.append([x-w/2,z-d/2,w,d])
    part("desert",[0,-.2,0],[40,.4,32],"floor")
    part("concrete_apron",[0,.015,11],[18,.03,8],"trim")
    part("weathered_facade_left",[-11,1.5,14],[16,3,1],"wall",True)
    part("weathered_facade_right",[11,1.5,14],[16,3,1],"wall",True)
    part("exit_lintel",[0,3.1,14],[6,0.6,1.6],"steel")
    part("exit_signal",[0,3.4,13.15],[4,.22,.06],"cyan")
    for x in (-5,5,-15,15):
        part("structural_pier",[x,1.8,13.3],[.6,3.6,1.1],"steel")
    for side in (-1,1):
        for i,z in enumerate((6,1,-5)):
            x=side*(10+2*(i%2))
            part("shelter_floor",[x,.12,z],[4,.24,3],"trim",True)
            for dx in (-1.8,1.8):
                for dz in (-1.3,1.3):part("shelter_post",[x+dx,1.1,z+dz],[.11,2.2,.11],"dark")
            part("canvas_canopy",[x,2.25,z],[4.25,.16,3.2],"cloth")
            part("canvas_back",[x,1.1,z-1.45],[4,2.1,.12],"cloth")
            part("supply_chest",[x,.5,z],[1.5,.75,.85],"steel")
        for i in range(5):
            z=9-i*3.1
            part("path_marker",[side*3.5,.46,z],[.15,.92,.15],"dark")
            part("warning_lamp",[side*3.5,.98,z],[.24,.12,.24],"amber")
        for x,z in ((17,-9),(16,-12),(7,-12)):
            part("sand_rock",[side*x,.27,z],[2,.54,1.7],"floor",True,"cylinder")
    for x in (-6.5,6.5):
        part("cargo_container",[x,.9,8],[2.3,1.8,3],"wall",True)
        for i in range(6):part("container_rib",[x-1.17,.9,6.8+i*.46],[.06,1.7,.12],"steel")
    rng=random.Random(2711)
    for i in range(32):
        x=rng.choice([-1,1])*rng.uniform(4.3,18)
        z=rng.uniform(-14,5)
        part("debris",[x,.05,z],[rng.uniform(.15,.65),.1,rng.uniform(.15,.5)],rng.choice(["dark","trim","steel"]),yaw=rng.randrange(360))
    validate_walk(20,16,[0,12],obs)
    raw=g.bytes();check_glb(raw)
    scene={"format":"virtual-tabletop","version":1,"name":"Chronus Gate — Terminal de Cinzas","bounds":[20,16],"spawn":[0,12],"boxes":[],"obstacles":obs,"glb":base64.b64encode(raw).decode()}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(scene,ensure_ascii=False,separators=(",",":")))
    return out

def run(output,mm):
    current=base_scene(output/"base.vscene")
    report={}
    def stage(name,make_spec):
        nonlocal current
        try:
            spec=make_spec()
            path=output/(name+".art.json");path.write_text(json.dumps(spec,indent=2))
            dest=output/(name+".vscene")
            assemble(current,path,dest)
            current=dest
            report[name]={"status":"applied"}
        except Exception as exc:
            report[name]={"status":"skipped","error":str(exc)}
            print("OPTIONAL SOURCE FAILED:",name,repr(exc),flush=True)
    def poly():
        sand=poly_texture("sand_01")
        return {"textures":{"floor":{"file":str(sand.resolve()),"source":"https://polyhaven.com/a/sand_01","license":"CC0"}}}
    def material():
        files=sorted(mm.rglob("*.png"))
        color=[p for p in files if any(k in p.stem.lower() for k in ("albedo","basecolor","base_color","diffuse","color")) and not any(k in p.stem.lower() for k in ("normal","rough","metallic","height"))]
        normal=[p for p in files if p.stem.lower().endswith("_normal")]
        if not color or not normal: raise RuntimeError("Material Maker requires both color and normal maps")
        return {"textures":{"wall":{"file":str(color[0].resolve()),"normal":str(normal[0].resolve()),"source":"Material Maker 1.7 bundled bricks example","license":"test-only"}}}
    def pack(name,positions):
        models=list_models(unpack_pack(name))
        terms=("crate","container","console","prop","wall","panel","door")
        candidates=[p for p in models if any(k in p.stem.lower() for k in terms)] or models
        candidates=sorted(candidates,key=lambda p:(p.suffix.lower()!=".glb",p.name.casefold()))
        if not candidates: raise RuntimeError("No assets from "+name)
        return {"props":[{"file":str(candidates[i%len(candidates)].resolve()),"source":PACKS[name][1],"license":"CC0","position":pos,"size":1.8,"yaw":90*i,"solid":True} for i,pos in enumerate(positions)]}
    stage("polyhaven",poly)
    stage("material_maker",material)
    stage("quaternius",lambda:pack("quaternius",[[-6,-4],[6,-4]]))
    stage("kenney",lambda:pack("kenney",[[-6,3],[6,3]]))
    final=output/"Terminal_de_Cinzas.vscene"
    shutil.copyfile(current,final)
    scene=json.loads(final.read_text())
    raw=base64.b64decode(scene["glb"]);check_glb(raw)
    final.with_suffix(".glb").write_bytes(raw)
    final.with_suffix(".credits.json").write_text(json.dumps(scene.get("credits",[]),indent=2))
    (output/"integration-report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    print("DESERT_VALIDATED; all_sources="+str(all(v["status"]=="applied" for v in report.values())))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("dist/desert"));p.add_argument("--mm",type=Path,default=Path("dist/material-maker"));p.add_argument("--base-only",action="store_true");a=p.parse_args()
    if a.base_only:base_scene(a.out/"base.vscene")
    else:run(a.out,a.mm)
