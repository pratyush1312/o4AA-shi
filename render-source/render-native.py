"""Native master proofs from the packed opening scene. No upscaling is performed."""
import bpy,sys,os
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.cycles.samples=16
s.cycles.adaptive_threshold=.10
s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=8
for spec in args[1:]:
    frame,name=spec.split(':')
    s.frame_set(int(frame))
    s.render.filepath=str(out/(name+'.part.png'))
    bpy.ops.render.render(write_still=True)
    os.replace(s.render.filepath,out/(name+'.png'))
