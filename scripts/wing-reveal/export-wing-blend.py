"""Import the project's own glTF Wing mechanism and baked clips into editable Blender."""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(R/'public/wing-reveal/wing-system.glb'))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'public/wing-reveal/wing-attachments.blend'))
