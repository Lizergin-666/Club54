# Extra game animations (low LOD guests only) from Quaternius Universal Animation Library 2 (CC0).
# Same rig as library 1, so no retargeting. Writes moves.dat next to the game:
#   per low model (male, female): int nv, int frames, frames*nv*10 int16, frames*15*3 float anchors.
# Usage: py -3 tools/bake_moves.py <folder with the Quaternius zips>   (run from the game folder)
import sys,re
from pathlib import Path
SRC=Path(sys.argv[1] if len(sys.argv)>1 else '.')
CLIPS=[('ClimbUp_1m',36),('Slide_Loop',16)]
# Mixamo clips (retargeted, see tools/retarget.py): name -> (glb file, frames)
MIXDIR=Path(sys.argv[2]) if len(sys.argv)>2 else None
MIX={}
TRIM={'mx:climb_slope':(.32,1.)}  # skip the standing start, keep the climbing cycle
if MIXDIR:
 sys.path.insert(0,str(Path(__file__).parent));import retarget as RT
 CLIPS=[('mx:climb_slope',36),('Slide_Loop',16)]
 MIX={'mx:climb_slope':RT.Source(str(MIXDIR/'climb_slope.glb'))}
code=Path(__file__).resolve().parents[1].joinpath('source','bake.py').read_text('utf8')
code=code.replace("Path.home()/'Downloads'/('Universal '+n+'[Standard].zip')","SRC/('Universal '+n+'[Standard].zip')")
code=code.replace("['Animation Library','Base Characters']","['Animation Library 2','Base Characters']")
code=code.replace("read(a,'UAL1_Standard.glb')","a.read('Universal Animation Library 2[Standard]/Unreal-Godot/UAL2_Standard.glb')")
code=re.sub(r"for clip,count in \[.*?\]:","for clip,count in CLIPS:",code)
code=code.replace("if 140<=len(anchor)<168:","if False:")
code=code.replace("an=next(x for x in A['animations'] if x['name']==clip)","an=MIX.get(clip) or next(x for x in A['animations'] if x['name']==clip)")
code=code.replace("pm=pose(d,an,frame/count*A['accessors'][an['samplers'][0]['input']]['max'][0])","pm=pose_mix(d,an,an.length*(TRIM.get(clip,(0,1))[0]+frame/count*(TRIM.get(clip,(0,1))[1]-TRIM.get(clip,(0,1))[0]))) if clip in MIX else pose(d,an,frame/count*A['accessors'][an['samplers'][0]['input']]['max'][0])")
code=code.replace("if clip=='Roll':","if clip in ('Roll','ClimbUp_1m','Slide_Loop','mx:climb_slope'):")
code=code.replace('(shift if clip=="Roll" else 0)','(shift if clip in ("Roll","ClimbUp_1m","Slide_Loop","mx:climb_slope") else 0)')
code=code.replace("out.write(struct.pack('<ii',len(p),len(ids)));out.write(ids.tobytes())","out.write(struct.pack('<ii',len(p),sum(c for _,c in CLIPS)))")
head,_=code.split("with open('club.dat','wb') as out:")
exec(compile(head,'bake.py','exec'))
def pose_mix(d,src,time):
 bind=pose(d);G,off=RT.retarget(src,bind,time);out={}
 def rec(i,P):
  node=d['nodes'][i];n=node['name'];L=mat(np.array(node.get('rotation',[0,0,0,1])),np.array(node.get('translation',[0,0,0])))
  W=P@L
  if n in G:W=W.copy();W[:3,:3]=G[n]
  if n=='pelvis':W[:3,3]=bind['pelvis'][:3,3]+off
  out[n]=W.astype(np.float32)
  for c in node.get('children',[]):rec(c,W)
 for i in d['scenes'][0]['nodes']:rec(i,np.eye(4,dtype='f'))
 return out
with open('moves.dat','wb') as out:
 for f in (0,1):model(f,True)
print('moves.dat written')
