# Far LOD crowd mesh (coarse clusters, ~5x fewer vertices) for all game frames.
# Usage (from the game folder): py -3 tools/bake_far.py <folder with Quaternius zips> <folder with Mixamo glb>
# Writes far.dat: per sex (male, female): int nv, int ni, uint16 idx[ni], int16 frames[FRAMES*nv*10].
import sys,os,subprocess,struct,re
from pathlib import Path
here=Path(__file__).resolve().parent;game=here.parent;src=Path(sys.argv[1]);mix=sys.argv[2]
CELL='.15'
code=(game/'source'/'bake.py').read_text('utf8')
code=code.replace("Path.home()/'Downloads'/","SRC/").replace("cell=.055","cell="+CELL)
code=code.replace("with open('club.dat','wb') as out:\n for low in (False,True):","with open('far_base.tmp','wb') as out:\n for low in (True,):")
code=re.sub(r"Path\('LICENSE-.*\n","",code)
exec(compile(code,'bake.py','exec'),{'SRC':src,'__name__':'bake'})
env=dict(os.environ,BAKE_CELL=CELL,BAKE_OUT='far_moves.tmp')
subprocess.run([sys.executable,str(here/'bake_moves.py'),str(src),mix],check=True,env=env)
b=open('far_base.tmp','rb').read();m=open('far_moves.tmp','rb').read();o=bytearray();pb=pm=0
for sex in range(len(os.environ.get('BAKE_SEX','01'))):
 nv,ni=struct.unpack_from('<ii',b,pb);pb+=8;idx=b[pb:pb+ni*2];pb+=ni*2
 base=b[pb:pb+236*nv*20];pb+=236*nv*20+236*15*12
 nv2,n=struct.unpack_from('<ii',m,pm);pm+=8;assert nv2==nv,(nv,nv2)
 extra=m[pm:pm+n*nv*20];pm+=n*nv*20+n*15*12
 o+=struct.pack('<ii',nv,ni)+idx+base+extra;print('far',sex,nv,ni,236+n)
open('far.dat','wb').write(o);os.remove('far_base.tmp');os.remove('far_moves.tmp')
