"""0.37: throwables, napalm, glass wall, bridge, roller (Sonniss GDC, royalty-free). py -3 -I tools/mix_sounds37.py <folder with the wavs>
Each sound is cut from its onset; muffled variants are low-passed ("глухие")."""
import sys,glob,subprocess,wave,numpy as np
from pathlib import Path
SR=44100;OUT=Path(__file__).resolve().parents[1]/'audio'
files=glob.glob(sys.argv[1]+'/**/*.wav',recursive=True)
def load(part,length,af=None,pre=.01,skip=0.):
    f=next(p for p in files if part in p)
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(np.float64);x-=x.mean()
    on=int(np.argmax(np.abs(x)>.06*np.abs(x).max()))+int(skip*SR);on=max(0,on-int(pre*SR))
    return x[on:on+int(length*SR)]
def norm(x):return x/max(1e-9,np.abs(x).max())
def save(name,x,peak,fade=.35):
    x=x[:132300].copy();n=len(x);fi=int(.003*SR);fo=int(fade*n);x[:fi]*=np.linspace(0,1,fi);x[-fo:]*=np.linspace(1,0,fo)**2
    x*=peak/max(1e-6,np.abs(x).max())
    with wave.open(str(OUT/name),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
    print(name,round(n/SR,2),'s')
def mix(*parts):
    n=max(len(p) for p,_ in parts);y=np.zeros(n)
    for p,g in parts:y[:len(p)]+=g*norm(p)
    return y
# Frag grenade: full crack + low thump; the muffled one is the thump alone through a low-pass ("глухой").
save('gren.wav',mix((load('Mortar Explosion 08',2.6),1),(load('DeepExplosion02',2.6,'lowpass=f=500'),.6)),.95)
save('grendull.wav',mix((load('DeepExplosion02',2.4,'lowpass=f=650,lowpass=f=650'),1),(load('Mortar Explosion 08',2.4,'lowpass=f=300'),.5)),.9)
# Heavy bomb: the big blast plus a long sub rumble.
save('bomb.wav',mix((load('BigExplosion02',3.0),1),(load('DeepExplosion02',3.0,'lowpass=f=160'),.8)),1.,.5)
# Cluster bomblets: short dull pops.
save('pop.wav',load('explosion_mortar_002_01',.9,'lowpass=f=2200'),.8)
# Napalm: ignition whoosh and the burning swoosh while it pours.
save('ignite.wav',load('Large, ignition 03',2.4),.9)
save('flame.wav',load('Burst, evolving 34',2.2),.75)
# Glass wall: energy shield on, glass shatter (pane + falling glass).
save('shield.wav',load('Shield_03',1.4),.6)
save('shatter.wav',mix((load('Glass_Break_Pane',2.2),1),(load('rubble_glass_010',2.2),.7)),.9)
# Bridge: module clank, hit on the truss, collapse.
save('clank.wav',load('Metal_Plate_Hit_02_06',.9),.55)
save('girder.wav',load('steel bulkhead hit',1.3),.8)
save('collapse.wav',load('rusty metal impact with collapse',2.6),.9)
# Throw whoosh, roller rolling and its impacts.
save('swish.wav',load('Fast Action Swish',.55),.55)
save('roll.wav',load('Metallic ball rolling on concrete 02',3.0,'lowpass=f=1800',skip=.2),.7,.2)
save('thud.wav',load('boulder_impact_on_stones_14',1.0),.85)
