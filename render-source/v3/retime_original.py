"""Retimes existing curves to 30fps without changing motion in seconds.
Run with the recovered original or revised packed scene. No geometry is replaced.
This produces an editable source, not rendered evidence of improved motion.
"""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
oldfps=s.render.fps/s.render.fps_base;scale=30/oldfps
for action in bpy.data.actions:
 for c in action.fcurves:
  for k in c.keyframe_points:
   k.co.x=1+(k.co.x-1)*scale
   k.handle_left.x=1+(k.handle_left.x-1)*scale
   k.handle_right.x=1+(k.handle_right.x-1)*scale
for m in s.timeline_markers:m.frame=round(1+(m.frame-1)*scale)
s.frame_end=round(1+(s.frame_end-1)*scale);s.render.fps=30;s.render.fps_base=1
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.cycles.samples=64;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025
s.frame_set(1);bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
out=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('Original choreography retimed from',oldfps,'to 30fps;',s.frame_end,'frames. Unrendered source.')
