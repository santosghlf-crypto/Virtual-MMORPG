"""Evidence gate for the exact package and previews; no automated artistic approval."""
import argparse, base64, hashlib, io, json, struct
from pathlib import Path
from PIL import Image,ImageStat

def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gate(folder):
    b=json.loads((folder/'compiled.json').read_text());p=folder/(b['slug']+'.vscene');raw=p.read_bytes();m=json.loads(raw)
    glb=base64.b64decode(m['glb'],validate=True);require(glb==(folder/(b['slug']+'.glb')).read_bytes(),'different packaged geometry');require(len(raw)<=24*1024**2 and len(glb)<=16*1024**2,'file budget');require(struct.unpack_from('<III',glb)==(0x46546c67,2,len(glb)),'invalid GLB')
    n,t=struct.unpack_from('<II',glb,12);require(t==0x4e4f534a and n<=2*1024**2,'invalid GLB JSON');d=json.loads(glb[20:20+n]);length,t=struct.unpack_from('<II',glb,20+n);blob=glb[28+n:];require(t==0x004e4942 and len(blob)==length,'invalid binary')
    require(not d.get('extensionsRequired') and not any('uri' in item for k in ('buffers','images') for item in d.get(k,[])),'untrusted external or required resource')
    require(len(d['images'])<=16 and len(d['nodes'])<=512 and len(d['meshes'])<=256,'asset budget');require(sum(a['count'] for a in d['accessors'])<=1_200_000,'accessor budget')
    tex=[];memory=0
    for img in d['images']:
        v=d['bufferViews'][img['bufferView']];start=v.get('byteOffset',0);end=start+v['byteLength'];require(v['buffer']==0 and 0<=start<end<=len(blob),'bad texture bounds')
        with Image.open(io.BytesIO(blob[start:end])) as im:
            im.load();require(max(im.size)<=4096,'texture dimension');tex.append({'name':img.get('name'),'size':list(im.size)});w,h=im.size
            while True:
                memory+=4*w*h
                if w==h==1:break
                w,h=max(1,w//2),max(1,h//2)
    require(memory<=48*1024**2,'estimated decoded texture budget')
    tris=sum(d['accessors'][prim['indices']]['count']//3 for mesh in d['meshes'] for prim in mesh['primitives']);require(tris<=100_000,'triangle budget')
    prov=json.loads((folder/'render_provenance.json').read_text());require(prov['glb_sha256']==sha(glb),'stale preview geometry');views={}
    for view in ('top','iso','opposite','detail'):
        f=folder/('preview_'+view+'.png');digest=sha(f.read_bytes());require(digest==prov['views'][view],'preview does not match provenance')
        with Image.open(f) as im:im.load();require(min(im.size)>=720 and max(ImageStat.Stat(im.convert('RGB')).stddev)>5,'blank preview')
        views[view]=digest
    require(len(set(views.values()))==4,'duplicate preview');log=(folder/'godot.log').read_text();require('STAGED SCENE PASS:' in log and 'SCRIPT ERROR' not in log and 'ERROR:' not in log,'Godot runtime not verified')
    require(m['obstacles']==b['obstacles'] and m['bounds']==[n/2 for n in b['size']] and m['spawn']==b['spawn'],'manifest does not match blueprint')
    return {'scene':p.name,'scene_sha256':sha(raw),'glb_sha256':sha(glb),'scene_bytes':len(raw),'triangles':tris,'mesh_count':len(d['meshes']),'textures':tex,'estimated_decoded_texture_mib':round(memory/1024**2,2),'collisions':len(m['obstacles']),'waypoints':b['waypoints'],'lights':len(m['lighting']['local_lights']),'runtime':next(line for line in log.splitlines() if 'STAGED SCENE PASS:' in line),'previews':views,'technical':'passed','visual_review':'manual_required','device_test':'not_performed'}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('folder',type=Path);a=ap.parse_args();result=gate(a.folder);(a.folder/'quality_report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
