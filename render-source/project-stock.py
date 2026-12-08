"""Project the rigged Work paper into camera space so browser ink can ride its surface."""
import json,sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene; obj=bpy.data.objects['Receipt • printed thermal stock']
values={}
for frame in range(185,241):
    s.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get();paper=obj.evaluated_get(dg)
    mesh=paper.data
    def sample(v,ix):
        k=min(121,int(v*122));part=v*122-k
        a=mesh.vertices[k*21+ix].co; b=mesh.vertices[(k+1)*21+ix].co
        w=paper.matrix_world @ a.lerp(b,part)
        p=world_to_camera_view(s,s.camera,w)
        return [round(p.x,6),round(1-p.y,6),round(w.z,6)]
    def clipped():
        # Platen is centred at z=.979 with a 9 mm radius. The print head
        # occludes its own lower stock and the leading edge emerges above it.
        lo=0;hi=1
        for n in range(13):
            mid=(lo+hi)/2
            if sample(mid,10)[2]>.9868:lo=mid
            else:hi=mid
        return lo
    visible=clipped();vs=[i/32 for i in range(33) if i/32<visible]
    if visible>.0003:vs.append(visible)
    rows=[]
    for v in vs:
        coords=[round(v,6)]
        for ix in (0,10,20):
            x,y,_=sample(v,ix);coords.extend([x,y])
        rows.append(coords)
    values[frame]=rows
out.write_text("export const projectedStock="+json.dumps(values,separators=(',',':'))+";\n")
