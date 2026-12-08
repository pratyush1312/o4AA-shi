"""Materials whose final words and controls belong to the interactive web page."""
import bpy


def clear_input(tree, socket):
    for link in list(socket.links):
        tree.links.remove(link)


def apply_revised_surfaces():
    stock = bpy.data.objects['Receipt • printed thermal stock'].data.materials[0]
    paper_tree = stock.node_tree
    paper_color = paper_tree.nodes.get('Principled BSDF').inputs['Base Color']
    clear_input(paper_tree, paper_color)
    paper_color.default_value = (.905, .885, .806, 1)

    # Use a real emissive desktop on the physical monitor. The live HTML app tabs
    # are projected onto this surface by the website in the over-the-shoulder shot.
    display = bpy.data.objects['Monitor • luminous working display'].data.materials[0]
    tree = display.node_tree
    emission = tree.nodes.get('Principled BSDF').inputs['Emission Color']
    if emission.links and emission.links[0].from_node.bl_idname == 'ShaderNodeValToRGB':
        return
    clear_input(tree, emission)

    coordinates = tree.nodes.new('ShaderNodeTexCoord')
    mapping = tree.nodes.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value = (.70, 1.04, 1)
    tree.links.new(coordinates.outputs['UV'], mapping.inputs['Vector'])

    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.55
    noise.inputs['Detail'].default_value = 1.1
    noise.inputs['Distortion'].default_value = .12
    tree.links.new(mapping.outputs['Vector'], noise.inputs['Vector'])

    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    palette = [
        (.18, (.040, .058, .077, 1)),
        (.34, (.060, .090, .121, 1)),
        (.43, (.16, .27, .32, 1)),
        (.49, (.25, .39, .43, 1)),
        (.52, (.60, .68, .65, 1)),
        (.54, (.78, .81, .73, 1)),
        (.56, (.45, .60, .60, 1)),
        (.64, (.18, .38, .40, 1)),
        (.84, (.043, .15, .19, 1)),
    ]
    first, last = ramp.color_ramp.elements
    first.position, first.color = palette[0]
    last.position, last.color = palette[-1]
    for position, color in palette[1:-1]:
        ramp.color_ramp.elements.new(position).color = color

    tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    tree.links.new(ramp.outputs['Color'], emission)
