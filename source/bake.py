from pathlib import Path
import zipfile,json,struct
a,b=[zipfile.ZipFile(Path.home()/'Downloads'/('Universal '+n+'[Standard].zip')) for n in ['Animation Library','Base Characters']]
def read(z,s):
 return z.read(next(n for n in z.namelist() if n.endswith(s)))
g=read(a,'UAL1_Standard.glb')
l=struct.unpack_from('<I',g,12)[0]
A=json.loads(g[20:20+l]);B=json.loads(read(b,'_Male_FullBody.gltf'))

import numpy as np
def acc(d,buf,i):
 e=d['accessors'][i];v=d['bufferViews'][e['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[e['type']]
 return np.frombuffer(buf,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[e['componentType']],e['count']*n,v.get('byteOffset',0)+e.get('byteOffset',0)).reshape(-1,n)
def part(name):
 base=next(n[:-5] for n in b.namelist() if n.endswith(name+'.gltf') and 'Origin' not in n)
 return json.loads(b.read(base+'.gltf')),b.read(base+'.bin')
ab=g[28+l:]

def mat(q,t):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),t[0]],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),t[1]],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y),t[2]],[0,0,0,1]],np.float32)
def pose(d,anim=None,time=0):
 channels={}
 if anim:
  for c in anim['channels']:
   tar=c['target'];path=tar['path'];name=A['nodes'][tar['node']]['name']
   if path!='rotation' and not (path=='translation' and name=='pelvis'):continue
   sm=anim['samplers'][c['sampler']];ts=acc(A,ab,sm['input'])[:,0];vs=acc(A,ab,sm['output'])
   j=min(len(ts)-1,np.searchsorted(ts,time));i=max(0,j-1);f=(time-ts[i])/max(1e-6,ts[j]-ts[i]) if j!=i else 0
   v=vs[i]*(1-f)+vs[j]*f*(-1 if path=='rotation' and vs[i]@vs[j]<0 else 1)
   if path=='translation':v=v-np.array(A['nodes'][tar['node']]['translation'])
   channels[name,path]=v
 out={}
 def rec(i,parent):
  node=d['nodes'][i];n=node['name'];q=channels.get((n,'rotation'),node.get('rotation',[0,0,0,1]));t=np.array(node.get('translation',[0,0,0]))+channels.get((n,'translation'),0)
  out[n]=parent@mat(q,t)
  for child in node.get('children',[]):rec(child,out[n])
 for i in d['scenes'][0]['nodes']:rec(i,np.eye(4,dtype='f'))
 return out
def model(female,low):
 d,buf=part('Superhero_'+('Female' if female else 'Male')+'_FullBody')
 bind=pose(d);joints=list(bind);inv=np.linalg.inv(np.stack(list(bind.values())))
 vs=[];idx=[];off=0
 for doc,raw in [(d,buf),part('Hair_Buns' if female else 'Hair_SimpleParted')]:
  ids=np.array([joints.index(doc['nodes'][i]['name']) if doc is d else joints.index('Head') for i in doc['skins'][0]['joints']])
  for m,mesh in enumerate(doc['meshes']):
   for pr in mesh['primitives']:
    get=lambda k:acc(doc,raw,pr['attributes'][k])
    p=get('POSITION');n=get('NORMAL');w=get('WEIGHTS_0').astype('f');w/=np.maximum(w.sum(1,keepdims=True),.0001);j=ids[get('JOINTS_0')]
    x,y,z=p.T;x=abs(x);y=y*(1.025 if female else 1)
    # Palette IDs for fitted stage costumes
    tag=np.select([y>1.527,x>.733,(y<.17), (abs(y-.99)<.035)&(x<.28), (y<1.02), x>.45, (abs(y-1.23-abs(x)*.8)<.034)&(x<.26), (y>1.46)&(x<.14)],[1,1,4,5,2,1,5,2],default=3)
    if doc is not d:tag[:]=6
    elif m<2:tag[:]=2 if m==0 else 5
    idx.append(acc(doc,raw,pr['indices']).ravel()+off);off+=len(p)
    vs.append((p,n,w,j,tag))
 p,n,w,j,tag=[np.concatenate(x) for x in zip(*vs)]
 if low:
  # Cluster the same rest mesh, preserving seams between limbs.
  cell=.055
  key=np.column_stack((np.rint(p/cell),np.where(tag==6,1,0),np.sign(p[:,0])*(p[:,1]<.97)))
  _,remap=np.unique(key,axis=0,return_inverse=True);remap=remap.ravel()
  tri=remap[np.concatenate(idx)].reshape(-1,3)
  tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
  idx=[tri.flatten()]
  def avg(x):
   return np.stack([np.bincount(remap,weights=c)/np.bincount(remap) for c in x.T],1).astype('f')
  ref=np.unique(remap,return_index=True)[1]
  p=avg(p);n=avg(n);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.001)
  j=j[ref];w=w[ref];tag=tag[ref]
  print('LOD',len(p),len(tri))
 ids=np.concatenate(idx).astype('<u2')
 out.write(struct.pack('<ii',len(p),len(ids)));out.write(ids.tobytes())
 anchor=[]
 for clip,count in [('Idle_Loop',60),('Dance_Loop',30),('Jog_Fwd_Loop',28),('Sprint_Loop',20),('A_TPose',1),('Pistol_Aim_Neutral',1),('Jog_Fwd_Loop',28),('Crouch_Fwd_Loop',32),('Roll',36)]:
  an=next(x for x in A['animations'] if x['name']==clip)
  for frame in range(count):
   pm=pose(d,an,frame/count*A['accessors'][an['samplers'][0]['input']]['max'][0])
   if clip=='A_TPose':pm=bind
   if 140<=len(anchor)<168:
    upper=pose(d,next(x for x in A['animations'] if x['name']=='Pistol_Aim_Neutral'),0)
    for k in pm:
     if not any(t in k for t in ('thigh','calf','foot','ball','pelvis','root')):pm[k]=upper[k].copy();pm[k][:3,3]+=pm['pelvis'][:3,3]-upper['pelvis'][:3,3]
   tr=(np.stack(list(pm.values()))@inv)[:,:3,:]
   mix=np.einsum('ij,ijkl->ikl',w,tr[j])
   pts=np.einsum('ijk,ik->ij',mix[:,:,:3],p)+mix[:,:,3]
   norm=np.einsum('ijk,ik->ij',mix[:,:,:3],n)
   if frame==0:print(female,clip,pts.min(0).round(2),pts.max(0).round(2))
   if clip=='Roll':
    # Keep the travelling root centred. The simulation supplies horizontal motion.
    shift=pm['pelvis'][2,3]
    pts[:,2]-=shift
   floor=pts[:,1].min() if clip!='A_TPose' else 0
   pts[:,1]-=floor
   def pt(k,offset=[0,0,0]):
    v=pm[k][:3,3]+tr[joints.index(k),:,:3]@np.array(offset)
    return [v[2]-(shift if clip=="Roll" else 0),-v[0],v[1]-floor]
   q=[pt('pelvis'),pt('neck_01'),pt('Head',[0,.104,.015])]
   for key in ['upperarm','lowerarm','hand','thigh','calf','foot']:
    for side in ['l','r']:q.append(pt(key+'_'+side))
   anchor.append(q)
   data=np.column_stack((pts[:,[2,0,1]]*[1,-1,1],norm[:,[2,0,1]]*[1,-1,1],tag/10,p))
   out.write(np.rint(data*10000).astype('<i2').tobytes())
 out.write(np.array(anchor,dtype='<f4').tobytes())
with open('club.dat','wb') as out:
 for low in (False,True):
  for f in (0,1):model(f,low)
Path('LICENSE-Characters.txt').write_bytes(read(b,'License_Standard.txt'))
Path('LICENSE-Animations.txt').write_bytes(read(a,'License.txt'))

