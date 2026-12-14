# Bake weapon models (CC0: Quaternius Ultimate Gun Pack, Kenney Blaster Kit) into weapons.dat.
# D:/Blender/blender.exe -b --factory-startup -P tools/bake_weapons.py -- <quaternius FBX dir> <kenney GLB dir> <out weapons.dat>
# Per weapon: int parts; per part: float rgb[3], int ntri, ntri*3*(pos3,nor3) floats.
# Model space: barrel along +X (muzzle at x=1), length 1, z up, rear end at x=0, z=0 at the bbox centre.
import bpy,bmesh,sys,os,struct,mathutils
a=sys.argv[sys.argv.index('--')+1:];Q,K,OUT=a
PICK=[('q','Pistol_1.fbx'),('q','AssaultRifle_3.fbx'),('q','Shotgun_ShortStock.fbx'),('k','blaster-l.glb'),('k','blaster-g.glb'),('k','blaster-m.glb')]
def colour_of(mat,uv,img_cache):
    if not mat or not mat.use_nodes:return (0.5,0.5,0.5)
    bsdf=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bsdf:return (0.5,0.5,0.5)
    inp=bsdf.inputs['Base Color']
    if inp.is_linked and inp.links[0].from_node.type=='TEX_IMAGE' and uv is not None:
        img=inp.links[0].from_node.image
        if img.name not in img_cache:img_cache[img.name]=(img.size[0],img.size[1],list(img.pixels))
        w,h,px=img_cache[img.name];x=min(w-1,max(0,int((uv.x%1)*w)));y=min(h-1,max(0,int((uv.y%1)*h)));i=(y*w+x)*4
        return tuple(px[i:i+3])
    return tuple(inp.default_value[:3])
out=open(OUT,'wb');out.write(struct.pack('<i',len(PICK)))
for src,fn in PICK:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=os.path.join(Q if src=='q' else K,fn)
    if src=='q':bpy.ops.import_scene.fbx(filepath=path)
    else:bpy.ops.import_scene.gltf(filepath=path)
    tris=[];cache={}
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);uvl=bm.loops.layers.uv.active
        M=o.matrix_world
        for f in bm.faces:
            ps=[M@v.co for v in f.verts]
            uv=None
            if uvl:uv=sum((l[uvl].uv for l in f.loops),mathutils.Vector((0,0)))/3
            mat=o.material_slots[f.material_index].material if o.material_slots else None
            tris.append((ps,colour_of(mat,uv,cache)))
        bm.free()
    pts=[p for t in tris for p in t[0]]
    mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]);mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    ext=mx-mn;L=max(range(3),key=lambda i:ext[i])
    up=2 if L!=2 else 1;side=3-L-up
    c=(mn+mx)/2;length=ext[L]
    # Quaternius muzzles point to -X, Kenney blasters to +Y (checked on rendered side views).
    sgn=-1 if src=='q' else 1
    def tf(p):
        x=(sgn*(p[L]-c[L]))/length+.5;y=(p[side]-c[side])/length;z=(p[up]-c[up])/length
        return mathutils.Vector((x,y*sgn,z))
    parts={}
    for ps,col in tris:
        q=[tf(p) for p in ps];n=(q[1]-q[0]).cross(q[2]-q[0])
        if n.length<1e-12:continue
        n.normalize();key=tuple(round(v*12)/12 for v in col)
        parts.setdefault(key,[]).append((q,n))
    out.write(struct.pack('<i',len(parts)))
    for col,ts in parts.items():
        lin=[max(0,v)*(1.6 if src=="q" else 1.) for v in col]  # Quaternius greys are very dark in linear space
        out.write(struct.pack('<3fi',*lin,len(ts)))
        for q,n in ts:
            for v in q:out.write(struct.pack('<6f',v.x,v.y,v.z,n.x,n.y,n.z))
    print('WEAPON',fn,'tris',len(tris),'parts',len(parts),'height/len',round(ext[up]/length,3))
out.close()
