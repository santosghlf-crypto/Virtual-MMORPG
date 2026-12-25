import base64, hashlib, io, json, pathlib, sys
from PIL import Image,ImageStat
out=pathlib.Path(sys.argv[1]);p=out/'london.png'
im=Image.open(p).convert('RGB'); assert im.size==(1024,768),im.size
assert max(ImageStat.Stat(im).stddev)>15,'blank image'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
im.thumbnail((768,768));im.save(out/'preview.jpg',format='JPEG',quality=78,optimize=True)
report={'result':'pass','model':'FLUX.2 Klein 4B Q4_0','text_encoder':'Qwen3-4B Q4_K_M','size':[1024,768],'seed':241225,'steps':4,'generated_png_sha256':sha(p),'preview_sha256':sha(out/'preview.jpg'),'time':(out/'inference_time.txt').read_text(),'visual_quality':'pending manual review','map_playability':'not yet registered'}
(out/'report.json').write_text(json.dumps(report,indent=2))
print('FLUX2 BENCHMARK VERIFIED',json.dumps(report))
# A bounded low-resolution visual-debug thumbnail, full image in workflow artifact.
b=base64.b64encode((out/'preview.jpg').read_bytes()).decode()
assert len(b)<200000,'preview unexpectedly large'
for i in range(0,len(b),2048):print('FLUX_PREVIEW_B64 %04d %s'%(i//2048,b[i:i+2048]))
