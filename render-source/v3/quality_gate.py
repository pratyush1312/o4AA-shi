import bpy,sys,time,json
from pathlib import Path
s=bpy.context.scene
out=Path('/workspace/scratch/f4ee0d4a6f23/v3/qa/quality');out.mkdir(parents=True,exist_ok=True)
s.render.engine='CYCLES';s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.threads_mode='FIXED';s.render.threads=8
s.cycles.samples=64;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025
s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_persistent_data=True
for frame in [95]:
 s.frame_set(frame);s.render.filepath=str(out/f'{frame:04}-64.png');t=time.time();bpy.ops.render.render(write_still=True)
 (out/f'{frame:04}.json').write_text(json.dumps({'frame':frame,'samples':64,'seconds':time.time()-t,'resolution':[3840,2160],'denoise':'raw; separate color-only OIDN comparison','originalCamera':True}))
