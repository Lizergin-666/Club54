# Retarget Mixamo GLB animations (from tools/fbx2glb.py) onto the Quaternius UAL rig.
# Method: per mapped bone, world rotation delta from the source rest pose, applied to a target
# rest pose whose limb directions are matched to the source rest (T-pose vs A-pose safe).
import json,struct,numpy as np
MAP={'Hips':'pelvis','Spine':'spine_01','Spine1':'spine_02','Spine2':'spine_03','Neck':'neck_01','Head':'Head'}
for s,t in (('Left','l'),('Right','r')):
    MAP.update({s+'Shoulder':'clavicle_'+t,s+'Arm':'upperarm_'+t,s+'ForeArm':'lowerarm_'+t,s+'Hand':'hand_'+t,
                s+'UpLeg':'thigh_'+t,s+'Leg':'calf_'+t,s+'Foot':'foot_'+t,s+'ToeBase':'ball_'+t})
CHILD={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head'}
for s in ('Left','Right'):
    CHILD.update({s+'Shoulder':s+'Arm',s+'Arm':s+'ForeArm',s+'ForeArm':s+'Hand',s+'UpLeg':s+'Leg',s+'Leg':s+'Foot',s+'Foot':s+'ToeBase'})

def q2m(q):
    x,y,z,w=np.asarray(q,float)/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def m2q(m):
    t=np.trace(m)
    if t>0:s=np.sqrt(t+1)*2;return np.array([(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,.25*s])
    i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3
    s=np.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=np.zeros(4);q[i]=.25*s;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s;return q
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=float(a@b)
    if c<-.9999:return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)

class Source:
    def __init__(s,path):
        g=open(path,'rb').read();l=struct.unpack_from('<I',g,12)[0]
        s.d=json.loads(g[20:20+l]);s.buf=g[28+l:];s.an=s.d['animations'][0]
        s.parent={c:i for i,n in enumerate(s.d['nodes']) for c in n.get('children',[])}
        s.idx={n['name'].replace('mixamorig:',''):i for i,n in enumerate(s.d['nodes'])}
        s.ch={}
        for c in s.an['channels']:
            sm=s.an['samplers'][c['sampler']];s.ch[c['target']['node'],c['target']['path']]=(s.acc(sm['input'])[:,0],s.acc(sm['output']))
        s.length=float(s.acc(s.an['samplers'][0]['input']).max())
    def acc(s,i):
        e=s.d['accessors'][i];v=s.d['bufferViews'][e['bufferView']];n={'SCALAR':1,'VEC3':3,'VEC4':4}[e['type']]
        return np.frombuffer(s.buf,'<f4',e['count']*n,v.get('byteOffset',0)+e.get('byteOffset',0)).reshape(-1,n)
    def local(s,i,path,t):
        n=s.d['nodes'][i];d={'rotation':[0,0,0,1],'translation':[0,0,0],'scale':[1,1,1]}[path]
        if t is None or (i,path) not in s.ch:return np.array(n.get(path,d),float)
        ts,vs=s.ch[i,path];j=min(len(ts)-1,np.searchsorted(ts,t));k=max(0,j-1);f=(t-ts[k])/max(1e-6,ts[j]-ts[k]) if j!=k else 0
        a,b=vs[k].astype(float),vs[j].astype(float)
        if path=='rotation' and a@b<0:b=-b
        v=a*(1-f)+b*f;return v/np.linalg.norm(v) if path=='rotation' else v
    def world(s,i,t):
        M=np.eye(4);M[:3,:3]=q2m(s.local(i,'rotation',t))*s.local(i,'scale',t);M[:3,3]=s.local(i,'translation',t)
        return world_cache(s,i,t,M)
def world_cache(s,i,t,M):
    p=s.parent.get(i);return M if p is None else s.world(p,t)@M

def retarget(src,target_bind,time):
    """target_bind: name->4x4 world matrix of the target rig in bind pose (bake.pose(d)).
    Returns name->local quaternion for mapped target bones and the pelvis world offset."""
    rot0={b:src.world(src.idx[b],None)[:3,:3] for b in MAP};pos0={b:src.world(src.idx[b],None)[:3,3] for b in MAP}
    rot={b:src.world(src.idx[b],time)[:3,:3] for b in MAP};hip=src.world(src.idx['Hips'],time)[:3,3]
    # Orthonormalise (scale from the armature node).
    on=lambda m:np.linalg.svd(m)[0]@np.linalg.svd(m)[2]
    rot0={b:on(m) for b,m in rot0.items()};rot={b:on(m) for b,m in rot.items()}
    T0={MAP[b]:target_bind[MAP[b]][:3,:3] for b in MAP};tpos={MAP[b]:target_bind[MAP[b]][:3,3] for b in MAP}
    # Match target rest limb directions to the source rest.
    for b,c in CHILD.items():
        ds=pos0[c]-pos0[b];dt=tpos[MAP[c]]-tpos[MAP[b]]
        T0[MAP[b]]=align(dt,ds)@T0[MAP[b]]
    G={MAP[b]:rot[b]@rot0[b].T@T0[MAP[b]] for b in MAP}
    scale=(tpos['pelvis'][1])/max(1e-6,pos0['Hips'][1])
    return G,(hip-pos0['Hips'])*scale
