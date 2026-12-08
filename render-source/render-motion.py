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
paper=bpy.data.objects['Receipt • printed thermal stock'].data.materials[0]
nt=paper.node_tree;pin=nt.nodes.get('Principled BSDF').inputs['Base Color']
for link in list(pin.links):nt.links.remove(link)
pin.default_value=(.905,.885,.806,1)
# Procedural low-contrast enterprise desktop illumination. The interactive application
# names and controls live in the responsive DOM, not in an opaque fixed screenshot.
screen=bpy.data.objects['Monitor • luminous working display'].data.materials[0]
nt=screen.node_tree;emit=nt.nodes.get('Principled BSDF').inputs['Emission Color']
for link in list(emit.links):nt.links.remove(link)
coord=nt.nodes.new('ShaderNodeTexCoord')
mapping=nt.nodes.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(.70,1.04,1)
nt.links.new(coord.outputs['UV'],mapping.inputs['Vector'])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.55;noise.inputs['Detail'].default_value=1.1;noise.inputs['Distortion'].default_value=.12
nt.links.new(mapping.outputs['Vector'],noise.inputs['Vector'])
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
vals=[(.18,(.040,.058,.077,1)),(.34,(.060,.090,.121,1)),(.43,(.16,.27,.32,1)),(.49,(.25,.39,.43,1)),(.52,(.60,.68,.65,1)),(.54,(.78,.81,.73,1)),(.56,(.45,.60,.60,1)),(.64,(.18,.38,.40,1)),(.84,(.043,.15,.19,1))]
ramp.color_ramp.elements[0].position=vals[0][0];ramp.color_ramp.elements[0].color=vals[0][1]
ramp.color_ramp.elements[1].position=vals[-1][0];ramp.color_ramp.elements[1].color=vals[-1][1]
for pos,c in vals[1:-1]:
 e=ramp.color_ramp.elements.new(pos);e.color=c
nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],emit)
for frame in range(start,stop+1,step):
    stem=f'{frame:04}'
    final=out/(stem+'.png')
    if final.exists() or (out/(stem+'.done')).exists():continue
    s.frame_set(frame);s.render.filepath=str(out/(stem+'.part.png'))
    bpy.ops.render.render(write_still=True);os.replace(s.render.filepath,final)
