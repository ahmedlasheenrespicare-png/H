"""Generate an original instrumental electronic music bed and non-vocal motion effects."""
import math,os,wave
import numpy as np
SR=44100;DURATION=18.30;N=round(SR*DURATION);rng=np.random.default_rng(148);a=np.zeros((N,2),np.float32)
def add(t,mono,gain=.1,pan=0):
 start=round(t*SR);end=min(N,start+len(mono));
 if end<=start:return
 v=mono[:end-start]*gain;a[start:end,0]+=v*math.sqrt((1-pan)/2);a[start:end,1]+=v*math.sqrt((1+pan)/2)
def bell(freq,dur=.48):
 x=np.arange(round(dur*SR))/SR;env=np.exp(-x*5)*np.minimum(1,x*80);return env*(np.sin(2*np.pi*freq*x)+.26*np.sin(2*np.pi*freq*2.01*x)+.1*np.sin(2*np.pi*freq*3.02*x))
def pad(freq,dur):
 x=np.arange(round(dur*SR))/SR;env=np.minimum(1,x/.17)*np.minimum(1,(dur-x)/.3);return env*(.65*np.sin(2*np.pi*freq*x)+.22*np.sin(2*np.pi*freq*2*x+.3))
# A short, self-contained instrumental; no sampled speech or reference soundtrack.
bpm=129;beat=60/bpm;chords=[[196,246.94,293.66],[130.81,164.81,196],[164.81,196,246.94],[146.83,196,246.94]]
for bar in range(math.ceil(DURATION/(4*beat))):
 chord=chords[bar%4];t=bar*4*beat
 for f in chord:add(t,pad(f,4*beat+.15),.055,pan=(-.45 if f==chord[0] else .45 if f==chord[-1] else 0))
 for step in range(8):
  at=t+step*beat/2;freq=chord[[0,1,2,1,2,1,0,2][step]]*2;add(at,bell(freq),.055,pan=.4*math.sin(step*1.7))
 for step in range(4):
  at=t+step*beat;x=np.arange(round(.18*SR))/SR;kick=np.sin(2*np.pi*(60*x+33*(1-np.exp(-18*x))/18))*np.exp(-22*x);add(at,kick,.105)
  h=rng.standard_normal(round(.055*SR));h=np.diff(h,prepend=0)*np.exp(-np.arange(len(h))/SR*90);add(at+beat/2,h,.012,pan=.3)
# Bright swish accents and tiny chimes at graphic cuts.
for time in [0.78,1.98,3.06,4.30,4.67,6.82,8.56,9.85,11.10,11.75,13.20,14.38,16.45]:
 length=.26;x=np.arange(round(length*SR))/SR;noise=rng.standard_normal(len(x));filtered=np.diff(noise,prepend=0);envelope=np.sin(np.pi*x/length)**2;add(max(0,time-.16),filtered*envelope,.018,pan=.55*math.sin(time));add(time,bell(880,.3),.028,pan=-.25)
fade=np.minimum(1,np.arange(N)/(SR*.35))*np.minimum(1,(N-np.arange(N))/(SR*.8));a*=fade[:,None];peak=np.max(np.abs(a));a*=min(3.5,.88/max(peak,1e-9));output=os.environ.get('MUSIC_OUT','/tmp/selatone_reference_tempo_music.wav')
with wave.open(output,'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
print('instrumental length',DURATION,'peak',float(np.max(np.abs(a))))
