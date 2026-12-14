# Blender: Mixamo character FBX -> decimated LOD meshes with skin data for source/bake.py.
# D:/Blender/blender.exe -b --factory-startup -P tools/mix_export.py -- <in.fbx> <out_prefix> <target verts...>
# Writes <out_prefix>_<n>.npz: pos, nor (rest, glTF Y-up metres), col (texture colour), idx, wj (bone index x4), ww, bones, parent, head.
import bpy,bmesh,sys,re,numpy as np
def nm(s):return re.sub(r'mixamorig[0-9]*:','',s)
a=sys.argv[sys.argv.index('--')+1:];src,prefix=a[0],a[1];targets=[int(x) for x in a[2:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
if len(meshes)>1:bpy.ops.object.join()
me_obj=bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def g(v):return (v[0],v[2],-v[1])  # Blender Z-up -> glTF Y-up
M=arm.matrix_world
bones=[nm(b.name) for b in arm.data.bones]
parent=[bones.index(nm(b.parent.name)) if b.parent else -1 for b in arm.data.bones]
head=np.array([g(M@b.head_local) for b in arm.data.bones],np.float32)
# Texture images by material.
imgs={}
for i,slot in enumerate(me_obj.material_slots):
    m=slot.material;img=None
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image:img=n.image;break
    if img:imgs[i]=(img.size[0],img.size[1],np.array(img.pixels[:],np.float32).reshape(img.size[1],img.size[0],4))
print('materials',len(me_obj.material_slots),'images',list(imgs))
base_verts=len(me_obj.data.vertices)
for T in targets:
    o=me_obj.copy();o.data=me_obj.data.copy();bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    if T<base_verts:
        md=o.modifiers.new('dec','DECIMATE');md.ratio=T/base_verts;md.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier='dec')
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    me=o.data;me.calc_loop_triangles()
    MW=o.matrix_world;R3=MW.to_3x3()
    nv=len(me.vertices);pos=np.array([g(MW@v.co) for v in me.vertices],np.float32);nor=np.array([g((R3@v.normal).normalized()) for v in me.vertices],np.float32)
    col=np.zeros((nv,3),np.float32);cnt=np.zeros(nv)
    uvl=me.uv_layers.active.data if me.uv_layers.active else None
    idx=[]
    for t in me.loop_triangles:
        idx.extend(t.vertices)
        if uvl is None or t.material_index not in imgs:continue
        w,h,px=imgs[t.material_index]
        for li,vi in zip(t.loops,t.vertices):
            u,v=uvl[li].uv;x=min(w-1,max(0,int((u%1)*w)));y=min(h-1,max(0,int((v%1)*h)))
            col[vi]+=px[y,x,:3];cnt[vi]+=1
    col/=np.maximum(cnt,1)[:,None]
    names={vg.index:nm(vg.name) for vg in o.vertex_groups}
    wj=np.zeros((nv,4),np.int32);ww=np.zeros((nv,4),np.float32)
    for v in me.vertices:
        gs=sorted(((gr.weight,names[gr.group]) for gr in v.groups if names.get(gr.group) in bones),reverse=True)[:4]
        s=sum(x for x,_ in gs) or 1
        for k,(wt,nm) in enumerate(gs):wj[v.index,k]=bones.index(nm);ww[v.index,k]=wt/s
    np.savez(f'{prefix}_{T}.npz',pos=pos,nor=nor,col=col,idx=np.array(idx,np.int32),wj=wj,ww=ww,bones=np.array(bones),parent=np.array(parent),head=head)
    print('LOD',T,'verts',nv,'tris',len(idx)//3,'nocolour',int((cnt==0).sum()))
