"""0.34: material textures (ambientCG, CC0) -> textures.dat next to the game.
py -3 -I tools/bake_textures.py <folder with ambientCG *_Color.jpg subfolders>
Layout: int n, int size; per layer: float mean rgb (0..1), size*size*3 bytes (RGB, rows top-down)."""
import sys,struct,glob,numpy as np
from PIL import Image
from pathlib import Path
SRC=Path(sys.argv[1]);SIZE=512
LAYERS=['Wood066','Bricks090','Leather026','MetalPlates006','Concrete034','Fabric045']
out=open(Path(__file__).resolve().parents[1]/'textures.dat','wb');out.write(struct.pack('<ii',len(LAYERS),SIZE))
for name in LAYERS:
    f=glob.glob(str(SRC/name/'*Color*.jpg'))[0]
    a=np.asarray(Image.open(f).convert('RGB').resize((SIZE,SIZE),Image.LANCZOS),np.uint8)
    m=a.reshape(-1,3).mean(0)/255
    out.write(struct.pack('<3f',*m));out.write(a.tobytes());print(name,[round(v,3) for v in m])
out.close()
