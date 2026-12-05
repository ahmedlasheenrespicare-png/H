"""Independent service scene: fixed room and illustrated maintenance/programming assets."""
import math,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe();bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype('float32')
yy,xx=np.ogrid[:H,:W]
def cut(path,size,rect):
 im=cv2.resize(cv2.imread(path),size);m=np.zeros(im.shape[:2],np.uint8);cv2.grabCut(im,m,rect,None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((m==1)|(m==3),255,0).astype('uint8');_,lab,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(lab==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return im[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255
def fit(im,a,w,h):
 z=min(w/im.shape[1],h/im.shape[0]);wh=(max(1,round(im.shape[1]*z)),max(1,round(im.shape[0]*z)));return cv2.resize(im,wh),cv2.resize(a,wh)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 v=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-v)+img[y0-y:y1-y,x0-x:x1-x]*v
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
person,pa=cut('character_poses/06_service.png',(512,640),(8,8,496,624));person,pa=fit(person,pa,195,385)
gear,ga=cut('icon_previews/ceramic_06_service.png',(512,512),(20,20,472,472));gear,ga=fit(gear,ga,225,225)
# Same in-ear illustration that concluded the previous scene.
im=cv2.resize(cv2.imread('assets/hearing_in_ear_concept.png'),(704,384));v=im.max(axis=2).astype('float32');a=np.clip((v-65)/35,0,1)
_,labels,stats,_=cv2.connectedComponentsWithStats((a>.5).astype('uint8'),8);keep=labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);a*=cv2.GaussianBlur(keep.astype('float32'),(3,3),0)
x,y,w,h=cv2.boundingRect(cv2.findNonZero((a>.1).astype('uint8')));device,da=fit(im[y:y+h,x:x+w],a[y:y+h,x:x+w],130,150)
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,color):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(r.reshape(s));b=f.getbbox(v);im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),v,font=f,fill=color);q=np.asarray(im);return cv2.cvtColor(q[:,:,:3],cv2.COLOR_RGB2BGR),q[:,:,3].astype('float32')/255
white,wa=text('وصيانة',106,(250,250,246,255));key,ka=text('وبــرمجة',106,(32,203,199,255));bottom,ba=text('للسماعات',78,(250,250,246,255))
a8=np.uint8(ka*255);runs=[];start=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  f=np.where(a8[:,x-1]>127)[0]
  if x-start>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-start,start,x-1))
  start=x
if not runs:raise RuntimeError('Missing flat kashida stroke')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)));stroke=(best[1]+best[2])//2;maxextra=max(0,610-key.shape[1])
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-ss','11.187','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','3.5','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene6_service_brisk_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(round(3.5*FPS)):
  t=n/FPS;out=bg.copy();shift=ease((t-.2)/.65)
  # Same device: settle from the previous frame into a smaller position.
  scale=2-shift;dw,dh=round(device.shape[1]*scale),round(device.shape[0]*scale)
  cx=360+5*shift;cy=860+70*shift
  blend(out,cv2.resize(device,(dw,dh)),cv2.resize(da,(dw,dh)),cx-dw//2,cy-dh//2)
  appear=ease((t-.28)/.38);blend(out,person,pa,140,1120-person.shape[0]+2*math.sin(t*1.8),appear)
  # The illustrated gear contains the adjustment sliders; rotation is subtle 2D motion.
  entry=ease((t-.6)/.38);angle=2*math.sin(t*1.6)*entry
  mat=cv2.getRotationMatrix2D((gear.shape[1]/2,gear.shape[0]/2),angle,1)
  g=cv2.warpAffine(gear,mat,(gear.shape[1],gear.shape[0]));g_alpha=cv2.warpAffine(ga,mat,(gear.shape[1],gear.shape[0]))
  glow=np.exp(-((xx-550)**2+(yy-865)**2)/(2*110**2)).astype('float32')*entry
  out+=glow[:,:,None]*np.array([6,14,5],np.float32)
  blend(out,g,g_alpha,550-gear.shape[1]//2,865-gear.shape[0]//2,entry)
  for j in range(3):
   phase=(t*.35+j*.3)%1;cv2.circle(out,(int(495+j*50),int(735-45*phase)),2,(28,155,220),-1,cv2.LINE_AA)
  v=ease((t-.3)/.32);blend(out,white,wa,360-white.shape[1]//2,245+20*(1-v),v)
  v=ease((t-.8)/.85);extra=round(maxextra*v);word=np.concatenate((key[:,:stroke],np.repeat(key[:,stroke:stroke+1],extra,axis=1),key[:,stroke:]),axis=1)
  a=np.concatenate((ka[:,:stroke],np.repeat(ka[:,stroke:stroke+1],extra,axis=1),ka[:,stroke:]),axis=1);vis=round(word.shape[0]*ease((t-.8)/.46))
  if vis:blend(out,word[-vis:],a[-vis:],360-word.shape[1]//2,515-vis,v)
  v=ease((t-1.05)/.4);blend(out,bottom,ba,360-bottom.shape[1]//2,565+15*(1-v),v)
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
