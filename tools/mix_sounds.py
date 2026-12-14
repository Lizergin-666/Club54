"""0.34: layered sounds (Sonniss GDC, royalty-free). py -3 -I tools/mix_sounds.py <folder with the wavs>
burst.wav = Bluezone urban explosion (crack) + Shapeforms distorted rumble (shock wave, low end).
ion.wav   = Async Audio Sci-Fi Blaster, Blast Laser 4 (short cut for the plasma rate)."""
import sys,glob,subprocess,wave,numpy as np
from pathlib import Path
SR=44100;OUT=Path(__file__).resolve().parents[1]/'audio'
files=glob.glob(sys.argv[1]+'/**/*.wav',recursive=True)
def load(part,a,b,af=None):
    f=next(p for p in files if part in p)
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32)[int(a*SR):int(b*SR)].astype(np.float64);return x-x.mean()
def save(name,x,peak):
    n=len(x);fi=int(.002*SR);fo=int(.35*n);x[:fi]*=np.linspace(0,1,fi);x[-fo:]*=np.linspace(1,0,fo)**2
    x*=peak/max(1e-6,np.abs(x).max())
    with wave.open(str(OUT/name),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
    print(name,round(n/SR,2),'s')
crack=load('explosion_urban_004_02',0,2.6);rumble=load('Explosion Rumble Distorted_07',.05,2.65,'lowpass=f=900')
n=min(len(crack),len(rumble));save('burst.wav',crack[:n]/np.abs(crack).max()+.75*rumble[:n]/np.abs(rumble).max(),.97)
save('ion.wav',load('Blast Laser 4',.06,.75),.5)
