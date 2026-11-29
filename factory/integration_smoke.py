"""Offline test: real Blender assembly, synthetic texture/prop; optional live sources."""
import argparse,json, tempfile,sys
from pathlib import Path
from build import GLB,texture_png
from assemble import assemble,check_glb,prepare_gltf
from asset_sources import poly_texture,unpack_pack,list_models

p=argparse.ArgumentParser();p.add_argument("base",type=Path);p.add_argument("--live",action="store_true");p.add_argument("--out",type=Path,default=Path("dist/integration"))
a=p.parse_args()
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    texture=t/"floor.png";texture.write_bytes(texture_png("floor","657065",128))
    normal=t/"normal.png";normal.write_bytes(texture_png("normal","8080ff",128))
    pack=t/"files";(pack/"models").mkdir(parents=True);(pack/"shared").mkdir()
    (pack/"shared"/"trim.png").write_bytes(texture.read_bytes())
    sample=pack/"models"/"example.gltf"
    sample.write_text(json.dumps({"images":[{"uri":"trim.png"}]}))
    fixed=Path(prepare_gltf(sample,t/"resolved"))
    assert (fixed.parent/json.loads(fixed.read_text())["images"][0]["uri"]).read_bytes()==texture.read_bytes()
    sample.write_text(json.dumps({"images":[{"uri":"not_available.png"}]}))
    try:
        prepare_gltf(sample,t/"missing")
    except ValueError:
        pass
    else:
        raise AssertionError("Missing texture was accepted")
    g=GLB();g.node("sample","box",[0,.5,0],[1,1,1],"steel")
    prop=t/"prop.glb";prop.write_bytes(g.bytes())
    source="synthetic test fixture"
    spec={"textures":{"floor":{"file":str(texture),"normal":str(normal),"license":"original","source":source}},"props":[{"file":str(prop),"license":"original","source":source,"position":[0,0],"size":1,"solid":True}]}
    if a.live:
        tex=poly_texture("sand_01")
        spec["textures"]["floor"]={"file":str(tex),"license":"CC0","source":"https://polyhaven.com/a/sand_01"}
        spec["props"]=[]
        for name,x in [("quaternius",-2.5),("kenney",2.5)]:
            models=list_models(unpack_pack(name))
            if not models: raise RuntimeError("No model in "+name)
            # deterministic candidate selection; prefer crate/furniture where available.
            choices=[m for m in models if any(k in m.stem.lower() for k in ("crate","box","chair","prop"))] or models
            spec["props"].append({"file":str(choices[0]),"license":"CC0","source":name,"position":[x,0],"size":1,"solid":True})
    path=t/"art.json";path.write_text(json.dumps(spec))
    out=a.out/"assembled.vscene";assemble(a.base,path,out)
    d=check_glb(out.with_suffix(".glb").read_bytes())
    assert d["images"] and d["meshes"]
    if not a.live:
        assert any(m.get("name")=="floor" and "normalTexture" in m for m in d["materials"]), "Normal map was lost"
    print("INTEGRATION_SMOKE: PASS")
