import cv2 as cv,numpy as np,math,sys,os,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import *
cv.setNumThreads(3)
W,H=1920,1080
L=(200,255,44);K=(10,11,12);F=(244,245,238);G=(153,161,163);A=(56,60,61)
def sat(t):return max(0,min(t,1))
def e(t):t=sat(t);return t*t*(3-2*t)
def fast(t):return 1-(1-sat(t))**4
def pos(x,y):return round(x),round(y)
cache=lru_cache(None)
@cache
def ft(s,k):
 return ImageFont.truetype('C:/Windows/Fonts/'+dict(a='arial.ttf',b='arialbd.ttf',l='segoeuil.ttf',n='bahnschrift.ttf',c='msyh.ttc',h='msyhbd.ttc',i='georgiai.ttf',m='consola.ttf')[k],s)
@lru_cache(350)
def glyph(v,s,k):
 f=ft(s,k);bb=f.getbbox(v);a=Image.new('L',(bb[2]-bb[0]+6,bb[3]-bb[1]+6));ImageDraw.Draw(a).text((3-bb[0],3-bb[1]),v,font=f,fill=255);return a
def tx(x,y,v,s=30,c=F,k='a',align='l',reveal=1):
 a=glyph(str(v),s,k);x=round(x-a.width*dict(l=0,m=.5,r=1)[align]);y=round(y-a.height/2)
 if reveal<1:
  if reveal<=0:return
  a=a.crop((0,0,a.width,round(reveal*a.height)))
 im.paste(c,(x,y,x+a.width,y+a.height),a)
def mid(x,y,*a,**kw):tx(x,y,*a,align='m',**kw)
def line(x,y,X,Y,c=F,w=2):dr.line((*pos(x,y),*pos(X,Y)),c,w)
def rect(x,y,w,h,c):dr.rectangle((*pos(x,y),*pos(x+w,y+h)),c)
def dot(x,y,r,c):dr.ellipse((*pos(x-r,y-r),*pos(x+r,y+r)),c)
def bg(c=K):return Image.new('RGB',(W,H),c)
def use(pic):
 global im,dr
 im=pic;dr=ImageDraw.Draw(im)
@lru_cache(60)
def pic(n):
 a=Image.open('motion/'+str(n)+('.jpg' if isinstance(n,int) and not 384<=n<=400 else '.png')).convert('RGB');a.load();return a
def fit(a,w=W,h=H,z=1,x=.5,y=.5):
 if not isinstance(a,Image.Image):a=pic(a)
 sc=min(a.width/w,a.height/h)/z;left=(a.width-w*sc)*x;top=(a.height-h*sc)*y
 return a.resize((w,h),Image.Resampling.BILINEAR,box=(left,top,left+w*sc,top+h*sc))
def put(n,x,y,w,h,z=1,cx=.5,cy=.5):
 im.paste(fit(n,w,h,z,cx,cy),pos(x,y))
def micro(x,y,v,c=L):tx(x,y,v,25,c,'m')
def big(x,y,v,s,col,k,delay=0):
 q=fast((t-delay)*2);tx(x,y+75*(1-q),v,s,col,k,reveal=q)
def band(y,x,w,c):rect(x,y,w,4,c)
def cross(x,y,c=L,r=14):line(x-r,y,x+r,y,c,2);line(x,y-r,x,y+r,c,2)
@cache
def paper(n,box):
 a=Image.open(n+'.png').convert('RGB')
 return a.crop(tuple(round(v*a.width/800) for v in box))
@cache
def field():
 a=np.array(pic('gt'),np.float32);b=np.array(pic('pred'),np.float32)
 return cv.GaussianBlur(cv.resize(np.mean(abs(a-b),axis=2),(510,152)),(7,5),1.2)
def topo(t,kind=0):
 a=np.zeros((H,W,3),np.uint8);a[:]=K
 sy,sx=np.mgrid[0:152,0:510];x=sx/509;z=sy/151
 if kind==0:
  h=(field()/100)**.67
  angle=-.4+.11*t
  X=(x-.5)*2040;Z=(z-.5)*1500
  U=(X*cos(angle)-Z*sin(angle));V=X*sin(angle)+Z*cos(angle)
  size=1/(1-V/3600);xx=1060+U*size;yy=833+(V*.36-h*(555+130*sin(1.3*t)))*size
 else:
  r=9*x;v=.75+z*9;theta=.5+.32*np.sin(t*1.2+z*3)
  h=(v+3)*r/(v*theta+r*r)
  xx=703+1190*x-280*z;yy=747-285*z-85*h+116*x
 pts=np.int32(np.stack((xx,yy),-1)*8)
 for i in (range(152) if not kind else range(151,-1,-1)):
  p=pts[i];c=exp(-((i-((t*.24)%1)*176+10)/14)**2)
  rgb=tuple(int(v) for v in np.minimum([105+100*c,134+120*c,104-48*c],255))
  cv.fillPoly(a,[np.vstack([p,[p[-1,0],H*8+1],[p[0,0],H*8+1]]).astype('int32')],K,shift=3)
  cv.polylines(a,[p],False,rgb,1,cv.LINE_AA,3)
 return Image.fromarray(a)
def curve(student):
 a=np.zeros((H,W,3),np.uint8)
 r=np.linspace(0,8,1024);x=88+r*218
 yy=889-r*95;yt=889-360*(7*r/(4+r*r))/3.79
 # identical data scale
 yt=889-95*(7*r/(4+r*r))
 for y in [889,699,509,319,129]:cv.line(a,(88,y),(1832,y),(20,21,21),1)
 def stroke(y,k,c,w):
  n=max(2,int(len(r)*k));pts=np.int32(np.stack([x[:n],y[:n]],1)*16)
  cv.polylines(a,[pts],False,c,w,cv.LINE_AA,4)
 if student:
  stroke(yy,1,(70,74,71),3)
  stroke(yt,e(t/1.7),L,6);v=8*e(t/1.7) if t<1.7 else 8-6*e((t-1.7)/1.35)
 else:
  stroke(yy,e(t/2.6),F,5);v=8*e(t/2.6)
 xx=88+v*218;y=889-95*(7*v/(4+v*v) if student else v)
 cv.circle(a,pos(xx,y),12,L,-1,cv.LINE_AA)
 glow=cv.GaussianBlur(cv.resize(a,(480,270)),(0,0),4)
 use(Image.fromarray(cv.addWeighted(a,1,cv.resize(glow,(W,H)),.55,9)))
 line(xx,y,xx,889,L,2)
 if student:
  big(85,154,'Student’s t',116,F,'b');big(90,287,'大误差的梯度逐渐回落',47,L,'h',.14)
  tx(91,406,'g(r) = (ν + 3) r / (νθ + r²)',48,F,'i')
  tx(91,490,'θ = 1     ν = 4',31,G,'i');tx(1390,263,'Gaussian',28,G,'a')
  if t>2.9:tx(391,657,'r = √(νθ)',37,L,'i',reveal=e((t-2.9)*3))
 else:
  big(85,154,'Gaussian',116,F,'b');big(90,287,'固定尺度下，梯度随误差线性增大',45,F,'h',.14)
  tx(91,415,'g(r) = r / θ',49,L,'i');tx(91,494,'θ = 1',31,G,'i')
 tx(90,964,'梯度幅值  g(r)',28,G,'c');tx(1833,964,'RGB 误差大小  r  →',28,F,'c','r')
def plane(n,x,y,w,h,shear,opa=1,grid=0):
 x,y,w,h=map(round,(x,y,w,h))
 a=np.asarray(fit(n,w,h))
 m=np.float32([[1,0,0],[shear,1,max(0,-shear*w)]])
 a=cv.warpAffine(a,m,(w,h+ceil(abs(shear*w))))
 if grid:
  for i in range(0,w,grid):cv.line(a,(i,round(shear*i+max(0,-shear*w))),(i,round(shear*i+max(0,-shear*w))+h),L,1)
  for i in range(0,h,grid):cv.line(a,(0,i+round(max(0,-shear*w))),(w,i+round(max(0,shear*w))),L,1)
 mask=Image.new('L',(w,a.shape[0]));d=ImageDraw.Draw(mask);k=round(max(0,-shear*w));q=round(max(0,shear*w))
 d.polygon([(0,k),(w,q),(w,q+h-1),(0,k+h-1)],round(255*opa))
 im.paste(Image.fromarray(a),(x,y),mask)
@cache
def vignette(l):
 yy,xx=np.mgrid[:H,:W]
 if l==1:a=np.clip((920-xx)/510,0,1)*np.clip((645-yy)/194,0,1)
 else:a=np.clip((820-xx)/610,0,1)*.93
 return Image.fromarray(np.uint8(a*255))
def main(frame):
 global t
 j=frame//120;t=frame%120/25;u=t/4.8
 use(bg())
 if j==0:
  n=min(384,334+frame) if frame<=50 else 384 if frame<65 else 400 if frame<80 else 392
  use(fit(n,z=1.08+.09*u,x=.55))
  if frame>=80:
   use(fit('pred',z=1.17+.14*fast((frame-80)/40),x=.54))
  rect(0,0,1920,110,K);rect(0,970,1920,110,K)
  micro(64,56,'SNU-FILM-L     /     EXTREME',F)
  tx(1855,56,'0012     +     '+str(n).zfill(5),26,L,'m','r')
  if frame>=50:
   tx(80,333,'0'+str(n),168,K,'b');tx(93,463,'预测中间帧' if n==392 else '输入帧',38,K,'h')
  for i,n0 in enumerate([384,392,400]):
   mid(460+i*500,1025,str(n0).zfill(5),26,L if n0==n else G,'m')
   if i<2:line(551+i*500,1025,865+i*500,1025,A)
 if j==1:
  use(topo(t));im.paste(K,(0,0,W,H),vignette(1));big(76,172,'Student’s',164,F,'b');big(857,169,'t',210,L,'i',.05)
  big(86,333,'Uncertainty Loss',108,F,'a',.13);big(90,464,'视频插帧中的不确定性损失',40,L,'h',.28)
 if j==2:
  a=fit('pred',z=1.31+.07*u,x=.54);b=fit('error',z=1.31+.07*u,x=.54);c=fit('mask',z=1.31+.07*u,x=.54)
  use(a);xx=round(W*e((t-.1)/1.42));im.paste(b.crop((0,0,xx,H)),(0,0))
  if 0<xx<W:rect(xx,0,3,H,L)
  if t>=1.6:use(Image.blend(b,c,e((t-1.6)/.9)))
  if t>1.6:
   im.paste(K,(0,0,W,H),vignette(2));big(70,314,'5%',230,L,'b',1.65);big(94,503,'误差最大的像素',44,F,'h',1.88)
   big(95,575,'集中在运动边界',35,F,'c',2.2)
   micro(92,942,'SNU-FILM-L    /    0012',F)
 if j==3:
  micro(95,92,'TRAINING DYNAMICS     /     FIG. 01')
  big(87,212,'两种误差，两条轨迹',78,F,'h')
  for i in range(2):
   x=90+i*887;mid(x+420,950,['普通误差下降','极端误差仍然突出'][i],39,[F,L][i],'h')
   for k in range(2):
    a=paper('intro',(389,27+106*i,486,124+106*i));b=paper('intro',(495,27+106*i,592,124+106*i))
    X=x+k*429
    im.paste(fit(a,410,410),(X,366))
    if k:
     v=e((t-1.1-i*.44)/1.23);xx=round(410*v)
     im.paste(fit(b,410,410).crop((0,0,xx,410)),(X,366))
     if xx<410:rect(X+xx,367,3,408,L)
    mid(X+205,828,'训练后' if k and t>2.3+i*.44 else '训练前',27,G,'c')
 if j in (4,5):curve(j==5)
 if j==6:
  use(topo(t,1));big(77,158,'θ',124,L,'i');big(187,158,'尺度',54,F,'h')
  big(80,341,'ν',124,L,'i',.45);big(187,344,'自由度',54,F,'h',.45)
  big(87,916,'尺度刻画误差的离散程度，自由度控制尾部厚度。',39,F,'c',1)
 if j==7:
  big(88,148,'双参数预测',72,F,'h')
  micro(95,239,'STUDENT    /    RIFE')
  for i in range(2):
   plane([384,400][i],90,345+312*i,418,230,-.14)
  for i in range(9):
   x=565+i*53;v=fast((t-i*.09)/1.3)
   if v>0:
    plane('384' if i%2 else '400',x+60*(1-v),366+i*10,236,410-i*20,-.47,v*.72,24)
  for i in range(2):
   y=303+332*i;q=fast((t-1.2-i*.46)/.8)
   if q>0:
    img=paper('method',[(447,199,515,235),(449,273,516,308)][i])
    plane(img,1324+110*(1-q),y,439,224,-.13,q)
    tx(1256,y+128,['θ','ν'][i],62,L,'i',reveal=q)
  tx(91,986,'输入帧',28,G,'c');tx(670,986,'骨干特征',28,G,'c');tx(1324,986,'尺度与自由度预测头',28,G,'c');micro(1324,239,'FIG. 02   /   OUTPUT EXAMPLES',G)
  for i in range(5):
   x=90+1240*((.41*t+.2*i)%1)
   if 510<x<568 or 1194<x<1244:dot(x,570,4,L)
 if j==8:
  a=fit('error',990,1080,1.08,.55)
  im.paste(a,(930,0))
  for x in range(930,1920,60):line(x,0,x,round(H*e(t/.85)),A,1)
  for y in range(0,H,60):line(930,y,930+round(990*e(t/.85)),y,A,1)
  x=930+60*int(12-7*e(t/2));y=60*int(4+8*e(t/2));dr.rectangle((x,y,x+60,y+60),outline=L,width=5)
  micro(85,95,'TEACHER    /    TRAINING ONLY')
  big(74,284,'16 × 16',150,L,'b');big(83,442,'局部误差拟合',54,F,'h',.13)
  big(84,576,'用真实中间帧计算 RGB 误差',34,F,'c',.5)
  big(84,646,'遍历 24 个候选自由度，逐一估计尺度',34,F,'c',.9)
  for i in range(24):rect(89+31*i,789,17,55,L if i<(t-1.4)*10 else A)
  big(84,937,'选取负对数似然最小的一组参数',34,L,'c',2.4)
 if j==9:
  if t<2.4:
   use(bg(F));micro(95,102,'TRAINING    /    PARAMETER DISTILLATION',K)
   mid(960,277,'统计参数蒸馏',64,K,'h')
   for x,s,k in [(340,'L',''),(500,'=',''),(700,'L','t'),(968,'+',''),(1164,'λ',''),(1375,'L','dist')]:
    mid(x,532,s,171,K,'i',reveal=fast((t-x/2000)*2))
    if k:tx(x+59,608,k,68,K,'i',reveal=fast((t-x/2000)*2))
   mid(960,827,'负对数似然优化帧重建，蒸馏损失监督参数预测',39,K,'c')
  else:
   put('pred',860,0,1060,1080,1.0,.59)
   micro(83,98,'INFERENCE    /    RIFE')
   big(79,312,'仅保留骨干',76,F,'h',2.4)
   big(77,549,'10.07 M',134,L,'b',2.55)
   tx(84,703,'移除两个统计头，合成帧不变',36,F,'c')
 if j==10:
  use(bg(F));micro(88,82,'ABLATION    /    FIG. 08     +     SINGLE FRAME',K)
  for i,(x,crop) in enumerate([(90,405),(743,607)]):
   a=paper('AB11',(crop,16,crop+191,144));b=paper('AB11',(crop,149,crop+191,274))
   tx(x,201,['只优化极端误差','本文方法'][i],38,K,'h')
   im.paste(fit(a,625,570,1.1+.11*u,.27),(x,261))
   p0=round(e((t-2.2)/1.1)*570)
   im.paste(fit(b,625,570,1.1+.11*u,.27).crop((0,0,625,p0)),(x,261))
   tx(x,907,['23.95 dB','27.11 dB'][i],56,K,'b')
  rect(1400,261,440,570,L)
  mid(1620,464,'+3.16',124,K,'b',reveal=fast((t-.5)/.65))
  mid(1620,619,'整帧 PSNR 增益',32,K,'h');mid(1620,686,'dB',30,K,'m')
 if j==11:
  micro(88,86,'BENCHMARKS    /    TABLE I + II')
  big(70,300,'12/12',204,L,'b');big(88,503,'测试设置中 PSNR 排名第一',39,F,'h',.15)
  big(88,942,'相对重训 RIFE 的增益  /  dB',28,G,'c')
  for i,v in enumerate([1.10,.95,.46,.90,.99,.69,1.02,1.76,1.84,1.85,1.84,2.21]):
   y=135+i*73;a=fast((t-.105*i-.18)/1.1)
   s=['Vimeo-90K','UCF101','SNU-FILM  Easy','SNU-FILM  Medium','SNU-FILM  Hard','SNU-FILM  Extreme','X-Test-L  2K','X-Test-L  4K','SNU-FILM-L  Hard','SNU-FILM-L  Extreme','Xiph-L  2K','Xiph-L  4K'][i]
   tx(819,y,s,28,F,'a');rect(1120,y-11,565,22,(30,32,33));rect(1120,y-11,250*v*a,22,L if i>=6 else F)
   tx(1828,y,'+%.2f'%v,30,F,'m','r',reveal=a)
 if j==12:
  put('pic26',936,0,984,1080,1+.16*u,.49)
  micro(80,90,'TEMPORAL CONSISTENCY    /    FIG. 06')
  big(70,284,'5/6',183,F,'b');big(81,474,'子集的 tOF 中位数最低',48,F,'h',.19)
  for i in range(2):
   big(76+i*411,712,['−21.0%','−22.4%'][i].replace('−','-'),91,L,'b',.71+i*.37)
   tx(82+i*411,809,['SNU-FILM-L   Hard','SNU-FILM-L   Extreme'][i],26,G,'a')
  tx(80,956,'相对各子集最佳对比方法的降幅',30,G,'c')
 if j==13:
  i=min(5,int(t/.8));n=[13,3,5,9,21,39][i];use(fit('pic'+str(n),z=1.03+.05*(t%.8)))
  rect(0,0,W,100,K);rect(0,980,W,100,K)
  micro(75,52,'INTERPOLATED FRAMES',L);tx(1840,1030,('X-TEST-L    4K' if i<4 else 'XIPH-L    4K' if i==4 else 'SNU-FILM-L    EXTREME'),23,F,'m','r')
 if j==14:
  use(fit(min(484,400+frame),z=1.1))
  if t>1.25:
   use(Image.blend(im,bg(K),e((t-1.25)/.68)))
   if t>1.95:
    mid(960,417,'Student’s t',156,L,'b',reveal=fast((t-1.95)*2))
    mid(960,620,'Uncertainty Loss for Frame Interpolation',62,F,'a',reveal=fast((t-2.06)*2))
    mid(960,800,'平衡普通误差与极端误差的梯度贡献',34,G,'c',reveal=fast((t-2.2)*2))
  if t>4.28:use(Image.blend(im,bg((0,0,0)),e((t-4.28)/.46)))
 return im
if __name__=='__main__':
 if len(sys.argv)==1:
  page=Image.new('RGB',(1440,270*6))
  for i,j in enumerate([80,177,329,459,585,694,800,945,1057,1136,1184,1290,1403,1540,1593,1646,1700,1772]):
   a=main(j);page.paste(a.resize((480,270)),(i%3*480,i//3*270))
  page.save('frames.png')
 else:
  os.makedirs('../outputs',exist_ok=True)
  p=sp.Popen([sys.argv[1],'-loglevel','error','-y','-f','image2pipe','-framerate','25','-vcodec','mjpeg','-i','-','-i','score.wav','-c:v','libx264','-preset','veryfast','-threads','8','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','../outputs/VFI_Technical_Film.mp4'],stdin=sp.PIPE)
  for k in range(1800):
   main(k).save(p.stdin,'JPEG',quality=96,subsampling=0)
   if k%120==0:print(k,flush=True)
  p.stdin.close();assert p.wait()==0


