"""Isolated editable extension of the approved workplace, after original frame 240.
No bulk render. Later room staging requires visual approval/QA before use in the web draft.
"""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;s.frame_set(240)
col=bpy.data.collections.new('V3 | adjoining room staging');s.collection.children.link(col)
def mat(name,color,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.32;return m
wood=next((m for m in bpy.data.materials if 'quarter-sawn' in m.name),None)
frame=mat('V3 | charcoal metal',(.04,.05,.06),.7);paperMat=mat('V3 | carrier enamel',(.74,.79,.83),.18)
neutral=mat('V3 | wall display',(.02,.035,.05));trim=mat('V3 | warm stone',(.55,.52,.46))
def move_to_col(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o)
def box(name,loc,dims,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material);be=o.modifiers.new('Rounded manufactured edges','BEVEL');be.width=.015;be.segments=3;move_to_col(o);return o
def keyed(o,path,keys):
 old=[]
 if o.animation_data and o.animation_data.action:
  for c in o.animation_data.action.fcurves:
   if c.data_path==path:
    for k in c.keyframe_points:
     if k.co.x<=240:old.append((c.array_index,k.co.copy(),k.handle_left.copy(),k.handle_right.copy()))
 for f,v in keys:setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
 for c in o.animation_data.action.fcurves:
  if c.data_path==path:
   for k in c.keyframe_points:
    if k.co.x>240:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 for idx,co,left,right in old:
  c=next(c for c in o.animation_data.action.fcurves if c.data_path==path and c.array_index==idx)
  k=next(k for k in c.keyframe_points if abs(k.co.x-co.x)<.01)
  k.handle_left_type=k.handle_right_type='FREE';k.co=co;k.handle_left=left;k.handle_right=right
# Same interior, using available floor east of workstation. Doorway occupies the south edge.
box('Meeting room | stone plinth',(6.5,12.1,.035),(6.0,6.0,.07),trim)
box('Meeting room | oak north wall',(6.5,15.05,1.9),(5.9,.13,3.8),wood or trim)
for i in range(48):box('Meeting room | acoustic oak slat',(3.6+i*.123,14.96,1.9),(.06,.08,3.8),wood or trim)
for x in [3.55,9.45]:box('Meeting room | doorway post',(x,9.1,1.9),(.08,.10,3.8),frame)
box('Meeting room | lintel',(6.5,9.1,3.78),(6,.12,.10),frame)
box('ISPM | display frame',(6.5,14.77,2.1),(3.4,.10,1.93),frame)
box('ISPM | projected live surface',(6.5,14.70,2.1),(3.26,.014,1.80),neutral)
box('Meeting room | console',(6.5,13.6,.76),(3,.8,.06),wood or trim)
for x in [5.1,7.9]:box('Meeting room | console foot',(x,13.6,.38),(.04,.65,.76),frame)
# A gradual service ramp from the original desk, 3.0m run for 0.77m drop.
ramp=box('Spy | removable service ramp',(2.96,7.04,.385),(3.10,.38,.028),frame);ramp.rotation_euler.y=math.atan2(.77,3)
for side in [-1,1]:
 rail=box('Spy | ramp guide',(2.96,7.04+side*.19,.42),(3.10,.025,.06),paperMat);rail.rotation_euler.y=math.atan2(.77,3)
spy=bpy.data.objects['Okta Spy | mobile discovery instrument']
route=[(240,tuple(spy.location)),(250,tuple(spy.location)),(275,(-.69,7.0,.767)),(300,(-.69,7.0,.767)),(335,(1.46,7.04,.767)),(395,(4.46,7.04,.04)),(430,(4.46,9.5,.04)),(475,(6.3,12.7,.04))]
keyed(spy,'location',route)
# Small rear paper carrier added to the same robot; no new mascot.
carrier=box('Spy | removable paper carrier',(0,0,0),(.205,.03,.04),paperMat);carrier.parent=spy;carrier.location=(0,.075,.11)
stock=bpy.data.objects['Receipt • printed thermal stock']
keyed(stock,'location',[(240,(0,0,0)),(275,(0,0,0)),(300,(0,.15,.08))]+[(f,(p[0]+.69,p[1]-7+.15,p[2]-.767+.08)) for f,p in route if f>300])
for o in bpy.data.objects:
 if o.name.startswith('Spy | drive axle'):
  initial=tuple(o.rotation_euler);keyed(o,'rotation_euler',[(240,initial),(300,initial),(475,(initial[0],initial[1]-245,initial[2]))])
# Second printer reuses every original manufactured component and paper mesh.
originals=[o for o in list(s.objects) if o.name.startswith(('Printer •','Platen •','Front panel •','Receipt •'))]
cloneMap={}
for o in originals:
 c=o.copy();c.data=o.data.copy() if o.data else None;c.name='Registration | '+o.name;col.objects.link(c);cloneMap[o]=c
 if c.animation_data:c.animation_data.action=c.animation_data.action.copy()
 if c.data and hasattr(c.data,'shape_keys') and c.data.shape_keys and c.data.shape_keys.animation_data:
  c.data.shape_keys.animation_data.action=c.data.shape_keys.animation_data.action.copy()
for o,c in cloneMap.items():
 if o.parent in cloneMap:c.parent=cloneMap[o.parent]
 else:c.parent=None;c.location=Vector(o.location)+Vector((7.5,6.5,0))
 for owner in [c,getattr(c.data,'shape_keys',None)]:
  if owner and owner.animation_data and owner.animation_data.action:
   for fc in owner.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.co.x+=370;k.handle_left.x+=370;k.handle_right.x+=370
# Continue camera rail through the physical ramp and doorway, keeping original keys intact.
cam=s.camera;aim=bpy.data.objects['Opening · camera eyeline']
keyed(cam,'location',[(240,tuple(cam.location)),(300,(-1.5,5.7,1.45)),(335,(1,5.4,1.3)),(395,(4.1,5.8,.95)),(430,(4.2,8.1,1.3)),(475,(5.6,10.7,1.65)),(530,(6.5,11.6,1.75)),(570,(6.6,12.4,1.15)),(610,(6.5,12.6,1.2))])
keyed(aim,'location',[(240,tuple(aim.location)),(300,(-.69,7.0,1.03)),(335,(1.46,7.04,1.0)),(395,(4.46,7.04,.32)),(430,(4.46,9.5,.4)),(475,(6.5,14.7,2.1)),(530,(6.5,14.7,2.1)),(570,(6.81,13.45,1.06)),(610,(6.81,13.45,1.16))])
# Stage additions are invisible during the preserved opening.
for o in col.objects:
 for f,hide in [(1,True),(240,True),(241,False)]:o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
s.frame_end=610;s['v3_staging_status']='UNRENDERED: admin entrance and gateway props pending; compare first 240 frame curves before release'
s.frame_set(1);bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
out=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('Saved isolated adjoining-room staging. Not visually approved or deployed.')
