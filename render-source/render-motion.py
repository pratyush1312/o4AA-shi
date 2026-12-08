"""Direct UHD renders of the original camera rail and independently rigged characters.

Each invocation owns a deterministic subset of the original frame numbers. Re-running a
range skips completed frames. A blank shaded stock surface receives HTML-generated ink in
the browser; the old fixed receipt and screen graphics are deliberately removed.
"""
import bpy,sys,os,time
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]; out=Path(args[0]).resolve();out.mkdir(exist_ok=True,parents=True)
start,stop,step,samples=map(int,args[1:5])
s=bpy.context.scene
s.render.engine='CYCLES';s.render.resolution_x=3840;s.render.resolution_y=2160
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.samples=samples;s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=1
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene_surfaces import apply_revised_surfaces
apply_revised_surfaces()
for frame in range(start,stop+1,step):
    stem=f'{frame:04}'
    final=out/(stem+'.png')
    if final.exists() or (out/(stem+'.done')).exists():continue
    s.frame_set(frame);s.render.filepath=str(out/(stem+'.part.png'))
    bpy.ops.render.render(write_still=True);os.replace(s.render.filepath,final)
