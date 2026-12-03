"""Editable scenes imported from the project's own original glTF sources."""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'public/last-light'
for name,files in [('wing-attachments',['wing-system']),('last-light-environments',['station-environment','medical-patient','original-shadow-creature'])]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for f in files:
  bpy.ops.import_scene.gltf(filepath=str(R/(f+'.glb')))
 bpy.ops.wm.save_as_mainfile(filepath=str(R/(name+'.blend')))
