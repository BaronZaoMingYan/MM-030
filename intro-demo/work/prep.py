from pathlib import Path
import cv2 as cv,numpy as np
from PIL import Image
P=Path('motion');P.mkdir(exist_ok=True)
src=Path("pics.txt").read_text().splitlines()
root=Path(r'C:\Users\y\papers\papertmm')
def save(k,v):cv.imwrite(str(P/(k+'.png')),v)
def get(f):return cv.imread(str(f))
for i in [35,39,36]:
 f=Path(src[i]);g=root/'datasets/snufilm-test/test'/Path(*f.parts[-3:]);r=root/'results-SNU-FILM-L-extreme/ECCV2022-RIFE/predictions'/Path(*f.parts[-3:])
 print(i,g.exists(),r.exists(),get(f).shape)
 if i==35:
  a=get(f);gt=get(g);print(gt.shape)
  save('pred',a);save('gt',gt)
  for j in range(384,401):save(str(j),get(g.with_name('%05d.png'%j)))
  err=abs(a.astype(float)-gt).mean(2)
  print(np.percentile(err,[50,95,99]),err.max())
  lut=np.array([[9,10,13],[40,46,49],[132,150,144],[193,253,48],[249,255,197]])
  def heat(e):return np.uint8(np.dstack([np.interp(e,[0,4,14,28,84],x) for x in lut.T[::-1]]))
  save('error',heat(err))
  m=np.zeros(a.shape[:2],np.uint8);m.flat[np.argsort(err.ravel())[-int(err.size*.05):]]=255
  save('mask',np.where(m[:,:,None]>0,np.array([54,252,202]),cv.cvtColor(cv.cvtColor(gt,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR)*.23).astype('uint8'))
for i in [3,11,13,21,31,36,39,26,38,9,5,16]:
 a=get(src[i]);save('pic'+str(i),cv.resize(a,(1920,1080),interpolation=cv.INTER_AREA) if a.shape[1]>1920 else a)
out=np.vstack([np.hstack([cv.resize(get(P/(n+'.png')),(360,202)) for n in pair]) for pair in [('384','400'),('pred','gt'),('mask','error')]])
cv.imwrite('board.png',out)
