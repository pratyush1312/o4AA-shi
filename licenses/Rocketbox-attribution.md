# Opening actors

`actors.blend` contains the editable **Absolute Trust | actors** collection, the seated employee and ergonomic chair, and the original optical scanner. Use **File > Append > Collection** in Blender, or call `build()` in the adjacent `characters.py` file. The armature and scanner transform tracks are editable in the Action Editor. The five texture maps are packed inside the blend file.

The employee is a modified Microsoft Rocketbox Male_Adult_04 mesh. The 80-bone rig is posed and animated for the opening, including independent finger taps and a head turn. The chair, wheeled instrument, enclosure, optical head, detailed focus cell and animation were authored for this project. The instrument is a fictional visual metaphor.

## Source and rights

- Microsoft Rocketbox, Male_Adult_04. https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_04. Copyright 2020 Microsoft. The complete MIT license accompanies this file.
- GLB conversion by Tanmay and contributors. https://github.com/927tanmay/react-ai-voice-avatar/tree/main/assets/avatars. The original converted file is included as `aarav.glb`, with its conversion license and original source note.
- To rebuild from the included mesh, move the cached `actors.blend` aside, then call `build()` in Blender 4.3+. This generates the collection in the open scene.
