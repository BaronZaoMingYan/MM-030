import numpy as np,wave,sys
from pathlib import Path
# The ablation chapter adds four 4.8-second phrases at the cut after inference.
extended='--ablation' in sys.argv
phrases=list(range(11))+([7,8,9,10] if extended else [])+list(range(11,15))
sr=44100;mix=np.zeros((round(4.8*len(phrases)*sr),2));rng=np.random.default_rng(142)
def add(t,d,a,pan=0):
 i=round(t*sr);v=mix[i:i+round(sr*d)];x=np.arange(len(v))/sr
 if not len(x):return
 z=a(x)*np.minimum(1,(d-x)*100)
 v[:,0]+=z*(1-pan)**.5;v[:,1]+=z*(1+pan)**.5
pi=np.pi
def tone(t,n,v,d,pan,mode):
 f=440*2**((n-69)/12)
 def synth(x):
  ph=x*f*2*pi
  if mode=='pad':return v*np.sin(pi*x/d)**2*(np.sin(ph)+.52*np.sin(ph*1.003)+.26*np.sin(ph*1.998+.32*np.sin(x*4)))
  if mode=='key':return v*(np.sin(ph+np.exp(-15*x)*1.2*np.sin(2*ph))+.3*np.sin(2.001*ph)+.17*np.sin(3.005*ph))*np.exp(-5*x/d)*(1-np.exp(-350*x))
  return v*np.tanh(np.sin(ph)+.34*np.sin(2*ph)+.2*np.sin(3*ph))*np.exp(-3*x/d)*(1-np.exp(-21*x))
 add(t,d,synth,pan)
def sweep(t,d,v,k):
 def s(x):
  z=rng.normal(0,1,len(x)+19);z=np.convolve(z,np.hanning(20)/6,'valid')
  return v*z*np.sin(pi*x/d)**2*np.sin(2*pi*(k*x+240*x*x/d))
 add(t,d,s,-.48);add(t+.024,d,s,.48)
for phrase,j in enumerate(phrases):
 t=phrase*4.8; n=[26,26,22,29,24,26,22,29,24,26,22,29,24,22,26][j];ch={26:[50,57,64,65],22:[46,53,57,62],29:[53,60,64,69],24:[48,55,62,64]}[n]
 for i,k in enumerate(ch):tone(max(t-1,0),k,.041,6.4,[-.7,.48,-.24,.7][i],'pad')
 for i in range(8):
  u=t+.6*i
  if j not in [0,3,6,9,14] or i in [0,4]:
   if i in [0,3,4,6] or j in [7,8,11,12,13]:
    add(u,.56,lambda x:.39*np.sin(2*pi*(49*x+2.7*(1-np.exp(-54*x))))*np.exp(-10*x))
    tone(u,n,.24,1.12,0,'sub')
   if i in [2,6]:
    add(u,.24,lambda x:.078*rng.normal(size=len(x))*np.exp(-24*x)+.1*np.sin(1190*x)*np.exp(-29*x),.17)
   if j>=4:
    for m in [0,.3,.45]:
     add(u+m,.08,lambda x:.04*np.diff(rng.normal(size=len(x)+1))*np.exp(-74*x),rng.uniform(-.6,.6))
  if j in [1,2,4,5,7,8,10,11,12,13] and i in [0,2,3,5,7] or i==0:
   k=ch[[1,2,3,2,1,3,2,0][i]]+12
   for a in range(3):tone(u+a*.45,k,.084*.42**a,2.0,[-.12,.64,-.68][a],'key')
 if j in [1,4,6,7,9,10,11,13,14]:sweep(t-.72,1.22,.084,60)
 if j!=14:
  for i in [0,1,2]:add(t+i*.095,.06,lambda x:.054*np.sin(2*pi*2150*x)*np.exp(-93*x),-.4+.4*i)
accents=[60,66,76.8,81,84] if extended else [63.6,64.8,66]
for t in [2,2.4,2.8,10.6,12,25,26.4,40,45.6,50.4]+accents:sweep(t-.22,.46,.046,490)
mix[-2*sr:]*=np.linspace(1,0,2*sr)[:,None];mix[:1200]*=np.linspace(0,1,1200)[:,None]
output=Path(__file__).resolve().with_name('score-ablation.wav' if extended else 'score.wav')
with wave.open(str(output),'wb') as w:
 w.setparams((2,2,sr,0,'NONE',''));w.writeframes(np.int16(31000*np.tanh(mix*1.37)).tobytes())
