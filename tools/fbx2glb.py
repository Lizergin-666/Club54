# Blender: convert every Mixamo FBX in a folder to GLB (armature + animation only).
# D:/Blender/blender.exe -b --factory-startup -P tools/fbx2glb.py -- <in_dir> <out_dir>
import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:];src,dst=a[0],a[1]
for fn in sorted(os.listdir(src)):
    if not fn.lower().endswith('.fbx'):continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(src,fn),automatic_bone_orientation=False)
    out=os.path.join(dst,fn[:-4]+'.glb')
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=True,export_skins=False,export_apply=False)
    print('OK',fn,len(bpy.data.actions))
