"""Re-render only the monitor/paper regions of the high-sample master scenes with revised materials."""
import bpy,sys,runpy,json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
source=Path(__file__).resolve().parent
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True,parents=True)
sys.argv=[sys.argv[0],'--',str(out),'2','1','1','16']
runpy.run_path(str(source/'render-motion.py'))
s=bpy.context.scene;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.1
for frame,name,targets in [(95,'workspace',['Monitor • luminous working display']),(201,'printer',['Monitor • luminous working display','Receipt • printed thermal stock']),(168,'spy',['Monitor • luminous working display']),(48,'threshold',['Monitor • luminous working display'])]:
    s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
    rects=[]
    for k,n in enumerate(targets):
        obj=bpy.data.objects[n].evaluated_get(dg)
        points=[world_to_camera_view(s,s.camera,obj.matrix_world@v.co) for v in obj.data.vertices]
        points=[p for p in points if p.z>0]
        if not points:continue
        xmin=max(0,int(min(p.x for p in points)*3840)-18);xmax=min(3840,int(max(p.x for p in points)*3840)+19)
        ymin=max(0,int(min(p.y for p in points)*2160)-18);ymax=min(2160,int(max(p.y for p in points)*2160)+19)
        if xmax-xmin<2 or ymax-ymin<2:continue
        s.render.use_border=True;s.render.use_crop_to_border=False
        s.render.border_min_x=xmin/3840;s.render.border_max_x=xmax/3840
        s.render.border_min_y=ymin/2160;s.render.border_max_y=ymax/2160
        f=out/(name+str(k)+'.png')
        s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
        # Retain a slight inset against Blender's half-open sample bounds.
        rects.append([str(f.name),[min(xmax,xmin+2),2160-ymax+2,xmax-2,2160-ymin-2]])
    (out/(name+'.json')).write_text(json.dumps(rects))
