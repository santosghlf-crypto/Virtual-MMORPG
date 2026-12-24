"""Package VSCENE files as a manifest-ordered ZIP transport."""
import sys,json,hashlib,zipfile
from pathlib import Path
target=Path(sys.argv[1]); title=sys.argv[2]; paths=[Path(x) for x in sys.argv[3:]]
assert 1<=len(paths)<=32 and len(title)<=64 and title.strip()
assert len({p.name.lower() for p in paths})==len(paths)
entries=[]
total=0
with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
    for path in paths:
        b=path.read_bytes(); total+=len(b)
        assert path.suffix==".vscene" and 0<len(b)<=24*1024*1024 and total<=256*1024*1024
        scene=json.loads(b); assert scene["format"]=="virtual-tabletop" and scene["version"]==1
        z.writestr(path.name,b)
        entries.append({"path":path.name,"sha256":hashlib.sha256(b).hexdigest()})
    z.writestr("campaign.json",json.dumps({"format":"virtual-tabletop-campaign","version":1,"name":title,"maps":entries},ensure_ascii=False))
assert target.stat().st_size<=96*1024*1024
