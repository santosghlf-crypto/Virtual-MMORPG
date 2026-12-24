"""Download official pinned extension, assert official metadata and archive SHA256."""
import hashlib,json,pathlib,sys,tomllib,urllib.parse,urllib.request,zipfile
URL='https://extensions.blender.org/api/v1/extensions/'
def get(url): return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Blender/4.5.3'}),timeout=90)
with get(URL) as r:
    index=json.load(r);base=r.geturl()
entry=next(x for x in index['data'] if x.get('id')=='brushstroke_tools' and x.get('version')=='1.2.3')
archive=urllib.parse.urljoin(base,entry['archive_url']); assert urllib.parse.urlsplit(archive).scheme=='https' and urllib.parse.urlsplit(archive).hostname=='extensions.blender.org'
with get(archive) as r: data=r.read(64*1024*1024+1)
assert len(data)<=64*1024*1024 and entry['archive_hash']=='sha256:'+hashlib.sha256(data).hexdigest()
# Also pin archive reviewed in the successful local test, not just latest catalog metadata.
assert hashlib.sha256(data).hexdigest()=='b66728b70b2d6af5ad942b5aa27fcc540db0972c22169480aa552d1e22061fe4'
p=pathlib.Path(sys.argv[1]);p.write_bytes(data)
with zipfile.ZipFile(p) as z: manifest=tomllib.loads(z.read('blender_manifest.toml').decode())
assert manifest['id']=='brushstroke_tools' and manifest['version']=='1.2.3'; print('OFFICIAL EXTENSION PASS',entry['archive_hash'])
