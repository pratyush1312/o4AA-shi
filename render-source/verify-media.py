"""Check the delivered resolution tiers and write the production provenance manifest."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
media=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunks in iter(lambda:f.read(1<<20),b''):h.update(chunks)
 return h.hexdigest()
result={'source':'Original packed Work Blender scene; same camera, action curves, meshes and material nodes, with fixed screen and ticket graphics replaced.',
'original_scene_sha256':digest(Path('deliverables/Absolute_Trust_Opening.blend')),
'revised_scene_sha256':digest(Path('deliverables/Absolute_Trust_Revised.blend')),
'frame_count':240,'source_master_pixels':[3840,2160], 'fps_authored':12,
'render_engine':'Blender 4.3.2 Cycles CPU, native full-resolution rays; original depth-of-field and materials.',
'color':'AgX to sRGB, full-size OIDN filtering before downsampling',
'production_runtime':{'local':'Blender 4.3.2 CPU','hosted':'Official Blender 4.3.2 Linux, CPU','hosted_blender_distribution_sha256':'4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6','hosted_scene_commit':'0d7d0097b34fb3e692c51e867ec6b5f8c9390b3a','python_oidn_package':'0.2.1'},
'photo_samples':16,'motion_samples':2,'upscaling':False,
'camera_paths_preserved':True,'per_frame':[],'master_stills':[]}
for name in ('campus','threshold','workspace','spy','printer'):
 p=media/(name+'-3840.webp');im=Image.open(p);im.verify()
 assert im.size==(3840,2160),(p,im.size)
 result['master_stills'].append({'image':p.name,'pixels':im.size,'sha256':digest(p)})
for i in range(1,241):
 entry={'frame':i,'tiers':{}}
 for tier in (540,1080,2160):
  p=media/'motion'/str(tier)/f'{i:04}.webp'
  with Image.open(p) as im:
   assert im.size==(tier*16//9,tier),(p,im.size)
   im.verify();entry['tiers'][str(tier)]={'bytes':p.stat().st_size,'sha256':digest(p)}
 result['per_frame'].append(entry)
dest.parent.mkdir(exist_ok=True,parents=True)
dest.write_text(json.dumps(result,indent=2)+'\n')
print('Validated 5 native master stills and 720 responsive physical motion images.')
