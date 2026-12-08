"""Render remaining true UHD exposures from the neutral, packed Work revision.

Choose between a single native tile and the initial 2048 px tiling strategy by
comparing identical frames for both elapsed time and channel differences.
"""
import bpy,sys,time,os,json,subprocess
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];out,proof=map(lambda s:Path(s).resolve(),args[:2]);proof.parent.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=6
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=2;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=0
s.render.use_border=False
assert s['native_master']=='3840x2160'
def capture(frame,path):
    s.frame_set(frame);s.render.filepath=str(path)
    t=time.perf_counter();bpy.ops.render.render(write_still=True)
    return time.perf_counter()-t
def missing(frame):
    name=f'{frame:04}'
    return not ((out/(name+'.png')).exists() or (out/(name+'.done')).exists())
ordered=list(dict.fromkeys([185,198,213,230,240,90,118,146,165,175,48,65]+list(range(1,241))))
todo=[n for n in ordered if missing(n)]
if todo and os.environ.get('O4AA_PROFILE_TILES') == '1':
    chosen=todo[0]
    # Warm geometry and materials once before timing the matched full-size renders.
    s.cycles.use_auto_tile=True;s.render.use_border=True;s.render.use_crop_to_border=True
    s.render.border_min_x=.498;s.render.border_max_x=.502;s.render.border_min_y=.498;s.render.border_max_y=.502
    capture(chosen,out/'profile-warmup.png')
    s.render.use_border=False;s.render.use_crop_to_border=False
    times={}
    for tiled in (True,False):
        s.cycles.use_auto_tile=tiled
        times[tiled]=capture(chosen,out/('profile-'+str(tiled)+'.png'))
    src=Path(__file__).resolve().parent/'measure-native-pixels.py'
    stats=json.loads(subprocess.check_output(['python',str(src),str(out/'profile-True.png'),str(out/'profile-False.png')]))
    match=stats['mean_absolute_channel_difference']<.15 and stats['p999']<=3
    tiled=not (match and times[False]<times[True]*.98)
    proof.write_text(json.dumps({'frame':chosen,'seconds':times,'pixels':stats,'selected':'2048 tiles' if tiled else 'single full frame','threads':6},indent=2))
    print('Verified native render profile',proof.read_text(),flush=True)
    s.cycles.use_auto_tile=tiled
    (out/('profile-'+str(tiled)+'.png')).replace(out/(f'{chosen:04}.png'))
    for f in out.glob('profile-*.png'):f.unlink()
for frame in todo:
    if not missing(frame):
        continue
    staging=out/(f'{frame:04}.part.png')
    capture(frame,staging)
    staging.replace(out/(f'{frame:04}.png'))
