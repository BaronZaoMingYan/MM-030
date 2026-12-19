import wave,sys,numpy as np,subprocess as sp,json
R=22050
def wav(f,s):
 with wave.open(f,'wb') as w:
  w.setparams((1,2,R,0,'NONE',''));w.writeframes((np.clip(s,-1,1)*32760).astype('<i2').tobytes())
clips=[];times=[0]
for i in range(24):
 raw=sp.check_output([sys.argv[1],'-loglevel','error','-i',f'v{i}.wav','-af','atempo=1.16','-f','s16le','-'])
 a=np.frombuffer(raw,'<i2').astype(float)/32768
 ids=np.where(abs(a)>.008)[0];a=a[max(0,ids[0]-1600):ids[-1]+2100];a*=.81/max(abs(a))
 clips.append(np.r_[np.zeros(int(R*(.65 if i%2==0 else .18))),a,np.zeros(int(R*(1.6 if i==23 else .62 if i%2 else .23)))])
 times.append(times[-1]+len(clips[-1])/R)
s=np.concatenate(clips);m=np.zeros_like(s)
def note(t,k,d,v,pad=False):
 st=int(t*R);b=m[st:st+int(R*d)];x=np.arange(len(b))/R
 if len(x)<2:return
 r=2*np.pi*x*440*2**((k-69)/12)
 b+=v*(np.sin(r)+.35*np.sin(2.002*r)+.23*np.sin(.998*r))*((np.sin(np.pi*x/d)**2) if pad else (1-np.exp(-60*x))*np.exp(-3*x/d)*np.minimum(1,(d-x)*7))
for i,t in enumerate(np.arange(0,len(s)/R,6)):
 c=[[38,45,52,57,64],[34,41,50,57,60],[41,48,55,57,64],[36,43,50,55,62]][i%4]
 for k in c[:4]:note(t,k,10,.009,True)
 for j,k in enumerate([2,4,3,1,4]):note(t+[0,1.5,2.25,3.75,4.5][j],c[k]+12,2.5,.013)
for t in times[::2]:note(t,81,1.3,.018);note(t+.13,76,1.8,.014)
m[-R*2:]*=np.linspace(1,0,2*R)
wav('mix.wav',s+m);json.dump(times,open('times.json','w'));print(times)
