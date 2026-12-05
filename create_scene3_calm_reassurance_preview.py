"""A calm reassurance scene: settling wave, undistorted kashida and warm pulse."""
import cv2,numpy as np,math,subprocess
from PIL import Image,ImageDraw,ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import imageio_ffmpeg
W,H,FPS=720,1280,60;ff=imageio_ffmpeg.get_ffmpeg_exe()
bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype('float32')
yy,xx=np.ogrid[:H,:W]; warm=np.exp(-((xx-580)**2/(2*260**2)+(yy-900)**2/(2*460**2))).astype('float32')
bg+=warm[:,:,None]*np.array([4,19,37],np.float32)
cap=cv2.VideoCapture('scene2_laughter_motion_preview.mp4');cap.set(cv2.CAP_PROP_POS_MSEC,2700);ok,previous=cap.read();cap.release();assert ok
previous=cv2.resize(previous,(W,H)).astype('float32')
# Segment referenced images without inventing a new persona.
def cut_image(path,size,rect):
 im=cv2.resize(cv2.imread(path),size);h,w=im.shape[:2];mask=np.zeros((h,w),np.uint8);cv2.grabCut(im,mask,rect,None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==1)|(mask==3),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 return im,a
person,pa=cut_image('character_poses/03_reassurance.png',(512,640),(8,8,496,624));n,lab,st,_=cv2.connectedComponentsWithStats((pa>128).astype('uint8'),8);pa=np.where(lab==1+np.argmax(st[1:,cv2.CC_STAT_AREA]),pa,0).astype('uint8')
x,y,w,h=cv2.boundingRect(cv2.findNonZero(pa));person=person[y:y+h,x:x+w];pa=pa[y:y+h,x:x+w]
scale=min(220/w,450/h);person=cv2.resize(person,(round(w*scale),round(h*scale)));pa=cv2.resize(pa,(person.shape[1],person.shape[0])).astype('float32')/255
icon,ia=cut_image('icon_previews/ceramic_03_reassurance.png',(512,512),(20,20,472,472))
# Keep the two largest separate components: the face and the floating heart.
_,lab,stats,_=cv2.connectedComponentsWithStats((ia>128).astype('uint8'),8)
ids=np.argsort(stats[1:,cv2.CC_STAT_AREA])[::-1]+1
face_mask=cv2.GaussianBlur(np.where(lab==ids[0],255,0).astype('uint8'),(3,3),0)
heart_id=next(i for i in ids if 180<stats[i,cv2.CC_STAT_TOP]<300 and stats[i,cv2.CC_STAT_AREA]>500)
heart_mask=cv2.GaussianBlur(np.where(lab==heart_id,255,0).astype('uint8'),(3,3),0)
def tight(im,a):
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return im[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255
face,fa=tight(icon,face_mask);heart,ha=tight(icon,heart_mask);face=cv2.resize(face,(220,245));fa=cv2.resize(fa,(220,245));heart=cv2.resize(heart,(70,66));ha=cv2.resize(ha,(70,66))
# Prepare flat, accurate Arabic shapes in the selected Cairo weight.
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def ar(s):return get_display(r.reshape(s))
f=ImageFont.truetype('fonts/Cairo-Variable.ttf',106);f.set_variation_by_name('Black')
def text_image(text,colour):
 b=f.getbbox(ar(text));im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),ar(text),font=f,fill=colour)
 v=np.array(im);return cv2.cvtColor(v[:,:,:3],cv2.COLOR_RGB2BGR),v[:,:,3].astype('float32')/255
white,wa=text_image('لكلمة',(250,250,246,255));key,ka=text_image('بتطمــنك',(32,203,199,255))
# Avoid stretching any letter: only reduce overly long text to the safe width.
if key.shape[1]>620:
 k=620/key.shape[1];key=cv2.resize(key,(620,int(key.shape[0]*k)));ka=cv2.resize(ka,(key.shape[1],key.shape[0]))
# Locate a truly flat kashida slice. Letter bodies are never horizontally scaled.
a8=(ka*255).astype('uint8');runs=[];start=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  col=a8[:,x-1];filled=np.where(col>127)[0]
  if x-start>3 and 2<len(filled)<30 and filled[-1]-filled[0]+1==len(filled):runs.append((x-start,start,x-1))
  start=x
if not runs:raise RuntimeError('No flat kashida stroke found')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)))
cut=(best[1]+best[2])//2
extra_max=max(0,610-key.shape[1]);stroke_y=int(np.mean(np.where(a8[:,cut]>127)[0]))
raw=subprocess.run([ff,'-v','error','-ss','5.45','-i','sound_journey_cartoon.mp4','-t','3.8','-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],stdout=subprocess.PIPE,check=True).stdout
samples=np.frombuffer(raw,dtype='<f4');env=[]
for n in range(FPS*3):
 a=samples[n*16000//FPS:(n+1)*16000//FPS];env.append(float(np.sqrt(np.mean(a*a))) if len(a) else 0)
env=np.convolve(env,np.ones(7)/7,mode='same');env=np.clip(env/max(.001,np.percentile(env,90)),0,1)
def ease(z):z=max(0,min(1,z));return z*z*(3-2*z)
def blend(dst,img,alpha,x,y,opacity=1):
 x=int(x);y=int(y);h,w=alpha.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 a=alpha[y0-y:y1-y,x0-x:x1-x,None]*opacity;dest=dst[y0:y1,x0:x1];dest[:]=dest*(1-a)+img[y0-y:y1-y,x0-x:x1-x]*a
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-ss','5.45','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','3.8','-vf','scale=2160:3840:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene3_calm_reassurance_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(round(3.8*FPS)):
  t=n/FPS;out=bg.copy()
  # Soft breathing is a small positional animation of the illustration, not 3D rigging.
  breathe=3*math.sin(t*2.0);x=140;y=760+round(breathe);blend(out,person,pa,x,y)
  # The upper region gently tilts about the neckline while the lower body remains fixed.
  head_h=max(1,int(person.shape[0]*.25));head=person[:head_h];head_a=pa[:head_h]
  mat=cv2.getRotationMatrix2D((head.shape[1]/2,head_h*.93),1.2*math.sin(t*1.8),1)
  hpic=cv2.warpAffine(head,mat,(head.shape[1],head_h),borderMode=cv2.BORDER_CONSTANT);halpha=cv2.warpAffine(head_a,mat,(head.shape[1],head_h),borderMode=cv2.BORDER_CONSTANT)
  blend(out,hpic,halpha,x,y)
  # Elastic bounce once, followed by a stable icon and an independent heart pulse.
  entry=ease((t-.25)/.28);bounce=1+.12*math.exp(-max(0,t-.48)*8)*math.sin(max(0,t-.48)*22) if t>=.48 else .75+.25*entry
  fw,fh=max(1,round(220*bounce)),max(1,round(245*bounce));blend(out,cv2.resize(face,(fw,fh)),cv2.resize(fa,(fw,fh)),490-fw//2,865-fh//2,entry)
  pulse=1+.11*env[min(n,len(env)-1)]+.035*math.sin(t*4);hw,hh=round(70*pulse),round(66*pulse);hx,hy=490,850
  glow=np.exp(-((xx-hx)**2+(yy-hy)**2)/(2*65**2)).astype('float32')*entry;out+=glow[:,:,None]*np.array([1,14,26],np.float32)
  blend(out,cv2.resize(heart,(hw,hh)),cv2.resize(ha,(hw,hh)),hx-hw//2,hy-hh//2,entry)
  for j in range(3):
   phase=(t*.35+j*.29)%1;px=hx+[-32,9,37][j];py=int(hy-25-75*phase);radius=2+int(j==1)
   cv2.circle(out,(px,py),radius,(30,155,220),-1,cv2.LINE_AA)
  # Elastic headline then upward reveal of the turquoise keyword.
  v=ease((t-.4)/.25);scale=(.86+.14*v)*(1+.06*math.exp(-max(0,t-.65)*9)*math.sin(max(0,t-.65)*22) if t>=.65 else 1)
  tw,th=max(1,round(white.shape[1]*scale)),max(1,round(white.shape[0]*scale));blend(out,cv2.resize(white,(tw,th)),cv2.resize(wa,(tw,th)),360-tw//2,250,v)
  # Extend only a flat kashida column, while letters keep their original shape.
  progress=ease((t-.68)/1.05);extra=round(extra_max*progress)
  stroke=np.repeat(key[:,cut:cut+1],extra,axis=1);stroke_a=np.repeat(ka[:,cut:cut+1],extra,axis=1)
  word=np.concatenate((key[:,:cut],stroke,key[:,cut:]),axis=1)
  alpha=np.concatenate((ka[:,:cut],stroke_a,ka[:,cut:]),axis=1)
  xword=360-word.shape[1]//2;yword=555-word.shape[0]
  # A warm, restrained single pulse behind the word, after its settling.
  pulse=math.sin(math.pi*np.clip((t-1.7)/1.2,0,1))**2 if 1.7<t<2.9 else 0
  if pulse>0:
   mask=np.zeros((H,W),np.float32);mask[yword:yword+alpha.shape[0],xword:xword+alpha.shape[1]]=alpha
   glow=cv2.GaussianBlur(mask,(0,0),22)*pulse
   out+=glow[:,:,None]*np.array([5,58,95],np.float32)
  # Start slightly out of focus; sharpen smoothly without moving whole letters.
  appear=ease((t-.64)/.95);sigma=max(.01,10*(1-appear))
  softened=cv2.GaussianBlur(alpha,(0,0),sigma) if sigma>.1 else alpha
  blend(out,word,softened,xword,yword,appear)
  # The wave settles onto the same horizontal position as the joining stroke.
  wave_fade=ease((t-.38)/.25)*(1-ease((t-1.25)/.62))
  if wave_fade>0:
   width=160+extra;cx=xword+cut+extra//2;base=yword+stroke_y
   xs=np.linspace(cx-width/2,cx+width/2,130);u=np.linspace(0,1,len(xs))
   amplitude=24*(1-ease((t-.55)/1.15))
   ys=base+amplitude*np.sin(u*math.pi*10)*np.sin(math.pi*u)
   pts=np.stack((xs,ys),axis=1).astype('int32');layer=np.zeros((H,W,3),np.uint8)
   cv2.polylines(layer,[pts],False,(200,205,10),3,cv2.LINE_AA)
   out+=layer.astype('float32')*wave_fade*.7+cv2.GaussianBlur(layer,(0,0),7).astype('float32')*wave_fade*.5
  # Gentle camera drift toward the character, while keeping text inside safe margins.
  z=1+.015*ease(t/3);cw=int(W/z);ch=int(H/z);x0=int((W-cw)*.3);y0=int((H-ch)*.7)
  frame=cv2.resize(np.clip(out,0,255).astype('uint8')[y0:y0+ch,x0:x0+cw],(W,H))
  p.stdin.write(frame.tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
