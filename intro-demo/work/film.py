from PIL import Image,ImageDraw,ImageFont,ImageColor
import numpy as np, math,sys,os,functools,json,bisect,subprocess as sp
from math import *
cache=functools.lru_cache(None)
S=1.5
def u(x):return round(x*S)
def xy(*p):return tuple(map(u,p))
W,H=xy(1280,720)
T=json.load(open('times.json'));lines=open('voice.txt',encoding='utf8').read().splitlines()
lines[6]='换成 Student’s t 分布，梯度会先增大，再减小。'
lines[17]='这个样例中，极端区域下降 0.41 dB，普通区域却提高了 5.66 dB。'
lines[18]='整帧 PSNR 因此提高了 3.16 dB。这个趋势能推广到其他场景吗？'
lines[20]='与同训练方案的 RIFE 相比，两个高难度子集的增益都超过 1.8 dB。'
C='#58ebd4';R='#ff8667';Y='#ffcf75';F='#f3f6f4';M='#9cafc6';G='#283e54';D='#081423';B='#91aeff'
def p(x):return max(0,min(1,x))
def e(x):
 a=p(x);return a*a*(3-2*a)
@cache
def font(n,f):return ImageFont.truetype('C:/Windows/Fonts/'+{'r':'msyh.ttc','b':'msyhbd.ttc','s':'georgia.ttf','m':'consola.ttf','i':'georgiai.ttf','n':'bahnschrift.ttf'}[f],u(n))
def txt(x,y,s,n=22,c=F,f='r',a='lm'):
 d.text(xy(x,y),str(s),font=font(n,f),fill=c,anchor=a)
def mid(x,y,s,*a):txt(x,y,s,*a,a='mm')
def ln(points,c=G,w=1):
 if len(points)>1:d.line([xy(*pt) for pt in points],fill=c,width=max(1,u(w)),joint='curve')
def box(x,y,w,h,c=None,edge=None,r=0,l=1):d.rounded_rectangle(xy(x,y,x+w,y+h),radius=u(r),fill=c,outline=edge,width=u(l))
def dot(x,y,r,c,edge=None,w=1):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c,outline=edge,width=u(w))
def pulse(x,y,c,t):
 dot(x,y,10+4*sin(t*4),None,c);dot(x,y,5,c)
def path(points,t,c=C,w=2):
 ln(points,G,w)
 lengths=[hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(points,points[1:])]
 v=p(t)*sum(lengths)
 for a,b,h in zip(points,points[1:],lengths):
  if not h:continue
  k=p(v/h);z=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
  ln([a,z],c,w)
  if v<h:dot(*z,4,c);break
  v-=h
@cache
def photo(n,rect,w,h):
 im=Image.open(n+'.png').convert('RGB')
 return im.crop(tuple(round(v*im.width/(582 if n.startswith('clean') else 800)) for v in rect)).resize(xy(w,h),Image.Resampling.LANCZOS)
def img(n,rect,x,y,w,h,frac=1):
 a=photo(n,rect,w,h);k=u(w*p(frac))
 if k>0:im.paste(a if k==a.width else a.crop((0,0,k,a.height)),xy(x,y))
def intro(rect,x,y,w,h,v=1):img('intro',rect,x,y,w,h,v)
y,x=np.mgrid[0:H,0:W].astype('float32');z=np.exp(-((x/W-.68)**2*5+(y/H-.4)**2*6))
base=Image.fromarray(np.uint8(np.dstack((6+7*z,14+18*z,26+23*z))+np.random.default_rng(1).normal(0,.8,(H,W,1))))
del x,y,z
titles=['当车轮被遮住，怎样补出中间帧？','相邻的像素，两种训练轨迹','误差越大，梯度就该越大吗？','Student’s t 让梯度在峰值后回落','相近的尺度，不同的尾部','从两帧图像预测两个统计量','教师如何得到监督信号？','训练时学统计，推理时只做插帧','只优化极端像素，代价是什么？','从一个画面到十二项测试','高难度运动下，细节和时间都重要','让误差的分布决定梯度的大小']
refs=['VFI  /  CONCEPT','FIG. 01','EQ. 04','EQ. 05 — 07','FIG. 03','FIG. 02   /   EQ. 08 — 11','ALGORITHM 01','EQ. 12 — 13','FIG. 08','FIG. 08   /   TABLE I — II','TABLE II   /   FIG. 06','STUDENT’S t   /   VFI']
def bike(cx,cy,k,t):
 def pt(a,b):return (cx+k*a,cy+k*b)
 for j in [-72,72]:
  x,y=pt(j,0);dot(x,y,48*k,None,F,5*k);dot(x,y,43*k,None,G,1)
  for i in range(10):
   a=i*pi/5+t;ln([(x,y),(x+43*k*cos(a),y+43*k*sin(a))],'#436275',1)
  dot(x,y,4*k,C)
 for line in [[(-72,0),(-32,-76),(-5,0),(-72,0)], [(-35,-64),(49,-64),(-5,0)],[(72,0),(39,-91),(61,-91),(65,-84)], [(-32,-76),(-36,-85)]]:
  ln([pt(*a) for a in line],C,5*k)
 ln([pt(-51,-85),pt(-22,-85)],F,6*k);dot(*pt(-5,0),11*k,D,Y,3*k)
 for a in [t,t+pi]:ln([pt(-5,0),pt(-5+17*cos(a),17*sin(a))],Y,3*k)
def ride(t):
 for i in range(3):
  x=60+398*i;y=213
  v=.5*e((t-.95)/2.6) if i==1 else i/2
  box(x,y,365,280,'#0e2435',C if i==1 else G,12,1.4)
  for j in range(8):ln([(x+19+46*j,y+15),(x+19+46*j,y+260)],'#193448')
  ln([(x+10,y+209),(x+355,y+209)],M)
  if i!=1 or t>1:
   bike(x+98+170*v,y+173,.72,v*4.9)
  else:mid(x+182,y+123,'?',75,C,'s')
  box(x+217,y+25,33,199,'#c16552');box(x+219,y+25,5,199,R)
  mid(x+182,534,['输入帧   t = 0','预测帧   t = ½','输入帧   t = 1'][i],22,C if i==1 else M)
  if i==1 and t>4:
   dot(x+234,y+173,44+4*sin(t*3),None,Y,2)
   mid(x+166,y+48,'遮挡',20,Y)
 ln([(92,586),(1185,586)],G,2);pulse(92+546*e(t/4),586,C,t)
def plots(t,b,student):
 x0=100;y0=534;dx=84;dy=42
 for i in range(0,9,2):
  y=y0-i*dy;ln([(100,y),(772,y)],G);mid(72,y,str(i),17,M,'m');mid(100+i*dx,560,str(i),17,M,'m')
 txt(75,166,'梯度大小',18,M);mid(435,593,'RGB 误差大小   r',19,M)
 def g(r):return 7*r/(4+r*r)
 def spot(r,y):return (x0+dx*r,y0-dy*y)
 r=8 if student else 8*e(t/6)
 ln([spot(0,0),spot(r,r)],'#9c625d' if student else R,3)
 txt(556,212,'Gaussian',21,R,'s')
 if not student:
  a=r if b<0 else 1+(6.5*e(b/5))
  path([spot(a,0),spot(a,a)],1,Y,1);pulse(*spot(a,a),R,t)
  txt(839,218,'固定尺度   θ = 1',22,M);txt(839,287,'g(r) = r',46,F,'i')
  txt(839,394,'误差大小',19,M);txt(1066,394,'梯度大小',19,M)
  txt(838,454,f'{a:.2f}',52,Y,'n');txt(971,456,'→',39,M);txt(1065,454,f'{a:.2f}',52,R,'n')
  txt(839,545,'梯度随误差线性增长',22,R)
 else:
  r=8*e(t/4.2)
  ln([spot(v,g(v)) for v in np.linspace(0,r,180)],C,4)
  if b>=0:r=.2+7.6*e(b/7)
  if t>2:
   ln([spot(2,0),spot(2,1.75)],M);txt(182,419,'峰值   r = 2',19,Y)
   txt(544,464,'Student’s t',23,C,'s')
  pulse(*spot(r,g(r)),C,t);dot(*spot(r,r),6,R)
  if b>=0:ln([spot(r,g(r)),spot(r,r)],Y,1)
  txt(832,190,'ν = 4      θ = 1',22,M,'s')
  txt(826,277,'g(r) =',36,F,'i');mid(1047,247,'(ν + 3) r',32,C,'i');ln([(960,273),(1136,273)],F,2);mid(1047,303,'νθ + r²',32,F,'i')
  txt(826,382,'转折点   r = √(νθ)',24,Y)
  txt(826,459,'Gaussian',22,R,'s');txt(1057,459,f'{r:.2f}',34,R,'n')
  txt(826,518,'Student’s t',22,C,'s');txt(1057,518,f'{g(r):.2f}',34,C,'n')
def scene(j,t,b,h):
 if j==0:ride(t)
 if j==1:
  intro((16,26,271,185),65,214,516,322)
  txt(65,563,'参考帧   /   脚踝附近的两个区域',19,M)
  for i,col in enumerate([C,R]):
   x=365+i*29;y=473-i*11
   box(x,y,30,30,None,col,1,2)
   yy=184+211*i
   path([(x+30,y+15),(600+i*12,y+15),(600+i*12,yy+82),(735,yy+82)],e((t-i)/2),col)
   mid(674,yy+55,['普通','极端'][i],20,col)
   for k in range(2):
    xx=736+k*240;v=1 if not k else e((b+.1)/2)
    rect=(389,27+i*106,487,124+i*106)
    intro(rect,xx,yy,175,175)
    if k:
     intro((495,27+i*106,592,124+i*106),xx,yy,175,175,v)
     if 0<v<1:ln([(xx+175*v,yy),(xx+175*v,yy+174)],Y,3)
    box(xx,yy,175,175,None,col,0,1)
  mid(823,155,'训练前',18,M);mid(1064,155,'训练后' if b>=0 else '训练起点',18,M)
  mid(944,597,'暗色   →   亮色      /      误差由小到大',17,M)
 if j in [2,3]:plots(t,b,j==3)
 if j==4:
  n='clean/fig/method2'
  img(n,(5,24,252,182),65,226,447,286)
  for xx,yy,col,delay in [(205,416,C,0),(438,416,R,1.4)]:
   dot(xx,yy,14+22*(1-e((t-delay)/1.6))+3*sin(t*3),None,col,2)
  txt(65,547,'局部取样    /    每块 16 × 16 像素',19,M)
  for i,c in enumerate([C,R]):
   x=742+242*i;mid(x+85,168,'区域 '+('A','B')[i],20,c)
   img(n,[(258,24,415,172),(422,24,578,172)][i],x,195,170,161,e((t-.4-i*1.4)/1.3))
   mid(x+85,390,['0.00599','0.00596'][i],26,F,'n')
   if b>=0:
    mid(x+85,462,['2.59','13.79'][i],32,c,'n')
    box(x,492,170,4,G);box(x,492,170*[2.59/13.79,1][i]*e(b/3),4,c)
   if b>3:mid(x+85,547,['3.52','1.64'][i],29,c,'n')
  txt(562,390,'尺度  θ',21,M)
  if b>=0:txt(562,462,'Q95 / Q50',23,Y,'r')
  if b>3:txt(562,547,'自由度  ν',21,M)
 if j in [5,7]:
  out=j==7 and b>1.9
  for i in range(2):
   img('method',(12,106+113*i,80,142+113*i),70,188+i*136,210,104)
   mid(174,172+i*136,'输入帧 '+str(i),17,M)
   path([(280,242+i*136),(320,242+i*136),(320,308),(406,308)],t/2,C)
  for i in range(5):
   a=abs(2-i);x=407+i*38;hh=138-a*23
   box(x,308-hh/2,22,hh,['#24445c','#307383','#56bcb8','#307383','#24445c'][i],C,4)
   box(x,308-hh/2+hh*((t*.35-i*.1)%1),22,2,F)
  mid(495,195,'RIFE   插帧骨干',22,F,'b')
  path([(581,308),(738,308)],(t-2)/1.5,C)
  img('method',(439,54,507,91),738,223,302,165,1 if j==7 else e((t-3)/1.3))
  mid(888,195,'预测中间帧',21,C)
  if j==7:txt(1085,304,'推理' if out else '训练',26,Y,'b')
  for i in range(6):
   x=282+451*((t/3+i/6)%1)
   if 321<x<406 or 581<x<736:dot(x,308,3,F)
  if (j==5 and b>=-.2) or (j==7 and not out):
   for i in range(2):
    a=t+4 if j==7 else b-2.3*i
    y=468+87*i;col=[C,Y][i]
    if a<0:continue
    path([(490,380),(490,y),(608,y)],a/1.4,col)
    box(608,y-30,206,60,'#13283b',col,6)
    mid(711,y,['局部差异 → 尺度','多尺度 → 自由度'][i],19,col)
    path([(814,y),(868,y)],(a-1)/.8,col)
    img('method',[(447,199,515,235),(449,273,516,308)][i],868,y-32,121,64,e((a-1)/1.2))
    txt(1012,y,['θ','ν'][i],33,col,'i')
   if j==7:
    txt(69,490,'L = L',33,Y,'i');txt(148,502,'t',19,Y,'i');txt(169,490,'+ λ L',33,Y,'i');txt(247,502,'dist',18,Y,'i');txt(70,544,'似然损失   +   参数蒸馏',19,M)
   else:
    txt(68,508,'学生网络',26,C,'b');txt(68,550,'从输入特征学习误差分布',20,M)
  if out:
   mid(640,480,'10.10 M     →     10.07 M',39,C,'b')
   mid(640,544,'移除统计头后的参数量   /   预测帧不变',21,M)
 if j==6:
  intro((16,26,271,185),64,220,446,278)
  mid(286,185,'真实中间帧   /   局部取样示意',19,M)
  for i in range(16):
   a=64+28*i;ln([(a,220),(a,220+278*e(t/2.6))],M,.6)
  for i in range(10):
   a=220+28*i;ln([(64,a),(64+446*e(t/2.6),a)],M,.6)
  x=64+28*int(10*e(t/4));y=220+28*int(7*e(t/4));box(x,y,28,28,None,Y,1,3)
  mid(286,544,'预测帧 − 真实帧   →   RGB 误差',21,F)
  path([(x+28,y+14),(544,y+14),(544,308),(598,308)],(t-3.5)/2,Y)
  intro((495,133,592,231),598,213,182,182,e((t-4)/1.5))
  mid(690,432,'256 个误差向量',20,Y)
  txt(841,189,'候选自由度  ν',22,F)
  for i in range(24):
   x=851+58*(i%6);y=235+43*(i//6)
   col=C if i<=b*6 else G
   dot(x,y,9,None,col,1.4)
   if b*6>=i:dot(x,y,5,col)
  txt(839,415,'0.5  至  30   /   对数间隔',17,M)
  if b>0:txt(824,482,'固定 ν，迭代估计 θ',22,F)
  if b>3.5:txt(824,541,'取平均负对数似然最小的一组',21,C,'b')
 if j==8:
  for i,(a,k,c) in enumerate([(0,194,M),(405,598,R),(607,799,C)]):
   x=63+i*392;mid(x+182,173,['真实中间帧','只优化极端误差','本文方法'][i],21,c,'b')
   img('AB11',(a,16,k,144),x,202,364,241)
   if b<0:
    f=e((t-2-i*.38)/2)*e((-b)/1.5)
    img('AB11',(a,149,k,274),x,202,364,241,f)
    if 0<f<1:ln([(x+364*f,202),(x+364*f,443)],Y,2)
  if b<0:
   mid(642,502,'左图为极端像素掩膜，右侧两图为对应误差图' if t>3 and b<-1 else '同一帧画面   /   不同的优化目标',22,M)
  else:
   for i,y in enumerate([482,542]):
    txt(78,y,['普通像素   95%','极端像素     5%'][i],22,[C,R][i])
    mid(632,y,['25.01','16.87'][i],29,F,'n')
    mid(949,y,['30.67','16.46'][i],29,F,'n')
    if b>[3.6,1.0][i]:mid(1108,y,['+5.66','-0.41'][i],28,[C,R][i],'n')
   mid(634,595,'单帧分区 PSNR    /    dB ↑',17,M)
 if j==9:
  if b<0:
   for i,(v,c,k) in enumerate([(23.95,R,405),(27.11,C,607)]):
    y=196+i*158;img('AB11',(k,16,k+191,144),71,y,185,122)
    txt(289,y+19,['只优化极端误差','本文方法'][i],20,c)
    box(290,y+61,770,23,G);box(290,y+61,770*v/30*e((t-.45*i)/2),23,c)
    txt(1093,y+71,f'{v:.2f}',32,c,'n')
   mid(640,555,'整帧 PSNR     + 3.16 dB',37,Y,'b')
  else:
   chart(b)
 if j==10:
  if b<0:
   chart(t+8,True)
   for xx in (875,967):dot(xx,254,36+4*sin(t*3),None,Y,1.6)
  else:
   for i in range(2):
    x=77+i*328
    mid(x+149,175,['RIFE','本文方法'][i],23,[M,C][i],'n' if not i else 'b')
    a=1+i*600
    img('r4',(a,106,a+98,160),x,205,299,164)
    img('r4',(a,162,a+98,216),x,373,299,164,e(b/2))
   mid(390,573,'图 4   /   插帧结果与误差图',19,M)
   txt(806,212,'时序光流误差   tOF ↓',23,M)
   txt(797,324,'5 / 6',84,C,'n')
   txt(807,405,'子集的中位数最低',25,F,'b')
   for i in range(6):dot(821+i*52,477,12,C if i<5 and b*1.3>i else None,C if i!=5 else M,2)
   txt(807,545,'衡量预测与真实运动的一致性',18,M)
 if j==11:
  for i in range(25):
   v=1.1+i*.27+0.48*sin(t*.8+i*.12)
   pts=[(90+5.25*k,480+3*i-118*(v+3)*k*.055/(v+(k*.055)**2)) for k in range(210)]
   ln(pts,['#25415a','#1e5365','#326479'][i%3],1)
   v0=(t*.115+i*.033)%1;dot(*pts[int(v0*209)],2,C)
  for i,(s,c) in enumerate([('普通误差保留学习信号',C),('极端误差减弱影响',R)]):
   mid(339+i*596,212,s,30,c,'b')
  mid(640,593,'Student’s t based Uncertainty Loss for Frame Interpolation',25,F,'s')
def chart(v,focus=False):
 vals=[1.10,.95,.46,.90,.99,.69,1.02,1.76,1.84,1.85,1.84,2.21]
 labels=['Vimeo','UCF101','Easy','Medium','Hard','Extreme','2K','4K','Hard','Extreme','2K','4K']
 txt(75,163,'相对重训 RIFE 的 PSNR 增益   /   dB ↑',20,M)
 for i in range(3):
  y=492-117*i;ln([(87,y),(1206,y)],G);mid(62,y,i,17,M,'m')
 for i,x in enumerate(vals):
  col=Y if focus and i in [8,9] else C if not focus else '#6591a3'
  left=112+i*92;val=x*e((v-.19*i)/1.3)
  box(left,492-117*val,53,117*val,col,None,3)
  mid(left+27,470-117*val,f'{val:.2f}',20,col,'n')
  mid(left+27,516,labels[i],16,F,'n')
 for i,n,s in [(2,4,'SNU-FILM'),(6,2,'X-Test-L'),(8,2,'SNU-FILM-L'),(10,2,'Xiph-L')]:
  a=102+i*92;c=Y if focus and i==8 else M;ln([(a,543),(a+n*92-20,543)],c);mid(a+n*46-10,569,s,18,c,'n')
def draw(sec):
 global im,d
 k=min(23,bisect.bisect_right(T,sec)-1);j=k//2
 t=sec-T[2*j];b=sec-T[2*j+1];h=T[j*2+2]-sec
 im=base.copy();d=ImageDraw.Draw(im)
 txt(64,39,'FRAME INTERPOLATION     /     STUDENT’S t',17,C,'m')
 txt(1216,39,refs[j],17,M,'m','rm')
 txt(61,102+12*(1-e(t/.7)),titles[j],38,F,'b')
 scene(j,t,b,h)
 ln([(63,621),(1217,621)],G)
 mid(640,663,lines[k],24 if len(lines[k])<37 else 22,F)
 box(0,715,1280,5,G);box(0,715,1280*sec/T[-1],5,C)
 alpha=min(e(t/.36),e(h/(1.0 if j==11 else .32))) if j not in [3,10] else e(h/.32)
 if j in [2,9]:alpha=e(t/.36)
 if alpha<1:im=Image.blend(base,im,alpha)
 return im
if __name__=='__main__':
 if len(sys.argv)==1:
  sheet=Image.new('RGB',(1440,8*270))
  for i in range(24):
   a=draw(T[i+1]-1.4);sheet.paste(a.resize((480,270)),(i%3*480,i//3*270))
  sheet.save('film.png')
 else:
  fps=24
  proc=sp.Popen([sys.argv[1],'-loglevel','error','-y','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-threads','6','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','44100','-movflags','+faststart','../outputs/Student-t_VFI.mp4'],stdin=sp.PIPE)
  for i in range(ceil(T[-1]*fps)):
   a=draw(i/fps);a.save(proc.stdin,format='JPEG',quality=95,subsampling=0)
   if i%240==0:print(i//24,flush=True)
  proc.stdin.close();assert proc.wait()==0
