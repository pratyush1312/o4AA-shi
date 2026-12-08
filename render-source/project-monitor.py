"""Bake projected display corners for the HTML workstation from the original camera and display mesh."""
import bpy,json,sys
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
model=bpy.data.objects['Monitor • luminous working display']
points={}
for frame in range(93,146):
    s.frame_set(frame)
    corners=[]
    for i in (3,2,1,0):
        v=world_to_camera_view(s,s.camera,model.matrix_world@model.data.vertices[i].co)
        corners.append([round(v.x,7),round(1-v.y,7)])
    points[frame]=corners
Path(sys.argv[-1]).write_text('export const monitorCorners='+json.dumps(points,separators=(',',':'))+';\n')
