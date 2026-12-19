from pathlib import Path
f=Path("short.py")
s=f.read_text(encoding="utf8").replace('for i in range(152):','for i in (range(152) if not kind else range(151,-1,-1)):' ).replace('742-438*z-120*h+140*x','732-299*z-93*h+116*x').replace('x=88+r*218','x=88+r*218').replace('744+(V*.42-h*(490+105*sin(1.3*t)))','833+(V*.36-h*(555+130*sin(1.3*t)))')
s=s.replace('def main(frame):',"""@cache
def vignette(l):
 yy,xx=np.mgrid[:H,:W]
 if l==1:a=np.clip((920-xx)/510,0,1)*np.clip((645-yy)/194,0,1)
 else:a=np.clip((820-xx)/610,0,1)*.93
 return Image.fromarray(np.uint8(a*255))
def main(frame):""")
s=s.replace('use(topo(t));big','use(topo(t));im.paste(K,(0,0,W,H),vignette(1));big').replace('big(70,314,','im.paste(K,(0,0,W,H),vignette(2));big(70,314,').replace("big(95,583,'集中在运动边界'","big(95,583,'集中在运动边界'").replace('if t>1.6:', 'if t>1.6:')
s=s.replace("micro(92,978,'SNU-FILM-L    /    0012    /    00392',F)","micro(92,978,'SNU-FILM-L    /    0012    /    00392',F)").replace("tx(91,490,'θ = 1     ν = 4',31,G,'i')","tx(91,490,'θ = 1     ν = 4',31,G,'i');tx(1390,263,'Gaussian',28,G,'a')")
s=s.replace("mid(960,827,'学生同时学习帧重建与教师提供的统计参数'","mid(960,827,'负对数似然优化帧重建，蒸馏损失监督参数预测'").replace("['X-TEST-L    4K']*1 if False else ","")
s=s.replace("big(80,341,'ν'","big(80,341,'ν'").replace('txtXX','').replace("tx(1324,986,'尺度与自由度预测头',28,G,'c')","tx(1324,986,'尺度与自由度预测头',28,G,'c');micro(1324,239,'FIG. 02   /   OUTPUT EXAMPLES',G)")
s=s.replace("micro(95,239,'STUDENT    /    RIFE')","micro(95,239,'STUDENT    /    RIFE')").replace("plane('error',x+60","plane('384' if i%2 else '400',x+60")
s=s.replace("if j==8:","""  for i in range(5):
   x=90+1240*((.41*t+.2*i)%1)
   if 510<x<568 or 1194<x<1244:dot(x,570,4,L)
 if j==8:""").replace('    for i in range(5):\n   x=90','  for i in range(5):\n   x=90').replace('   for i in range(5):\n   x=90','  for i in range(5):\n   x=90')
s=s.replace("big(90,464,'视频插帧中的不确定性损失',40,L,'h',.28)","big(90,464,'视频插帧中的不确定性损失',40,L,'h',.28)")
f.write_text(s,encoding="utf8")
