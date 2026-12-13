"""Original club crowd hit transients and short voiced reactions. Mono 24 kHz."""
import wave
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parents[1]/'audio'
sr=24000
rng=np.random.default_rng(5420)
def band(src,center,width):
    hz=np.fft.rfftfreq(len(src),1/sr)
    v=np.fft.irfft(np.fft.rfft(src)*np.exp(-.5*((hz-center)/width)**2),n=len(src))
    return v/(v.std()+1e-9)
def emit(name,y,level):
    y=np.tanh(y*.73)*np.minimum(t*720,1)*np.minimum(1,(t[-1]-t)*56)
    data=np.rint(y/max(abs(y))*level).astype('<i2')
    with wave.open(str(out/(name+'.wav')),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','NONE'));w.writeframes(data.tobytes())
    print(name,len(data),int(np.sqrt(np.mean(data.astype(float)**2))))
for i,p in enumerate([1.,.82,1.22]):
    t=np.arange(4800)/sr
    n=rng.normal(size=len(t))
    x=np.sin(2*np.pi*p*(89*t+2.6*(1-np.exp(-t*68))))*np.exp(-t*31)
    x+=.59*band(n,480*p,310)*np.exp(-t*43)+.62*band(n,2520*p,1250)*np.exp(-t*120)
    x+=.28*band(n,890,270)*np.exp(-((t-.034)/.015)**2)
    emit('impact'+str(i),x,7400)
for i,(base,dur,f1,f2) in enumerate([(123,.38,600,1110),(234,.32,805,1510),(162,.43,525,1030),(188,.35,680,1280)]):
    t=np.arange(int(dur*sr))/sr
    u=t/dur
    n=rng.normal(size=len(t))
    pitch=base*(1+.24*np.exp(-((u-.14)/.105)**2)-.50*u+.028*np.sin(94*t)+.012*band(n,24,20))
    phase=2*np.pi*np.cumsum(pitch)/sr
    raw=np.sum([np.sin(h*phase)/h**.63 for h in range(1,23)],axis=0)
    raw=raw*(1+.22*np.sin(.5*phase))+.22*n
    throat=band(raw,f1,96)+.52*band(raw,f2,115)+.26*band(raw,2560,220)
    tail=band(raw,370,80)+.32*band(raw,970,170)+.45*band(n,1700,650)
    env=(1-np.exp(-u*55))*np.maximum(0,1-u)**1.43
    x=(throat*(1-u)+tail*u+.44*np.sin(phase))*env
    x+=.15*np.pad(x,(1450,0))[:len(x)]
    emit('voice'+str(i),x,5100)
