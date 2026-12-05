"""First-phrase portrait preview using the user's landscape video and original narration.
The landscape picture stays whole; the surrounding soft background is derived from it.
This does not modify or synchronize the original character's mouth.
"""
import os,math,subprocess,cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe()
# Provide the user-supplied video via PRESENTER_VIDEO when re-rendering.
source=os.environ.get('PRESENTER_VIDEO','/tmp/arena-coding-uploads/b_عايزك_تعمل_شخصيه_كرت.mp4.txt')
cap=cv2.VideoCapture(source);srcfps=cap.get(cv2.CAP_PROP_FPS);count=cap.get(cv2.CAP_PROP_FRAME_COUNT);assert srcfps>0 and count>0
logo=cv2.imread('deliverables/logo_clean_transparent.png',cv2.IMREAD_UNCHANGED);x,y,w,h=cv2.boundingRect(cv2.findNonZero(logo[:,:,3]));logo=logo[y:y+h,x:x+w];alpha=logo[:,:,3].astype(np.float32)/255;z=min(110/w,150/h);size=(round(w*z),round(h*z));logo_a=cv2.resize(alpha,size);logo=cv2.resize(logo[:,:,:3],size)
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,rgba):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');s=get_display(r.reshape(s));b=f.getbbox(s);im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(im).text((12-b[0],12-b[1]),s,font=f,fill=rgba);a=np.asarray(im);return cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2BGR),a[:,:,3].astype('float32')/255
head,ha=text('الصوت',100,(250,249,243,255));key,ka=text('بيفــرق',108,(44,211,203,255));sub=[text(s,70,(250,249,243,255)) for s in ['في','كل','لحظة']]
a8=np.uint8(ka*255);runs=[];st=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  f=np.where(a8[:,x-1]>127)[0]
  if x-st>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-st,st,x-1))
  st=x
if not runs:raise RuntimeError('Missing flat kashida column')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)));cut=(best[1]+best[2])//2;maxextra=max(0,610-key.shape[1])
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 k=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-k)+img[y0-y:y1-y,x0-x:x1-x]*k
def shadowtext(out,im,a,x,y,opacity):
 # Small soft shadow on the text only, no text panel or border.
 blend(out,np.zeros_like(im),cv2.GaussianBlur(a,(0,0),4),x+2,y+4,.55*opacity)
 blend(out,im,a,x,y,opacity)
raw=subprocess.run([ff,'-v','error','-i','sound_journey_cartoon.mp4','-t','3.6','-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],capture_output=True,check=True).stdout;samples=np.frombuffer(raw,dtype='<f4');levels=[]
for n in range(round(FPS*3.6)):
 b=samples[n*16000//FPS:(n+1)*16000//FPS];levels.append(float(np.sqrt(np.mean(b*b))) if len(b) else 0)
levels=np.convolve(levels,np.ones(5)/5,mode='same');levels=np.clip(levels/max(.001,np.percentile(levels,90)),0,1)
# Full landscape footage is presented across the vertical canvas, not centre-cropped.
mask=np.ones((405,1,1),np.float32);fade=35;mask[:fade]=np.linspace(0,1,fade)[:,None,None];mask[-fade:]=np.linspace(1,0,fade)[:,None,None]
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','3.6','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','presenter_first_phrase_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE);current=-1;frame=None
try:
 for n in range(round(3.6*FPS)):
  t=n/FPS;target=int(t*srcfps)
  while current<target:
   ok,im=cap.read()
   if not ok:raise RuntimeError('Presenter video ended unexpectedly')
   current+=1;frame=im
  # Blurred, dim extension preserves the entire 16:9 image, face and gestures.
  crop=frame[:,437:842];back=cv2.resize(crop,(W,H));back=cv2.GaussianBlur(back,(0,0),40).astype('float32')*.32
  front=cv2.resize(frame,(720,405)).astype('float32');yvideo=215
  back[yvideo:yvideo+405]=back[yvideo:yvideo+405]*(1-mask)+front*mask
  blend(back,logo,logo_a,575,45)
  v=ease((t-.38)/.27);shift=55*ease((t-1.05)/.6);dt=max(0,t-.55);scale=1+.06*math.exp(-dt*7)*math.sin(dt*21) if t>=.55 else 1
  tw,th=round(head.shape[1]*scale),round(head.shape[0]*scale);hi=cv2.resize(head,(tw,th));al=cv2.resize(ha,(tw,th));hx=360+shift-tw//2;hy=700
  # Voice-reactive sound bars on both sides of the opening word.
  wave=np.zeros((H,W,3),np.uint8)
  for direction in (-1,1):
   origin=hx-14 if direction<0 else hx+tw+14;span=min(130,origin-15 if direction<0 else W-15-origin)
   for k in range(0,max(0,int(span)),8):
    xx=round(origin+direction*k);envelope=math.sin(math.pi*(k+8)/(span+12))**.75;beat=.35+.65*(.5+.5*math.sin(t*8+k*.2));height=2+round(21*envelope*(.3+.7*levels[min(n,len(levels)-1)])*beat)
    cv2.line(wave,(xx,hy+th//2-height),(xx,hy+th//2+height),(175,200,10),2,cv2.LINE_AA)
  back+=wave.astype('float32')*v*.9
  shadowtext(back,hi,al,hx,hy,v)
  progress=ease((t-1.05)/.75);extra=round(maxextra*progress)
  im=np.concatenate((key[:,:cut],np.repeat(key[:,cut:cut+1],extra,axis=1),key[:,cut:]),axis=1);a=np.concatenate((ka[:,:cut],np.repeat(ka[:,cut:cut+1],extra,axis=1),ka[:,cut:]),axis=1)
  vis=round(im.shape[0]*ease((t-1.05)/.38))
  if vis:shadowtext(back,im[-vis:],a[-vis:],360-im.shape[1]//2,905-vis,progress)
  widths=[v[0].shape[1] for v in sub];right=360+(sum(widths)+12)//2
  for j,(im,a) in enumerate(sub):
   right-=im.shape[1];v=ease((t-2.05-j*.15)/.25);shadowtext(back,im,a,right,945+15*(1-v),v);right-=6
  p.stdin.write(np.clip(back,0,255).astype('uint8').tobytes())
finally:cap.release();p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
