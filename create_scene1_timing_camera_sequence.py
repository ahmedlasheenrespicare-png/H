"""Three-second, typography-preserving, animated kashida reveal."""
import math,subprocess,wave
import cv2,numpy as np,imageio_ffmpeg
W,H,FPS=720,1280,60
src=cv2.imread('scene1_existing.png'); assert src is not None
# Pick only pixels belonging to the original rendered glyphs.
def extract(rect):
 x0,y0,x1,y1=rect;crop=src[y0:y1,x0:x1];v=np.max(crop,axis=2).astype('float32')
 alpha=np.clip((v-45)/110,0,1);alpha[v<60]=0
 return (x0,y0,crop.copy(),alpha)
parts={
 'top':extract((355,445,558,516)), 'dash':extract((125,457,220,493)),
 'key':extract((35,516,690,636)),
 'fee':extract((320,644,410,711)), 'kol':extract((240,644,319,711)), 'lahza':extract((120,644,239,711)),
}
# Only the letters are inpainted; their original pixels are used in the overlays.
inpaint=np.zeros((H,W),np.uint8)
for x,y,img,a in parts.values():
 h,w=a.shape;inpaint[y:y+h,x:x+w]=np.maximum(inpaint[y:y+h,x:x+w],(a>.08).astype('uint8')*255)
inpaint=cv2.dilate(inpaint,np.ones((3,3),np.uint8));cv2.rectangle(inpaint,(408,700),(560,884),255,-1);cv2.rectangle(inpaint,(105,785),(315,1160),255,-1)
background=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H),interpolation=cv2.INTER_AREA)
# Original-style white ceramic ear without baked-in wave arcs.
ear=cv2.resize(cv2.imread('assets/ear_no_arcs.png'),(512,512));m=np.zeros((512,512),np.uint8);cv2.grabCut(ear,m,(25,25,462,462),None,None,6,cv2.GC_INIT_WITH_RECT)
a=np.where((m==1)|(m==3),255,0).astype('uint8');cnt,labels,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));ear=cv2.resize(ear[y:y+h,x:x+w],(100,145));ear_a=cv2.resize(a[y:y+h,x:x+w],(100,145)).astype('float32')/255
# Two approved character illustrations, cleaned and composited independently.
poses=[]
for name in ('01_sound.png','03_reassurance.png'):
 img=cv2.resize(cv2.imread('character_poses/'+name),(512,640));mask=np.zeros((640,512),np.uint8)
 cv2.grabCut(img,mask,(8,8,496,624),None,None,5,cv2.GC_INIT_WITH_RECT)
 am=np.where((mask==1)|(mask==3),255,0).astype('uint8');count,lab,st,_=cv2.connectedComponentsWithStats(am,8)
 am=np.where(lab==1+np.argmax(st[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');am=cv2.GaussianBlur(am,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(am));img=img[y:y+h,x:x+w];am=am[y:y+h,x:x+w]
 scale=min(180/w,340/h);nw,nh=round(w*scale),round(h*scale)
 poses.append((cv2.resize(img,(nw,nh)),cv2.resize(am,(nw,nh)).astype('float32')/255))
# Subtle synthetic static, a short pulse and a restrained sparkle under the narration.
rate=48000;duration=4.25;clock=np.arange(round(rate*duration))/rate
rng=np.random.default_rng(874);fx=np.zeros_like(clock)
static_env=np.clip((.77-clock)/.6,0,1)*np.clip(clock/.04,0,1);fx+=rng.standard_normal(len(clock))*.12*static_env
u=np.maximum(clock-1.7,0);fx+=.35*np.sin(2*np.pi*(105*u-38*u*u))*np.exp(-u*11)*(clock>=1.7)
u=np.maximum(clock-1.55,0);fx+=.08*np.sin(2*np.pi*1280*u)*np.exp(-u*12)*(clock>=1.55)
u=np.maximum(clock-.60,0);fx+=.16*np.sin(2*np.pi*76*u)*np.exp(-u*16)*(clock>=.60)
with wave.open('/tmp/opening_soft_fx.wav','wb') as sound:
 sound.setnchannels(1);sound.setsampwidth(2);sound.setframerate(rate);sound.writeframes((np.clip(fx,-1,1)*32767).astype('<i2').tobytes())
# Fetch the following scene frames for a continuous directional slide.
cap=cv2.VideoCapture('sound_journey_cartoon.mp4');cap.set(cv2.CAP_PROP_POS_MSEC,3650);next_frames=[]
for _ in range(26):
 ok,im=cap.read()
 if not ok:break
 next_frames.append(im)
cap.release()
# Derive a soft envelope from the actual narration for responsive glow.
ff=imageio_ffmpeg.get_ffmpeg_exe()
raw=subprocess.run([ff,'-v','error','-i','sound_journey_cartoon.mp4','-t','4.25','-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],stdout=subprocess.PIPE,check=True).stdout
voice=np.frombuffer(raw,dtype='<f4');levels=[]
for q in range(round(4.25*FPS)):
 chunk=voice[q*16000//FPS:(q+1)*16000//FPS];levels.append(float(np.sqrt(np.mean(chunk*chunk))) if len(chunk) else 0)
levels=np.convolve(np.asarray(levels),np.ones(7)/7,mode='same');levels=np.clip(levels/max(.001,np.percentile(levels,90)),0,1)
cx,cy=477,783; yy,xx=np.ogrid[:H,:W];dist=np.sqrt((xx-cx)**2+(yy-cy)**2).astype('float32');rmax=dist.max()+80
ff=imageio_ffmpeg.get_ffmpeg_exe();p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','sound_journey_cartoon.mp4','-i','/tmp/opening_soft_fx.wav','-filter_complex','[1:a]volume=0.92[voice];[2:a]volume=0.14[fx];[voice][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]','-map','0:v','-map','[a]','-t','4.25','-vf','scale=2160:3840:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene1_timing_camera_sequence.mp4'],stdin=subprocess.PIPE)
def ease(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def put(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 aa=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dest=dst[y0:y1,x0:x1];dest[:]=dest*(1-aa)+img[y0-y:y1-y,x0-x:x1-x]*aa

def draw_ear(dst,t):
 scale=1 if t<1.7 else (1+.19*ease((t-1.7)/.1) if t<1.8 else 1.19-.19*ease((t-1.8)/.3))
 ew,eh=round(100*scale*(1-.025*math.sin(t*.9))),round(145*scale);floating=round(7*math.sin(t*1.8))
 im=cv2.resize(ear,(ew,eh));alpha=cv2.resize(ear_a,(ew,eh))
 # Approximate a mild orbit by a tiny shear, not a true 3D rotation.
 shear=.035*math.sin(t*.9);mat=np.float32([[1,shear,-shear*eh/2],[0,1,0]])
 im=cv2.warpAffine(im,mat,(ew,eh),borderValue=0);alpha=cv2.warpAffine(alpha,mat,(ew,eh),borderValue=0)
 put(dst,im,alpha,cx-ew//2,cy-eh//2+floating,ease((t-1.50)/.18))
def draw_character(dst,t):
 p=ease((t-1.75)/.55)
 for i,(im,alpha) in enumerate(poses):
  opacity=(1-p) if i==0 else p
  put(dst,im,alpha,205-im.shape[1]//2,1128-im.shape[0],opacity)
def original_text(dst):
 for x,y,im,a in parts.values():put(dst,im,a,x,y)
def focus_layer(im,a,t):
 amount=ease((t-2.05)/.24)*(1-ease((t-2.55)/.25))
 if amount<.01:return im,a
 blurred=cv2.GaussianBlur(im,(0,0),2.4);mask=cv2.GaussianBlur(a,(0,0),2.4)
 return cv2.addWeighted(im,1-amount,blurred,amount,0),a*(1-amount)+mask*amount

def active_text(dst,t):
 x,y,im,a=parts['top'];im,a=focus_layer(im,a,t);v=ease((t-.48)/.20)
 if v>0:put(dst,im,a,x-round(96*(1-ease((t-1.0)/.5))),y+round((1-v)*-20),v)
 # Extend only the straight joining stroke; its adjoining glyphs keep original proportions.
 v=ease((t-1.0)/.60);x,y,im,a=parts['key'];remove=round(250*(1-v));cut=225
 if v>0:
  left=np.concatenate((im[:,:cut],im[:,cut+remove:]),axis=1);ma=np.concatenate((a[:,:cut],a[:,cut+remove:]),axis=1)
  left,ma=focus_layer(left,ma,t);put(dst,left,ma,x+remove,y,v)
  # A moving bright sheen is restricted to cyan glyph pixels.
  if t>1.35:
   patch=dst[y:y+im.shape[0],x:x+im.shape[1]]; beam=np.exp(-((np.arange(im.shape[1])-(t-1.35)*350)/45)**2)[None,:,None]
   patch+=beam*a[:,:,None]*np.array([38,40,28],np.float32)
 for j,name in enumerate(('fee','kol','lahza')):
  x,y,im,a=parts[name];im,a=focus_layer(im,a,t);v=ease((t-2.05-j*.13)/.25)
  if v>0:
   # The crop boundary remains fixed while each word slides upward into it.
   offset=round(22*(1-v));aa=a.copy();aa[aa.shape[0]-offset:]=0 if offset else aa[aa.shape[0]:]
   put(dst,im,aa,x,y+offset,v)
try:
 for n in range(round(FPS*4.25)):
  t=n/FPS;depth_shift=4*math.sin(t*.8);moving_bg=cv2.warpAffine(background,np.float32([[1,0,depth_shift],[0,1,-depth_shift*.35]]),(W,H),borderMode=cv2.BORDER_REFLECT)
  clean=moving_bg.astype('float32').copy();draw_ear(clean,t);draw_character(clean,t);active_text(clean,t)
  # Symmetrical sound bars flank the existing flat word, never covering the glyphs.
  if t>=.48:
   wave=np.zeros((H,W,3),np.uint8);strength=levels[min(n,len(levels)-1)];appearance=ease((t-.48)/.25)
   for start,end,peak in ((110,350,287),(560,710,620)):
    for k,x in enumerate(range(start,end,9)):
     envelope=math.exp(-((x-peak)/38)**2); beat=.30+.70*(.5+.5*math.sin(t*8+k*1.7))
     height=2+appearance*(1.0+30*envelope*(.3+.7*strength)*beat)
     shade=int((120+105*envelope)*appearance)
     cv2.line(wave,(x,round(480-height)),(x,round(480+height)),(shade,shade,0),2,cv2.LINE_AA)
   clean+=wave.astype('float32')*.9+cv2.GaussianBlur(wave,(0,0),4).astype('float32')*.45
  old=moving_bg.astype('float32').copy();draw_ear(old,t);draw_character(old,0);active_text(old,t) # Words enter sequentially in monochrome.
  gray=cv2.cvtColor(np.clip(old,0,255).astype('uint8'),cv2.COLOR_BGR2GRAY);gray=cv2.GaussianBlur(gray,(0,0),2.8)
  gray=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR).astype('float32')*.75+60
  rng=np.random.default_rng(min(n,47)*83+4)
  for _ in range(8):
   y0=int(rng.integers(440,705));h=int(rng.integers(2,13));gray[y0:y0+h]=np.roll(gray[y0:y0+h],int(rng.integers(-45,46)),axis=1)
  strength=1-.35*ease(t/.8);gray+=rng.normal(0,5*strength,(H,W,1)).astype('float32');gray[::4]*=.90
  if t<1.7:frame=gray
  else:
   progress=ease((t-1.7)/.50);radius=progress*rmax;reveal=np.clip((radius-dist)/22+.5,0,1)[:,:,None]
   frame=gray*(1-reveal)+clean*reveal
   flash=math.exp(-(t-1.7)*8)*np.exp(-(dist**2)/(2*85**2));delta=np.abs(dist-radius);fade=math.sin(math.pi*progress)**.7 if progress<1 else 0
   frame+=flash[:,:,None]*np.array([110,90,5],np.float32)+np.exp(-delta/18)[:,:,None]*fade*np.array([45,58,10],np.float32)+np.exp(-(delta/3)**2)[:,:,None]*fade*np.array([165,145,25],np.float32)
   # Sound arcs begin together with the kashida; glow follows the recorded voice envelope.
   if t>=1.7:
    overlay=np.zeros((H,W,3),np.uint8);level=levels[min(n,len(levels)-1)];floating=round(7*math.sin(t*1.8))
    for k in range(3):
     pulse=.5+.5*math.sin((t-1.7)*5-k*.8);intensity=int(90+100*pulse+55*level)
     cv2.ellipse(overlay,(cx+17,cy+floating),(55+18*k,68+14*k),0,-45,45,(intensity,intensity,0),2,cv2.LINE_AA)
    overlay=overlay.astype('float32');frame+=(overlay+cv2.GaussianBlur(overlay,(0,0),7)*(.5+.6*level))*min(1,(t-1.7)*4)
   # The last wave curves into a temporary smile-shaped stroke during transition.
   if 2.8<t<3.55:
    v=ease((t-2.8)/.65);ang=np.linspace(-.75,.75,50);u=np.linspace(-1,1,50)
    xa=cx+17+90*np.cos(ang);ya=cy+7*math.sin(t*1.8)+98*np.sin(ang)
    xb=cx+u*95;yb=cy+48+44*(1-u*u)
    curve=np.stack(((1-v)*xa+v*xb,(1-v)*ya+v*yb),axis=1).astype('int32')
    overlay=np.zeros((H,W,3),np.uint8);cv2.polylines(overlay,[curve],False,(220,220,0),4,cv2.LINE_AA)
    opacity=min(1,(t-2.8)*8)*max(0,min(1,(3.55-t)*4))
    frame+=(overlay.astype('float32')+cv2.GaussianBlur(overlay,(0,0),8)*.7)*opacity
  # First approach the character, then track left during the kashida, then approach the ear.
  approach=ease(t/.75);tracking=ease((t-1.0)/.6);ear_focus=ease((t-2.05)/.4)
  zoom=1+.018*approach+.012*ear_focus;cw=int(W/zoom);ch=int(H/zoom)
  maxx=W-cw;maxy=H-ch
  x0=round(maxx*(.15+.55*ear_focus-.12*tracking*(1-ear_focus)));y0=round(maxy*(.75-.15*ear_focus))
  x0=max(0,min(maxx,x0));y0=max(0,min(maxy,y0))
  out=cv2.resize(np.clip(frame,0,255).astype('uint8')[y0:y0+ch,x0:x0+cw],(W,H))
  # Three-frame low-intensity bounce as the first word lands.
  if .60<=t<.65:
   shake=[-2,2,-1][min(2,int((t-.60)*FPS))]
   out=cv2.warpAffine(out,np.float32([[1,0,shake],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
  if t>=2.90 and next_frames:
   # Second circular reveal replaces the directional cut and shows the next shot.
   progress=ease((t-2.90)/.8);radius=progress*rmax
   following=next_frames[min(len(next_frames)-1,int((t-2.90)*24))].astype('float32')
   # Gentle warm lift, weighted toward shadows to keep type legible.
   lum=np.mean(following,axis=2);shadows=np.clip(1-lum/150,0,1)[:,:,None]
   following=np.clip(following*1.07+shadows*np.array([1,5,14],np.float32),0,255)
   alpha=np.clip((radius-dist)/22+.5,0,1)[:,:,None]
   out=out.astype('float32')*(1-alpha)+following*alpha
   if progress<1:
    edge=np.exp(-(np.abs(dist-radius)/4)**2)*math.sin(math.pi*progress)**.6
    out+=edge[:,:,None]*np.array([170,150,20],np.float32)
   out=np.clip(out,0,255).astype('uint8')
  p.stdin.write(out.tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
