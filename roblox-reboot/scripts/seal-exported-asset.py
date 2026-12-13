"""Resume the completed derived asset; cap hidden tube/bill ends for import."""
from pathlib import Path
import bpy,runpy
P=Path(__file__).resolve().parents[1];A=P/'assets'
seal=runpy.run_path(str(P/'scripts/mesh-safety.py'))['seal_for_import']
bpy.ops.wm.open_mainfile(filepath=str(A/'Wangdoo-Scout-editable.blend'))
count=0;bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
 if o.type=='MESH':count+=seal(o);o.select_set(True)
 elif o.type=='ARMATURE':o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(A/'Wangdoo-Scout-Rig.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},global_scale=1.,apply_unit_scale=False,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,colors_type='NONE')
bpy.ops.export_scene.gltf(filepath=str(A/'Wangdoo-Scout-Rig.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_yup=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(A/'Wangdoo-Scout-editable.blend'),compress=True)
print('SEALED_DERIVED_BOUNDARY_EDGES',count)
