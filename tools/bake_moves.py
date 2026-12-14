# Extra game animations (low LOD guests only) from Quaternius Universal Animation Library 2 (CC0).
# Same rig as library 1, so no retargeting. Writes moves.dat next to the game:
#   per low model (male, female): int nv, int frames, frames*nv*10 int16, frames*15*3 float anchors.
# Usage: py -3 tools/bake_moves.py <folder with the Quaternius zips>   (run from the game folder)
import sys,re
from pathlib import Path
SRC=Path(sys.argv[1] if len(sys.argv)>1 else '.')
CLIPS=[('ClimbUp_1m',36),('Slide_Loop',16)]
code=Path(__file__).resolve().parents[1].joinpath('source','bake.py').read_text('utf8')
code=code.replace("Path.home()/'Downloads'/('Universal '+n+'[Standard].zip')","SRC/('Universal '+n+'[Standard].zip')")
code=code.replace("['Animation Library','Base Characters']","['Animation Library 2','Base Characters']")
code=code.replace("read(a,'UAL1_Standard.glb')","a.read('Universal Animation Library 2[Standard]/Unreal-Godot/UAL2_Standard.glb')")
code=re.sub(r"for clip,count in \[.*?\]:","for clip,count in CLIPS:",code)
code=code.replace("if 140<=len(anchor)<168:","if False:")
code=code.replace("if clip=='Roll':","if clip in ('Roll','ClimbUp_1m','Slide_Loop'):")
code=code.replace('(shift if clip=="Roll" else 0)','(shift if clip in ("Roll","ClimbUp_1m","Slide_Loop") else 0)')
code=code.replace("out.write(struct.pack('<ii',len(p),len(ids)));out.write(ids.tobytes())","out.write(struct.pack('<ii',len(p),sum(c for _,c in CLIPS)))")
head,_=code.split("with open('club.dat','wb') as out:")
exec(compile(head,'bake.py','exec'))
with open('moves.dat','wb') as out:
 for f in (0,1):model(f,True)
print('moves.dat written')
