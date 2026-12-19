"""Render the project film from the original image sequences and experimental outputs.

python overview.py             preview the storyboard
python overview.py --render    encode the 72 s master and the web poster
"""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path
import argparse
import os
import subprocess

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUTPUTS = HERE.parent / "outputs"
ASSETS = HERE.parents[1] / "assets"
FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
W, H, FPS = 1920, 1080, 25
DURATION = 72
INK = (7, 18, 31)
PAPER = (250, 248, 237)
PALE = (185, 207, 224)
MUTED = (100, 136, 157)
GRID = (45, 70, 90)
LIME = (204, 253, 100)
CORAL = (255, 140, 106)
ICE = (110, 211, 244)
cv.setNumThreads(3)

def clamp(x):
    return min(1., max(0., x))

def ease(x):
    x = clamp(x)
    return x*x*(3-2*x)

def enter(t, start=0, duration=.55):
    return 1-(1-clamp((t-start)/duration))**4

def tone(a, b, weight):
    return tuple(round(u+(v-u)*clamp(weight)) for u,v in zip(a,b))

def pt(x, y):
    return round(x), round(y)

@lru_cache(None)
def font(size, kind):
    face = {"regular":"segoeui.ttf", "semi":"seguisb.ttf", "bold":"segoeuib.ttf",
            "heavy":"seguibl.ttf", "mono":"consola.ttf", "math":"cambriai.ttf",
            "italic":"georgiai.ttf", "serif":"georgia.ttf"}[kind]
    return ImageFont.truetype(str(FONTS/face), size)

@lru_cache(420)
def glyph(text, size, kind):
    f = font(size, kind)
    x,y,r,b = f.getbbox(text)
    a = Image.new("L", (r-x+4, b-y+4))
    ImageDraw.Draw(a).text((2-x,2-y), text, fill=255, font=f)
    return a

@lru_cache(None)
def bg():
    # A quiet blue falloff preserves contrast under the fine plot lines.
    y,x = np.mgrid[:H,:W].astype(np.float32)
    light = np.exp(-((x-1630)/920)**2 - ((y-90)/840)**2)
    arr = np.array(INK) + light[...,None]*np.array([7,19,27])
    return Image.fromarray(np.uint8(arr+.5))

def canvas(image=None):
    global im, draw
    im = bg().copy() if image is None else image
    draw = ImageDraw.Draw(im)

def text(x,y,s,sz=48,c=PAPER,k="semi",align="l",a=1):
    if a <= 0:
        return
    mask = glyph(str(s), sz, k)
    w,h = mask.size
    x,y = pt(x-{"l":0,"c":w/2,"r":w}[align], y-h/2)
    if x < -12 or x+w > W+12 or y < -12 or y+h > H+12:
        raise ValueError((s,x,y,w,h))
    if a < 1:
        mask = mask.point(lambda v: v*a)
    im.paste(c, (x,y,x+w,y+h), mask)

def title(t,x,y,s,sz=80,c=PAPER,k="bold",delay=0,align="l"):
    q = enter(t,delay)
    text(x,y+26*(1-q),s,sz,c,k,align,q)

def line(x,y,r,b,c=GRID,w=2):
    draw.line((*pt(x,y),*pt(r,b)),fill=c,width=w)

def box(x,y,w,h,c):
    if w>0 and h>0:
        draw.rectangle((*pt(x,y),*pt(x+w-1,y+h-1)),fill=c)

def dot(x,y,r,c):
    draw.ellipse((*pt(x-r,y-r),*pt(x+r,y+r)),fill=c)

def label(x,y,s,c=LIME,align="l",sz=35):
    text(x,y,s,sz,c,"mono",align)

def header(name, right=""):
    for i in range(3):
        box(94+16*i,73,10,30,[GRID,ICE,LIME][i])
    label(156,88,name)
    if right:
        label(1826,88,right,PALE,"r",33)

def border(x,y,w,h,c=LIME,thick=5,length=39):
    for i in (0,1):
        for j in (0,1):
            u,v = x+i*w,y+j*h
            line(u,v,u+(1-2*i)*length,v,c,thick)
            line(u,v,u,v+(1-2*j)*length,c,thick)

@lru_cache(54)
def pic(key):
    if isinstance(key,int):
        ext = ".png" if 384 <= key <= 400 else ".jpg"
        path = HERE/"motion"/(str(key)+ext)
    elif "-" in key:
        path = ASSETS/"scenes"/(key+".png")
    else:
        path = HERE/"motion"/(key+".png")
    with Image.open(path) as f:
        return f.convert("RGB")

def frame(source,w=W,h=H,zoom=1,center=(.5,.5)):
    """Crop in original image coordinates. All methods use identical windows."""
    a = source if isinstance(source,Image.Image) else pic(source)
    scale = min(a.width/w,a.height/h)/zoom
    sw,sh = w*scale,h*scale
    x = max(0,min(a.width-sw,a.width*center[0]-sw*.5))
    y = max(0,min(a.height-sh,a.height*center[1]-sh*.5))
    return a.resize((w,h), Image.Resampling.BICUBIC, box=(x,y,min(a.width,x+sw),min(a.height,y+sh)))

@lru_cache(4)
def shade(horizontal=True):
    x = np.linspace(0,1,W if horizontal else H)
    if horizontal:
        m = np.interp(x,[0,.25,.41,.62,1],[249,222,166,5,0])[None,:]
    else:
        m = np.interp(x,[0,.25,.65,1],[202,0,0,197])[:,None]
    return Image.fromarray(m.astype("uint8")).resize((W,H))

def opening(n,poster=False):
    t = n/FPS
    # Reframe left of centre to leave the subject clear of the title and play icon.
    source = 387 if poster else 334+n
    canvas(frame(source,zoom=1.24+(.04*t if not poster else .1),center=(.38,.53)))
    im.paste(INK,(0,0,W,H),shade())
    a = 1 if poster else enter(t,0,.32)
    b = 1 if poster else enter(t,.15,.52)
    x = 94
    label(x,217,"VIDEO FRAME INTERPOLATION",LIME,sz=35)
    text(x-7,399+30*(1-a),"Student’s",151,PAPER,"bold",a=a)
    text(x+679,390+30*(1-a),"t",190,LIME,"italic",a=a)
    text(x,565+28*(1-b),"Uncertainty Loss",83,PAPER,"semi",a=b)
    text(x,668+28*(1-b),"for Frame Interpolation",61,PALE,"regular",a=b)

def triptych(t):
    header("FRAME INTERPOLATION","SNU-FILM-L   /   EXTREME")
    title(t,89,210,"Two inputs. One missing frame.",76)
    q = ease((t-.69)/.78)
    for i,(x,key) in enumerate([(94,384),(682,"pred"),(1270,400)]):
        w,h=556,548
        mid = i==1
        cx = x+w/2
        c = LIME if mid else PALE
        y = round(318+25*(1-enter(t,.09*(i==2))))
        crop = frame(key,w,h,1.03+.018*t,(.537,.535))
        if mid:
            box(x,y,w,h,(17,39,58))
            for u in range(x+27,x+w,36):
                for v in range(y+20,y+h-12,36):
                    dot(u,v,1.4,GRID)
            text(cx,y+h/2,"?",166,PALE,"regular","c",1-ease((t-.56)/.26))
            m = round(w*q)
            if m:
                im.paste(crop.crop((0,0,m,h)),(x,y))
            if 0<m<w:
                box(x+m-3,y,6,h,LIME)
            border(x,y,w,h)
        else:
            im.paste(crop,(x,y))
        text(cx,936,["Input  384","Prediction  392","Input  400"][i],42,c,"semi","c",
             1 if not mid else enter(t,1.25))
    line(652,935,746,935,GRID,3)
    line(1174,935,1268,935,GRID,3)


# Window locations in the unscaled prediction for YouTube_test/0012/00392.
PATCHES = ((640,368,ICE,"A"), (752,352,CORAL,"B"))
@lru_cache(None)
def residuals():
    # Same residual as the paper's 3-D likelihood. Report distances on 8-bit RGB.
    delta = np.asarray(pic("pred"),float)-np.asarray(pic("gt"),float)
    return np.linalg.norm(delta,axis=2)

@lru_cache(None)
def heatmap():
    lut = np.array([INK,(30,64,84),(49,148,180),(159,232,228),CORAL,(255,236,145)])
    rgb = [np.interp(residuals(),[0,5,14,30,60,125],c) for c in lut.T]
    return Image.fromarray(np.uint8(np.stack(rgb,axis=-1)))

def pixelerror(t):
    header("PIXEL ERRORS","FRAME 392")
    title(t,89,209,"Where does the prediction fail?",76)
    q = ease((t-1.05)/1.14)
    for i,src in enumerate(["pred","gt",heatmap()]):
        x,y = 94+588*i,318
        crop = frame(src,556,548,1.08,(.537,.535))
        if i==2:
            box(x,y,556,548,INK)
            w = round(556*q)
            if w:
                im.paste(crop.crop((0,0,w,548)),(x,y))
            if 0<w<556:
                box(x+w-2,y,4,548,LIME)
            border(x,y,556,548)
        else:
            im.paste(crop,(x,y))
        text(x+278,935,["Prediction","Ground truth","RGB error magnitude"][i],
             42,LIME if i==2 else PAPER,"semi","c")
    for i,sign in enumerate(["−","="]):
        dot(666+588*i,592,43,INK)
        text(666+588*i,592,sign,52,PAPER,"bold","c")

@lru_cache(4)
def training_map(i,after):
    # Same frame, color mapping and sample coordinates at both checkpoints.
    x,y,c,_ = PATCHES[i]
    if after:
        values = residuals()[y:y+16,x:x+16]
    else:
        gt = np.asarray(pic("gt"),float)[y:y+16,x:x+16]
        before = np.asarray(pic("before"),float)[y:y+16,x:x+16]
        values = np.linalg.norm(before-gt,axis=2)
    # One common error scale, with more contrast at the lower end.
    lut = np.array([INK,(28,69,96),(35,143,177),(165,229,219),CORAL,(255,236,151)])
    colors = np.stack([np.interp(values,[0,4,10,20,60,125],v) for v in lut.T],axis=-1)
    return Image.fromarray(colors.astype("uint8")).resize((224,224),Image.Resampling.NEAREST)

def mark_patch(xx,yy,side,c,name,opacity=1):
    # Keep letters legible on the sky, clothing and the error map.
    z = 4+13*(1-opacity)
    cx,cy = xx+side/2,yy+side/2
    dest = (cx-49,cy+49) if name=="A" else (cx+60,cy-12)
    line(cx,cy,*dest,INK,8)
    line(cx,cy,*dest,c,3)
    dot(*dest,29,INK)
    text(*dest,name,34,c,"bold","c",opacity)
    for off,col,w in [(2,INK,9),(0,c,5)]:
        draw.rectangle((*pt(xx-z-off,yy-z-off),*pt(xx+side+z+off,yy+side+z+off)),outline=col,width=w)

def training(t):
    header("TRAINING DYNAMICS","FRAME 392")
    title(t,89,208,"Which errors persist during training?",73)
    # Both 16 × 16 blocks are reused in the histogram and local fits.
    crop = (385,110,925,610)
    im.paste(pic("pred").crop(crop).resize((648,600)),(94,319))
    for i,(x,y,c,name) in enumerate(PATCHES):
        mark_patch(94+(x-crop[0])*1.2,319+(y-crop[1])*1.2,19.2,c,name)
        start = 836+522*i
        text(start+233,350,["A   Ordinary errors","B   Extreme errors"][i],44,c,"bold","c")
        early = training_map(i,False)
        late = training_map(i,True)
        for k in (0,1):
            xx = start+241*k
            im.paste(early,(xx,433))
            if k:
                w = round(224*ease((t-.85-.08*i)/1.25))
                if w:
                    im.paste(late.crop((0,0,w,224)),(xx,433))
                if 0<w<224:
                    box(xx+w-2,433,4,224,LIME)
            text(xx+112,712,["Before","After"][k],39,PALE,"regular","c")
        title(t,start+232,856,["Decrease","Persist"][i],62,c,"bold",2.15+.22*i,"c")

@lru_cache(2)
def patch_data(i):
    x,y,c,_ = PATCHES[i]
    r = residuals()[y:y+16,x:x+16].ravel()
    # Each original pixel has one unique slot in a four-unit-wide bin.
    bins = (r//4).astype(int)
    count = np.zeros(36,int)
    ranks = np.zeros_like(bins)
    for j in np.argsort(r):
        k = bins[j]
        ranks[j] = count[k]
        count[k] += 1
    assert len(r)==256 and count.sum()==256
    return r,bins,ranks

def matrix(i,x,y,pitch,t=1):
    c = PATCHES[i][2]
    r = patch_data(i)[0]
    for j,val in enumerate(r):
        col = tone((15,35,53), c, .12+.88*(min(1,val/105))**.53)
        col = tone(INK,col, t)
        box(x+pitch*(j%16),y+pitch*(j//16),pitch-1,pitch-1,col)

def patches(t):
    header("LOCAL ERRORS","FRAME 392")
    title(t,89,205,"Two patches on the same frame",76)
    x0,y0 = 94,317
    # A fixed 640 x 360 crop at 1.75x, without stretching the patch boxes.
    src = (350,172,990,532)
    u = ease((t-.25)/.95)
    crop = Image.blend(pic("pred").crop(src),heatmap().crop(src),.88*u)
    im.paste(crop.resize((1120,630)),(x0,y0))
    for i,(x,y,c,name) in enumerate(PATCHES):
        xx = x0+(x-src[0])*1.75
        yy = y0+(y-src[1])*1.75
        q = enter(t,.66+.35*i,.75)
        if q>0:
            mark_patch(xx,yy,28,c,name,q)
        px,py = 1515,318+330*i
        text(1397,py+143,name,77,c,"bold","c",q)
        matrix(i,px,py,18,q)
        border(px-7,py-7,300,300,c,4,25)

def histogram(t):
    header("ERROR DISTRIBUTIONS","16 × 16 PIXELS PER PATCH")
    # One square per pixel. The vertical packing has the same bin size in both rows.
    k = ease((t-3.28)/.45)
    text(89,204,"Similar median errors",75,PAPER,"bold",a=1-k)
    text(89,204,"A longer tail in patch B",75,PAPER,"bold",a=k)
    title(t,1815,204,"7.7× at the 95th percentile",46,CORAL,"semi",3.68,"r")
    x0 = 516
    step = 36
    for i,(_,_,c,name) in enumerate(PATCHES):
        y = 324+335*i
        bottom = y+230
        text(120,y+117,name,72,c,"bold","c")
        matrix(i,193,y,15)
        r,bins,ranks = patch_data(i)
        for mark in range(0,145,24):
            xx = x0+mark*step/4
            line(xx,y-6,xx,bottom,GRID,1)
            if i==1:
                text(xx,bottom+42,str(mark),32,PALE,"mono","c")
        line(x0,bottom,x0+36*step,bottom,MUTED,2)
        # Translate the measured pixels into a dot histogram. No generated observations.
        for j,(bin_id,rank) in enumerate(zip(bins,ranks)):
            v = ease((t-.038*(j%16)-.016*(j//16)-.10*i)/.95)
            if v==0:
                continue
            startx = 200+15*(j%16)
            starty = y+7+15*(j//16)
            ex = x0+bin_id*step+5+(rank%4)*8
            ey = bottom-6-(rank//4)*7.25
            px = startx+(ex-startx)*v
            py = starty+(ey-starty)*v-60*sin(pi*v)
            box(px-3,py-3,6,6,tone(INK,c,min(1,4*v)))
        median,p95 = np.percentile(r,[50,95])
        for j,val in enumerate((median,p95)):
            q = (1-k)*enter(t,1.55,.52) if j==0 else k
            if q<=0:
                continue
            xx = x0+val*step/4
            col = tone(GRID,PAPER,q)
            line(xx,y-4,xx,bottom,col,3)
            dx = xx+53
            line(xx,y+18,dx-12,y+18,col,3)
            text(dx,y+18,("Median" if j==0 else "95th percentile"),39,PALE,"semi",a=q)
            text(dx,y+95,f"{val:.1f}",70,c,"bold",a=q)
    text(1164,1007,"RGB error magnitude  r  (8-bit RGB)",37,PALE,"semi","c")


def stroke(xx,yy,c,width=6):
    """Draw a smooth plot in subpixel coordinates, without rasterizing the text."""
    points = np.rint(np.column_stack((xx,yy))*16).astype(np.int32)
    arr = np.array(im)
    cv.polylines(arr,[points],False,c,width,cv.LINE_AA,4)
    im.paste(Image.fromarray(arr))

def key(x,y,s,c,a=1):
    if a>0:
        line(x,y,x+51,y,tone(GRID,c,a),8)
        text(x+72,y,s,47,c,"semi",a=a)

def distribution(t,mode):
    # Distribution at a vector e, not the density of the scalar radius.
    # Both models have isotropic scatter theta I_3. Only the ordinate changes.
    header(["ERROR MODELS","NEGATIVE LOG-LIKELIHOOD","GRADIENT MAGNITUDE"][mode],
           "MODEL EXAMPLE    θ = 1    ν = 4")
    title(t,89,205,["How likely are extreme errors?","How does the loss penalize extreme errors?",
                    "How do extreme errors influence training?"][mode],73)
    L,R,T,B = 872,1793,389,854
    yname = ("Relative density  p(e) / p(0)   ·   log scale",
             "Loss above the minimum","Gradient magnitude")[mode]
    text(L,319,yname,38,PALE,"semi")
    def yval(d):
        if mode==0:
            return T+(B-T)*d/(8*np.log(10))
        return B-(B-T)*d/(18 if mode==1 else 6)
    labels = [["1","10⁻²","10⁻⁴","10⁻⁶","10⁻⁸"],["18","12","6","0"],["6","4","2","0"]][mode]
    for i,s in enumerate(labels):
        yy = T+(B-T)*i/(len(labels)-1)
        line(L,yy,R,yy,GRID if i+1<len(labels) else MUTED,2)
        text(L-21,yy,s,32,PALE,"regular","r")
    for tick in (0,2,4,6):
        x = L+tick*(R-L)/6
        line(x,T,x,B,GRID,1)
        text(x,B+39,str(tick),34,PALE,"mono","c")
    text((L+R)/2,977,"RGB error magnitude  r",39,PALE,"semi","c")
    length = ease(t/1.38) if mode==0 else 1
    second = ease((t-1.5)/1.4) if mode==0 else 1
    key(96,367,"Gaussian",ICE)
    key(96,455,"Student’s t",LIME,enter(t,1.49) if mode==0 else 1)
    if mode==0:
        title(t,91,630,"A heavier tail",62,LIME,"bold",2.42)
        title(t,93,722,"assigns more density",49,PAPER,"semi",2.55)
        title(t,93,793,"to extreme errors.",49,PAPER,"semi",2.68)
        cursor = 6*ease((t-2.66)/2.42)
    elif mode==1:
        title(t,87,615,"L = −log p(e)",78,PAPER,"math",.1)
        title(t,93,759,"Higher density means",47,PALE,"semi",.34)
        title(t,93,828,"a smaller penalty.",47,PALE,"semi",.46)
        cursor = 6-1.62*ease((t-.4)/1.54)
        title(t,93,952,"Slope = gradient magnitude",41,ICE,"semi",1.61)
    else:
        title(t,90,580,"g(r) =",56,PAPER,"math",.15)
        text(464,540,"(ν + 3) r",56,LIME,"math","c",enter(t,.18))
        line(302,584,630,584,tone(INK,LIME,enter(t,.18)),3)
        text(464,631,"νθ + r²",56,LIME,"math","c",enter(t,.18))
        title(t,91,774,"Beyond the peak,",50,PAPER,"semi",1.1)
        title(t,91,849,"the gradient falls.",50,LIME,"semi",1.22)
        cursor = 2*ease(t/1.49)+4*ease((t-2.27)/2.67)
    def value(r,student):
        if mode==2:
            return 7*r/(4+r*r) if student else r
        return 3.5*np.log1p(r*r/4) if student else r*r*.5
    if cursor>.01:
        x = L+cursor*(R-L)/6
        line(x,T,x,B,MUTED,3)
    for j,(color,progress) in enumerate(((ICE,length),(LIME,second))):
        if progress<=0:
            continue
        r = np.linspace(0,6*progress,640)
        stroke(L+r*(R-L)/6,yval(value(r,j)),color,8)
        if cursor>0:
            y = yval(value(cursor,j))
            if mode==1 and t>1.52:
                d = enter(t,1.52,.84)*.93
                slope = 7*cursor/(4+cursor**2) if j else cursor
                dx = d*(R-L)/6
                dy = d*slope*(B-T)/18
                line(x-dx,y+dy,x+dx,y-dy,PAPER,4)
            dot(x,y,16,INK)
            dot(x,y,11,color)
    if mode==2 and t>1.36:
        x,y = L+(R-L)/3,yval(1.75)
        dot(x,y,10,LIME)
        text(x,y-61,"Peak",37,LIME,"bold","c",enter(t,1.36))

@lru_cache(2)
def fit_local(i):
    """Reproduce the detached 24-candidate teacher in the paper's theta I_3 notation."""
    from math import lgamma
    q = patch_data(i)[0][None,:]**2
    nu = np.geomspace(.5,30,24)[:,None]
    theta = q.mean()/3
    for _ in range(16):
        theta = np.maximum(.255**2, ((nu+3)*q/(nu+q/theta)).mean(1,keepdims=True)/3)
    gamma_term = np.array([lgamma(v/2)-lgamma((v+3)/2) for v in nu[:,0]])
    loss = gamma_term+(1.5*np.log(nu*np.pi*theta)+.5*(nu+3)*np.log1p(q/(nu*theta))).mean(1)
    best = int(np.argmin(loss))
    return float(theta[best,0]),float(nu[best,0])

def teacher(t):
    header("STATISTICAL TEACHER","TRAINING ONLY")
    title(t,89,205,"Fit a Student’s t distribution to each patch",70)
    # A cross-section of the gradient surface as the tail parameter varies.
    # The fixed scale here is independent of the two measured teacher fits at left.
    arr = np.array(im)
    r = np.linspace(0,8,290)
    for i in range(83,-1,-1):
        z = i/83
        v = .75+z*14
        h = (v+3)*r/(v+r*r)
        x = 1010+85*r+135*z
        y = 854-216*z-132*h+5*r
        p = np.rint(np.column_stack((x,y))*8).astype(np.int32)
        poly = np.vstack([p,[p[-1,0],920*8],[p[0,0],920*8]]).astype(np.int32)
        cv.fillPoly(arr,[poly],INK,shift=3)
        highlight = np.exp(-((z-(1-ease((t-.8)/3)))/.075)**2)
        c = tone(tone((153,78,58),(40,132,169),z),LIME,highlight*.9)
        cv.polylines(arr,[p],False,c,2,cv.LINE_AA,3)
    im.paste(Image.fromarray(arr))
    text(1412,331,"Gradient at fixed scale  θ = 1",42,PALE,"semi","c")
    text(1388,961,"Error  r",38,PALE,"semi","c")
    text(971,652,"ν",57,PAPER,"math","c")
    line(958,778,1065,572,MUTED,3)
    draw.polygon([(1065,572),(1044,590),(1062,599)],fill=MUTED)
    for x,s in [(449,"Scale  θ"),(753,"DoF  ν")]:
        text(x,347,s,42,PALE,"semi","c")
    for i,(_,_,c,name) in enumerate(PATCHES):
        y = 493+i*220
        text(115,y,name,56,c,"bold","c")
        matrix(i,171,y-80,10)
        theta,nu = fit_local(i)
        for j,value in enumerate((theta,nu)):
            title(t,[449,753][j],y,f"{value:.2f}",55,c,"bold",.35+.32*j+.31*i,"c")
    title(t,91,916,"Smaller ν gives a heavier tail.",49,LIME,"semi",1.25)

@lru_cache(2)
def head_map(key):
    with np.load(HERE/"motion"/"skater-heads.npz") as data:
        a = np.log(data[key])
    lo,hi = np.percentile(a,[1,99])
    values = np.uint8(np.clip((a-lo)/(hi-lo),0,1)*255)
    colors = cv.applyColorMap(values, cv.COLORMAP_MAGMA if key=="theta" else cv.COLORMAP_VIRIDIS)
    return Image.fromarray(cv.cvtColor(colors,cv.COLOR_BGR2RGB)).resize((294,151),Image.Resampling.BILINEAR)

def pipeline(t):
    header("STATISTICAL PARAMETER DISTILLATION" if t<3.68 else "INFERENCE","RIFE")
    # Show the skater inputs, aligned output and maps from the same checkpoint.
    hide = ease((t-3.38)/.67)
    top = round(438+90*hide)
    y0=top-112
    left,right = 92,1334
    text(90,201,"Two heads learn from the teacher",71,PAPER,"bold",a=1-hide)
    text(90,201,"Only the backbone runs at inference",71,PAPER,"bold",a=hide)
    for i,key in enumerate((384,400)):
        im.paste(frame(key,260,139,1.28,(.55,.54)),(left+12+i*138,y0+71-i*65))
        draw.rectangle((left+12+i*138-2,y0+71-i*65-2,left+12+i*138+261,y0+71-i*65+140),outline=PAPER,width=3)
    text(302,top+167,"Input frames",40,PALE,"semi","c")
    for x,r in [(537,729),(1134,1310)]:
        line(x,top,r-9,top,MUTED,4)
        draw.polygon([(r,top),(r-20,top-13),(r-20,top+13)],fill=ICE)
        dot(x+round(((t*.78)%1)*(r-22-x)),top,7,ICE)
    draw.rounded_rectangle((755,top-98,1109,top+98),radius=24,fill=(19,55,72),outline=ICE,width=3)
    text(932,top-29,"RIFE",61,PAPER,"bold","c")
    text(932,top+43,"backbone",38,PALE,"regular","c")
    im.paste(frame("pred",411,216,1.28,(.55,.54)),(right+35,top-108))
    text(1574,top+167,"Predicted frame",40,PALE,"semi","c")
    if hide<1:
        start = im.copy()
        for i,(x,key,name,c) in enumerate([(345,"theta","Scale  θ",ICE),
                                          (1045,"nu","Degrees of freedom  ν",LIME)]):
            q = enter(t,.38+.25*i,.8)
            line(932,top+100,932,646,MUTED,4)
            line(932,646,932+(x+239-932)*q,646,MUTED,4)
            line(x+239,646,x+239,646+54*q,MUTED,4)
            if q>0:
                a = head_map(key)
                im.paste(a,(x+92,716),Image.new("L",a.size,int(q*255)))
                text(x+239,927,name,44,c,"semi","c",q)
        canvas(Image.blend(start,im,1-hide))
    if hide:
        text(932,836,"10.07 M parameters",63,LIME,"bold","c",hide)


@lru_cache(None)
def terrain():
    r = residuals()[130:618,246:1090]
    return cv.resize(r,(485,100),interpolation=cv.INTER_AREA)**.75

def question(t):
    # Tilt the measured error field into a relief plot. Heights stay constant.
    a = np.array(im)
    h = terrain()
    s,z = np.meshgrid(np.linspace(-1,1,h.shape[1]),np.linspace(0,1,h.shape[0]))
    angle = .19-.14*t
    u = s*1200*cos(angle) - (z-.5)*760*sin(angle)
    d = s*1200*sin(angle) + (z-.5)*760*cos(angle)
    scale = 1/(1-d/3800)
    x = 960+u*scale
    y = 883+(.56*d-10.1*h)*scale
    pts = np.rint(np.stack((x,y),axis=-1)*8).astype(np.int32)
    for i,p in enumerate(pts):
        f = np.exp(-((i-(-10+125*t/2.4))/9)**2)
        c = tone(tone(ICE,(23,61,83),i/100),LIME,f)
        poly = np.vstack([p,[p[-1,0],8*H],[p[0,0],8*H]]).astype(np.int32)
        cv.fillPoly(a,[poly],INK,shift=3)
        cv.polylines(a,[p],False,c,1,cv.LINE_AA,3)
    canvas(Image.fromarray(a))
    title(t,90,188,"Should extreme errors",108,PAPER,"bold")
    title(t,90,324,"dominate training?",110,LIME,"bold",.1)

def result(t,upper):
    # Source motion before the freeze comes from the same skateboard sequence.
    if upper and t<1.2:
        canvas(frame(362+round(t*FPS)))
        im.paste(INK,(0,0,W,H),shade(False))
        header("REFERENCE SEQUENCE","SNU-FILM-L   /   EXTREME")
        return
    header("VISUAL COMPARISON","FRAME 392")
    ox,oy = (630,223) if upper else (495,535)
    title(t if not upper else t-1.2,89,212,"Raised arm" if upper else "Skateboard and ramp",70)
    u = ease(((t-1.2) if upper else t)/1.06)
    height = (455 if upper else 370) - (177 if upper else 87)*u
    ycenter = min(720-height/2,oy)
    for i,(key,name) in enumerate([("rife","RIFE"),("pred","Ours"),("gt","Ground truth")]):
        x,y = 94+588*i,329
        cut = frame(key,556,506,720/height,(ox/1280,ycenter/720))
        im.paste(cut,(x,y))
        text(x+278,922,name,51,LIME if i==1 else PAPER,"bold","c")
        if i==1:
            border(x-4,y-4,563,513,LIME,5,48)
    # A thumbnail locates the crops on frame 392 without changing the comparison.
    im.paste(pic("gt").resize((288,162)),(1537,127))
    w = height*556/506
    border(1537+(ox-w/2)*.225,127+(ycenter-height/2)*.225,w*.225,height*.225,LIME,3,12)

def performance(t):
    header("BENCHMARKS","TABLES I AND II")
    title(t,79,344,"12 / 12",177,LIME,"bold")
    title(t,92,534,"Highest PSNR",64,PAPER,"bold",.15)
    title(t,94,636,"across all test settings",46,PALE,"regular",.27)
    text(825,205,"PSNR gain over retrained RIFE",52,PAPER,"bold")
    label(827,297,"LARGE-MOTION SUBSETS",PALE,sz=32)
    label(1825,297,"dB",PALE,"r",36)
    rows = [("X-Test-L  2K",1.02),("X-Test-L  4K",1.76),
            ("SNU-FILM-L  Hard",1.84),("SNU-FILM-L  Extreme",1.85),
            ("Xiph-L  2K",1.84),("Xiph-L  4K",2.21)]
    for i,(name,gain) in enumerate(rows):
        y = 409+i*102
        q = enter(t,.23+.13*i,1.62)
        text(825,y,name,36,PALE,"semi")
        box(1215,y-15,467,30,GRID)
        box(1215,y-15,round(203*gain*q),30,LIME if i==5 else ICE)
        text(1826,y,f"+{gain:.2f}",39,PAPER,"mono","r",q)

def ending(n):
    # Index locally from the cut. Never advance the source with a global film index.
    t = n/FPS
    a = frame(393+min(n,91))
    fade = ease((t-.99)/1.13)
    canvas(Image.blend(a,bg(),fade))
    if t>1.4:
        title(t,960,366,"Student’s t",146,LIME,"bold",1.55,"c")
        title(t,960,554,"Uncertainty Loss for Frame Interpolation",68,PAPER,"semi",1.73,"c")
        title(t,960,736,"Balancing ordinary and extreme errors during training",45,PALE,"regular",1.98,"c")
    if t>4.37:
        canvas(Image.blend(im,Image.new("RGB",(W,H)),ease((t-4.37)/.39)))

# Times are on the original score's 0.6 s beat grid, except the first freeze at frame 384.
SHOTS = [
    (0,opening), (2,triptych), (4.8,pixelerror), (9,training), (13.8,question),
    (16.2,patches), (19.8,histogram), (26.4,lambda t: distribution(t,0)),
    (32.4,lambda t: distribution(t,1)), (36,lambda t: distribution(t,2)),
    (42,teacher), (46.8,pipeline), (52.8,lambda t: result(t,True)),
    (57.6,lambda t: result(t,False)), (61.8,performance), (67.2,ending)
]

def render(n):
    start,scene = next((s,f) for s,f in reversed(SHOTS) if n>=round(s*FPS))
    k = n-round(start*FPS)
    canvas()
    if scene in (opening,ending):
        scene(k)
    else:
        scene(k/FPS)
    return im

def contact_sheet():
    times = [1.3,4.3,8.0,12.6,15.18,19,20.8,22.6,25.3,31.5,35,41.2,
             45.1,49.2,52,55.9,60.7,65.4,68.4,70.8]
    out = Image.new("RGB",(4*480,5*270))
    for i,ts in enumerate(times):
        out.paste(render(round(ts*FPS)).resize((480,270)),(i%4*480,i//4*270))
    out.save(HERE/"overview-storyboard.jpg",quality=95,subsampling=0)

def encode(executable):
    OUTPUTS.mkdir(exist_ok=True)
    tmp = OUTPUTS/"Student_t_Overview.rendering.mp4"
    video = OUTPUTS/"Student_t_Overview.mp4"
    # Raw RGB avoids the former JPEG intermediate. Add IDRs at all chapter cuts.
    keyframes = ",".join(str(s) for s,_ in SHOTS)
    cmd = [executable,"-hide_banner","-loglevel","error","-y","-f","rawvideo",
           "-pixel_format","rgb24","-s","1920x1080","-framerate","25","-i","-",
           "-i",str(HERE/"score.wav"),"-c:v","libx264","-preset","medium",
           "-crf","16","-threads","8","-vf","scale=out_color_matrix=bt709,format=yuv420p",
           "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
           "-g","50","-force_key_frames",keyframes,"-c:a","aac","-b:a","192k",
           "-af","volume=-2dB","-movflags","+faststart","-metadata",
           "title=Student’s t Uncertainty Loss for Frame Interpolation",str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(round(FPS*DURATION)):
            proc.stdin.write(render(n).tobytes())
            if n%150==0:
                print(f"{n//FPS:02d} / {DURATION} s",flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg could not finish the film.")
    tmp.replace(video)
    opening(0,poster=True)
    im.save(ASSETS/"overview-poster.jpg",quality=93,subsampling=0)
    print(video,flush=True)

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render",action="store_true")
    parser.add_argument("--ffmpeg")
    args = parser.parse_args()
    if args.render:
        if not args.ffmpeg:
            import imageio_ffmpeg
            args.ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        encode(args.ffmpeg)
    else:
        contact_sheet()

