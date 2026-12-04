"""Three-second typography-safe 2.5D recreation of the requested opening treatment."""
import math, subprocess
import cv2, numpy as np, imageio_ffmpeg
W,H,FPS=720,1280,30
ff=imageio_ffmpeg.get_ffmpeg_exe();src='scene1_existing.png';original='sound_journey_cartoon.mp4'
base=cv2.imread(src); assert base is not None and base.shape[:2]==(H,W)
# Erase the baked-in ear and its arcs, leaving all original Arabic glyphs untouched.
mask=np.zeros((H,W),np.uint8);cv2.rectangle(mask,(408,700),(560,884),255,-1)
base=cv2.inpaint(base,mask,12,cv2.INPAINT_TELEA)
# Isolate a 3D-style ear without arcs from the freshly generated asset.
ear=cv2.resize(cv2.imread('assets/ear_no_arcs.png'),(512,512));m=np.zeros((512,512),np.uint8)
cv2.grabCut(ear,m,(25,25,462,462),None,None,6,cv2.GC_INIT_WITH_RECT)
a=np.where((m==1)|(m==3),255,0).astype('uint8')
count,labels,stats,_=cv2.connectedComponentsWithStats(a,8);largest=1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);a=np.where(labels==largest,255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));ear=ear[y:y+h,x:x+w];a=a[y:y+h,x:x+w]
# Dimension matches the placement of the existing icon; maintain proportions.
ear=cv2.resize(ear,(100,145),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(100,145),interpolation=cv2.INTER_AREA)
cx,cy=477,783; yy,xx=np.ogrid[:H,:W];dist=np.sqrt((xx-cx)**2+(yy-cy)**2).astype('float32');maxr=float(dist.max()+70)
# Slow animated specular sheen is confined to the original turquoise word.
wordmask=((base[:,:,0]>100)&(base[:,:,1]>100)&(base[:,:,2]<120)).astype(np.float32)
wordmask[:515]=0;wordmask[632:]=0
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i',original,'-map','0:v','-map','1:a','-t','3','-vf','scale=2160:3840:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene1_precise_glitch_4k.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
def ease(z):
 z=max(0.,min(1.,z));return z*z*(3-2*z)
def draw_ear(frame,t):
 # Fast overshoot settles without deforming the ceramic image.
 if t<.8: scale=1
 elif t<.97:scale=1+.19*ease((t-.8)/.17)
 elif t<1.25:scale=1.19-.19*ease((t-.97)/.28)
 else:scale=1
 ew,eh=round(100*scale),round(145*scale); im=cv2.resize(ear,(ew,eh));alpha=cv2.resize(a,(ew,eh)).astype('float32')[:,:,None]/255
 x0=cx-ew//2;y0=cy-eh//2;cut=frame[y0:y0+eh,x0:x0+ew];cut[:]=cut*(1-alpha)+im.astype('float32')*alpha
try:
 for n in range(FPS*3):
  t=n/FPS; clean=base.astype('float32').copy();draw_ear(clean,t)
  # Grey noise and fragmented typographic band. Stable seed makes freeze reproducible.
  rng=np.random.default_rng(min(n,23)*171+3)
  gray=cv2.cvtColor(np.clip(clean,0,255).astype('uint8'),cv2.COLOR_BGR2GRAY)
  gray=cv2.GaussianBlur(gray,(0,0),2.7);old=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR).astype('float32')*.74+60
  for _ in range(8):
   y0=int(rng.integers(460,640));height=int(rng.integers(2,13));shift=int(rng.integers(-45,46))
   old[y0:y0+height]=np.roll(old[y0:y0+height],shift,axis=1)
  for _ in range(4):
   y0=int(rng.integers(0,H-6));height=int(rng.integers(1,5));old[y0:y0+height]=np.roll(old[y0:y0+height],int(rng.integers(-35,36)),axis=1)
  old+=rng.normal(0,5,(H,W,1)).astype('float32');old[::4]*=.85
  if t<.8: frame=old
  else:
   progress=ease((t-.8)/.8);radius=progress*maxr
   reveal=np.clip((radius-dist)/22+.5,0,1)[:,:,None]
   frame=old*(1-reveal)+clean*reveal
   # Bright, short-lived ear flash and a wavefront.
   flash=math.exp(-max(0,t-.8)*8)*np.exp(-(dist**2)/(2*90**2))
   delta=np.abs(dist-radius);fade=math.sin(math.pi*progress)**.7 if progress<1 else 0
   glow=np.exp(-delta/20)*fade;edge=np.exp(-(delta/3)**2)*fade
   frame+=flash[:,:,None]*np.array([110,95,5],np.float32)+glow[:,:,None]*np.array([65,70,10],np.float32)+edge[:,:,None]*np.array([155,140,25],np.float32)
   if t>=1.45:
    arcs=np.zeros((H,W,3),np.uint8)
    for k in range(3):
     intensity=int(125+100*(.5+.5*math.sin((t-1.45)*5-k*.8)))
     cv2.ellipse(arcs,(cx+17,cy),(55+18*k,68+14*k),0,-45,45,(intensity,intensity,0),2,cv2.LINE_AA)
    frame+=arcs.astype('float32')*min(1,(t-1.45)*3)
    beam=np.exp(-((xx-(t-1.5)*360-20)/45)**2)*wordmask
    frame+=beam[:,:,None]*np.array([50,55,38],np.float32)
  # A subtle full-frame camera push; no AI modification to glyph shapes.
  zoom=1+.012*t/3; cw=int(W/zoom);ch=int(H/zoom);x0=(W-cw)//2;y0=(H-ch)//2
  out=cv2.resize(np.clip(frame,0,255).astype('uint8')[y0:y0+ch,x0:x0+cw],(W,H),interpolation=cv2.INTER_LINEAR)
  p.stdin.write(out.tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg render failed')
