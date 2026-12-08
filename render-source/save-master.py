"""Save the revised editable cinema master with the original action curves and scene objects."""
import sys
from pathlib import Path
import bpy
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from scene_surfaces import apply_revised_surfaces
apply_revised_surfaces()
bpy.context.scene.render.resolution_x=3840
bpy.context.scene.render.resolution_y=2160
bpy.context.scene.render.resolution_percentage=100
s=bpy.context.scene;s.render.use_persistent_data=True;s.cycles.samples=48;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.030
s.render.image_settings.compression=12;s.render.filepath='//render-native/frame_'
s.frame_set(1);s['native_master']='3840x2160';s['print_surface']='Runtime receipt is projected from selected evidence records.'
s['desktop_surface']='Procedural enterprise desktop with sharp responsive HTML controls in the website.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
