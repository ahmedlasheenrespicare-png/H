"""Closing message with the approved character and logo on a stationary background."""
import math,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe();bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype('float32');yy,xx=np.ogrid[:H,:W]
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 v=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-v)+img[y0-y:y1-y,x0-x:x1-x]*v
def fit(im,a,w,h):
 z=min(w/im.shape[1],h/im.shape[0]);wh=(max(1,round(im.shape[1]*z)),max(1,round(im.shape[0]*z)));return cv2.resize(im,wh),cv2.resize(a,wh)
im=cv2.resize(cv2.imread('character_poses/07_connection.png'),(512,640));mask=np.zeros((640,512),np.uint8);cv2.grabCut(im,mask,(6,8,500,624),None,None,6,cv2.GC_INIT_WITH_RECT)
a=np.where((mask==1)|(mask==3),255,0).astype('uint8');_,lab,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(lab==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0);x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));person,pa=fit(im[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255,320,410)
logo=cv2.imread('deliverables/logo_clean_transparent.png',cv2.IMREAD_UNCHANGED);x,y,w,h=cv2.boundingRect(cv2.findNonZero(logo[:,:,3]));logo,la=fit(logo[y:y+h,x:x+w,:3],logo[y:y+h,x:x+w,3].astype('float32')/255,145,190)
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,color):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(r.reshape(s));b=f.getbbox(v);im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),v,font=f,fill=color);q=np.asarray(im);return cv2.cvtColor(q[:,:,:3],cv2.COLOR_RGB2BGR),q[:,:,3].astype('float32')/255
first,fa=text('عشان تفضل قريب من',60,(250,250,246,255));key,ka=text('الأصــوات',106,(32,203,199,255));last,lsa=text('اللي تهمك',78,(250,250,246,255))
a8=np.uint8(ka*255);runs=[];start=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  f=np.where(a8[:,x-1]>127)[0]
  if x-start>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-start,start,x-1))
  start=x
if not runs:raise RuntimeError('Missing kashida for الأصوات')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)));cut=(best[1]+best[2])//2;extra_max=max(0,610-key.shape[1])
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-ss','15.35','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','3.0','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene7_closing_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(3*FPS):
  t=n/FPS;out=bg.copy()
  # Quiet warm illumination, with no path or frame surrounding the text or logo.
  a=np.exp(-((xx-360)**2/(2*330**2)+(yy-920)**2/(2*400**2))).astype('float32')*ease(t/.6);out+=a[:,:,None]*np.array([1,7,12],np.float32)
  v=ease((t-.08)/.35);blend(out,person,pa,360-person.shape[1]//2,1130-person.shape[0]+2*math.sin(t*1.5),v)
  v=ease((t-.15)/.36);blend(out,first,fa,360-first.shape[1]//2,310+18*(1-v),v)
  v=ease((t-.56)/.75);extra=round(extra_max*v);word=np.concatenate((key[:,:cut],np.repeat(key[:,cut:cut+1],extra,axis=1),key[:,cut:]),axis=1);a=np.concatenate((ka[:,:cut],np.repeat(ka[:,cut:cut+1],extra,axis=1),ka[:,cut:]),axis=1)
  visible=round(word.shape[0]*ease((t-.55)/.45))
  if visible:blend(out,word[-visible:],a[-visible:],360-word.shape[1]//2,525-visible,v)
  v=ease((t-1.18)/.4);blend(out,last,lsa,360-last.shape[1]//2,565+15*(1-v),v)
  # The brand appears after the phrase, with one clipped, subtle sweep.
  v=ease((t-1.55)/.45);lx=360-logo.shape[1]//2;ly=60;blend(out,logo,la,lx,ly,v)
  sweep=np.exp(-((np.arange(logo.shape[1])-(t-1.85)*230)/18)**2)[None,:]*la*v
  out[ly:ly+logo.shape[0],lx:lx+logo.shape[1]]+=sweep[:,:,None]*np.array([20,28,32],np.float32)
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
