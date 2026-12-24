"""Negative checks against the actual built package; never modify original."""
import copy, json, shutil, tempfile, sys
from pathlib import Path
from quality_gate import technical, preview_gate
src=Path(sys.argv[1]); policy=json.loads(Path(sys.argv[2]).read_text())
def reject(fn, label):
    try: fn()
    except (ValueError,FileNotFoundError): print("PASS rejects",label)
    else: raise AssertionError("Accepted invalid evidence: "+label)
technical(src,policy)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)/"candidate"; shutil.copytree(src,root)
    bad=copy.deepcopy(policy)
    bad["min_texture_dimensions"]["Painted deck"]=[4096,4096]
    reject(lambda:technical(root,bad),"lower texture density")
    bad=copy.deepcopy(policy);bad["max_texture_memory_mib"]=1
    reject(lambda:technical(root,bad),"memory overflow")
    report_path=root/"report.json"; original=report_path.read_text()
    data=json.loads(original);data["waypoints"][0]["reached"]=False
    report_path.write_text(json.dumps(data))
    reject(lambda:technical(root,policy),"unreachable waypoint")
    data=json.loads(original);data["maxArchitecturalPanelMeters"]=3
    report_path.write_text(json.dumps(data))
    reject(lambda:technical(root,policy),"stretched wall panel")
    report_path.write_text(original)
    reject(lambda:preview_gate(root,policy),"missing visual evidence")
    (root/"godot.log").write_text("no validation")
    reject(lambda:technical(root,policy),"unproven import")
