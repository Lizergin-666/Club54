"""0.37: procedural flipbooks (own work, no third-party assets). py -3 tools/make_fx37.py
assets/fx/Fireball_8x8.tga  64 frames: volumetric fireball (ray-marched fbm), white core -> orange -> dark smoke.
assets/fx/Smoke_8x8.tga     64 frames: lit smoke puff growing and thinning.
assets/fx/Flame_8x8.tga     64 frames: looping tongue of flame for napalm and burning guests.
All premultiplied alpha (blend ONE, ONE_MINUS_SRC_ALPHA)."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'assets'/'fx';R=128;G=8
rng=np.random.default_rng(37)
vol=gaussian_filter(rng.random((48,48,48)),1.6,mode='wrap');vol=(vol-vol.min())/(vol.max()-vol.min())
def noise(p,scale):
    c=(p*scale).reshape(3,-1)
    return map_coordinates(vol,c,order=1,mode='grid-wrap').reshape(p.shape[1:])
def fbm(p,base=6.,oct=4):
    s,a,t=0.,.5,0.
    for i in range(oct):s=s+a*noise(p+i*7.3,base*2**i);t+=a;a*=.5
    return np.clip((s/t-.5)*4.2+.5,0,1)  # stretch the smoothed lattice to full contrast
def blackbody(T):
    T=np.clip(T,0,1.2)[...,None]
    c1=np.array([.06,.02,.015]);c2=np.array([.75,.12,.02]);c3=np.array([1.,.55,.12]);c4=np.array([1.,.95,.75])
    return np.where(T<.33,c1+(c2-c1)*T/.33,np.where(T<.66,c2+(c3-c2)*(T-.33)/.33,c3+(c4-c3)*np.clip((T-.66)/.4,0,1.5)))
def sheet(frames,name,round_=True):
    img=np.zeros((G*R,G*R,4),np.float32)
    # Soft edge: no frame may touch its cell border (rotated sprites would show hard cuts).
    edge=np.clip((1-np.maximum(abs(X),abs(Y)))/.12,0,1)
    if round_:edge=edge*np.clip((1.-np.sqrt(X**2+Y**2))/.3,0,1)
    for i,f in enumerate(frames):
        y,x=divmod(i,G);img[y*R:(y+1)*R,x*R:(x+1)*R]=f*edge[...,None]
    img=np.clip(img,0,1)
    a=(img[::-1]*254.9+.5).astype(np.uint8)  # TGA bottom-up
    hdr=bytes([0,0,2,0,0,0,0,0,0,0,0,0])+(G*R).to_bytes(2,'little')*2+bytes([32,8])
    (OUT/name).write_bytes(hdr+a[...,[2,1,0,3]].tobytes());print(name)
u=(np.arange(R)+.5)/R*2-1;Y,X=np.meshgrid(-u,u,indexing='ij')
ZS=np.linspace(-1,1,56);dz=ZS[1]-ZS[0]
def fireball(t):
    rad=.28+.42*(1-(1-t)**2.2);heat=max(0,1-t*1.35)**1.3
    acc=np.zeros((R,R,3));tr=np.ones((R,R))
    for z in ZS:
        p=np.stack([X*1.,Y+0*X,z+0*X])+np.array([0,-t*.45,0])[:,None,None]
        d=np.sqrt(X**2+(Y+t*.25)**2+z**2)
        q=np.stack([X,Y+t*.25,z+0*X])/rad*.55  # billows ride outward with the ball
        w=fbm(q+7,2.,2)
        n=fbm(q+3+(w-.5)*.6+np.array([0,-t*.6,0])[:,None,None],4.5,5)
        m=fbm(q*2+9,6.,3)
        dens=np.clip((rad-d+(n-.5)*.7*rad+(m-.5)*.2*rad)*5,0,1)*(1-t*.5)
        T=heat*(1.15-d/rad)*(.55+.9*n)
        em=blackbody(T)*(1.+2.2*heat)
        smoke=np.array([.16,.14,.13])*(.45+.9*m[...,None])
        col=np.where((T>.15)[...,None],em,smoke)
        a=1-np.exp(-dens*dz*6)
        acc+=tr[...,None]*a[...,None]*col;tr*=1-a
    return np.dstack([acc,1-tr])
def smoke(t):
    rad=.33+.4*(1-(1-t)**1.8);thin=(1-t)**1.2
    acc=np.zeros((R,R,3));tr=np.ones((R,R))
    for z in ZS[::2]:
        d=np.sqrt(X**2+Y**2+z**2)
        p=np.stack([X+1,Y+1-t*.5,z+1+0*X])
        n=fbm(p,2.5)
        dens=np.clip((rad-d+(n-.5)*.9*rad)*5,0,1)*thin
        lit=np.clip(.45+.75*(fbm(p+np.array([0,.12,0])[:,None,None],2.5)-n)*-6+.35*Y,0.15,1.1)
        col=np.array([.42,.40,.39])*lit[...,None]
        a=1-np.exp(-dens*dz*2*4)
        acc+=tr[...,None]*a[...,None]*col;tr*=1-a
    return np.dstack([acc,(1-tr)*.92])
def flame(t):
    ph=2*np.pi*t
    py=(Y+1)/2  # 0 bottom .. 1 top
    w=.42*(1-py)**.8+.03
    p=np.stack([X*1.5+np.cos(ph)*.3,Y*1.2-t*2.,np.sin(ph)*.3+0*X])
    n=fbm(p+5,3.,3)
    shape=np.clip((w-np.abs(X+(n-.5)*.35))/w,0,1)*np.clip(1.2-py*1.15+(n-.5)*.7,0,1)*np.clip(py*6,0,1)
    T=shape**.7*1.05
    col=blackbody(T*.9)*(.9+.4*shape[...,None])
    a=np.clip(shape*1.6,0,1)
    return np.dstack([col*a[...,None],a*.95])
sheet([fireball(i/63) for i in range(64)],'Fireball_8x8.tga')
sheet([smoke(i/63) for i in range(64)],'Smoke_8x8.tga')
sheet([flame(i/64) for i in range(64)],'Flame_8x8.tga',False)
