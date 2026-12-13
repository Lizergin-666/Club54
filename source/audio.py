from pathlib import Path
import wave,numpy as np
out=Path(__file__).resolve().parents[1]/'audio'
out.mkdir(exist_ok=True)
rng=np.random.default_rng(1515)
sr=24000
for k,name in enumerate(['snap','drive','slam','pickup','launch','ion','flare','burst','level','choose','ice','sweep','hit']):
 t=np.arange(round(sr*[.35,.21,.53,.43,.58,.45,.54,.84,.84,.42,.83,.86,.17][k]))/sr
 def band(lo,hi):
  f=np.fft.rfftfreq(len(t),1/sr);x=np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)))*np.exp(-(f/hi)**4)*(1-np.exp(-(f/lo)**2)),n=len(t))
  return x/x.std()
 def tone(hz,d,s=0):
  return np.sin(2*np.pi*(hz*t+s*(1-np.exp(-28*t))))*np.exp(-t/d)
 def delay(y,sec):
  n=int(sec*sr);return np.pad(y,(n,0))[:len(t)]
 if k in (3,8,9,10):
  seq={3:[660,988],8:[440,554,659,880,1318],9:[554,880],10:[1760,2217,2637,1318,1976,3322]}[k]
  y=sum(delay(tone(h,.14)+.23*tone(h*2.005,.08),i*(.035 if k==10 else .072)) for i,h in enumerate(seq))
  if k==10:y+=band(2800,9000)*np.exp(-t*5)*.23
 elif k in (5,6,11):
  y=tone([0,0,0,0,0,240,110,0,0,0,0,60][k],.18,30 if k==5 else 8)+.28*band(200,1600)*np.exp(-5*t)
  if k==11:y+=np.sin(2*np.pi*(55*t+95*t*t))*np.sin(np.pi*t/t[-1])+.28*band(80,500)*np.sin(np.pi*t/t[-1])
  else:y+=.25*tone(489,.095,18)+.4*delay(y,.085)
 else:
  d={0:.074,1:.046,2:.135,4:.155,7:.23,12:.039}[k]
  y=band(750,8500)*np.exp(-t/.012)*.64+band(85,1450)*np.exp(-t/d)*.65+tone(42+5/d,d,4)
  y+=.6*band(26,250)*np.exp(-t/(1.27*d))
  if k==7:y+=1.1*tone(46,.31,1.6)+.5*delay(y,.071)
  if k==12:y=band(240,2800)*np.exp(-t/.021)+tone(140,.035,1.5)
  y+=delay(band(1200,5500)*np.exp(-t/.013)*.31,.047)
 for sec,m in [(.029,.14),(.061,.1),(.108,.07)]:y+=m*delay(y,sec)
 y=np.tanh(y*.87)*np.minimum(1,t*2500)*np.minimum(1,(t[-1]-t)*45)
 y=(y/max(abs(y))*(5000 if k in (1,12) else 8900 if k==7 else 7100)).astype('<i2')
 with wave.open(str(out/(name+'.wav')),'wb') as w:w.setparams((1,2,sr,0,'NONE','NONE'));w.writeframes(y.tobytes())
 print(name,len(y),round(float(np.sqrt(np.mean(y.astype(float)**2)))))

