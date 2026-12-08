"""Collect complete frame batches from verified, source-matched GitHub render branches."""
from pathlib import Path
import subprocess,io,tarfile,re,hashlib,sys,json
from PIL import Image
repo=Path('github-checkout');cache=Path('render-cache/remote-native');cache.mkdir(parents=True,exist_ok=True)
run='48014010135'
def git(*args,binary=False):
 return subprocess.check_output(['git','-C',str(repo),*args],text=not binary)
# Git refspecs allow a single glob. Only use branches belonging to this workflow run.
lines=git('ls-remote','--heads','origin','refs/heads/build-assets/'+run+'-*/*').splitlines()
refs=[]
for row in lines:
 sha,ref=row.split();m=re.fullmatch(r'refs/heads/build-assets/'+run+r'-(\d+)/(\d+)',ref)
 if m:refs.append((int(m[1]),int(m[2]),sha,ref))
parts={}
for attempt,batch,sha,ref in sorted(refs):parts[batch]=(sha,ref)
proof=[]
for batch,(sha,ref) in sorted(parts.items()):
 marker=cache/('batch-'+str(batch)+'.json')
 if marker.exists():
  value=json.loads(marker.read_text())
  if value['commit']==sha:proof.append(value);continue
 git('fetch','--quiet','origin',ref)
 if git('rev-parse',sha+':blender/Absolute_Trust_Revised.blend').strip()!=git('hash-object','blender/Absolute_Trust_Revised.blend').strip():raise ValueError('scene checksum differs')
 raw=git('archive',sha,'site/media/motion',binary=True)
 new=[]
 with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
  for item in archive:
   if not item.isfile():continue
   match=re.fullmatch(r'site/media/motion/(540|1080|2160)/(\d{4})\.webp',item.name)
   if not match or not 1+batch*20<=int(match[2])<=20+batch*20:raise ValueError(item.name)
   tier=int(match[1]);content=archive.extractfile(item).read()
   with Image.open(io.BytesIO(content)) as im:
    assert im.size==(tier*16//9,tier);im.verify()
   p=cache/match[1]/(match[2]+'.webp');p.parent.mkdir(exist_ok=True);p.write_bytes(content)
   new.append({'path':item.name,'mode':'100644','type':'blob','sha':hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()})
 assert len(new)==60,(batch,len(new))
 v={'batch':batch,'commit':sha,'ref':ref,'files':new};marker.write_text(json.dumps(v));proof.append(v)
(cache/'collected.json').write_text(json.dumps(proof))
print('Validated batches:',[v['batch'] for v in proof])
