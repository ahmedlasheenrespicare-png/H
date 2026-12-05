"""A different concept: cinematic illustrated life moments, with the original narration.
Images are stills with a subtle camera move; a persistent brand logo stays at top right.
"""
import math,subprocess,cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe()
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def cover(path):
 im=cv2.imread(path);h,w=im.shape[:2];z=max(W/w,H/h);im=cv2.resize(im,(round(w*z),round(h*z)));y=(im.shape[0]-H)//2;x=(im.shape[1]-W)//2;return im[y:y+H,x:x+W]
images=[cover('assets/story_connection.png'),cover('assets/story_laughter.png'),cover('assets/story_care.png')]
# A soft tonal gradient leaves the people visible and helps the Arabic remain readable.
veil=np.clip(1-np.arange(H,dtype=np.float32)/520,0,1)[:,None,None]*.17
for i in range(len(images)):images[i]=(images[i]*(1-veil)+np.array([239,246,249],np.float32)*veil).astype('uint8')
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 k=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-k)+img[y0-y:y1-y,x0-x:x1-x]*k
logo=cv2.imread('deliverables/logo_clean_transparent.png',cv2.IMREAD_UNCHANGED);x,y,w,h=cv2.boundingRect(cv2.findNonZero(logo[:,:,3]));logo=logo[y:y+h,x:x+w];a=logo[:,:,3].astype('float32')/255;scale=min(115/w,140/h);wh=(round(w*scale),round(h*scale));loga=cv2.resize(a,wh);logo=cv2.resize(logo[:,:,:3],wh);logo[:]=[64,60,18]
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,rgba):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(r.reshape(s));b=f.getbbox(v);im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),v,font=f,fill=rgba);v=np.array(im);im=cv2.cvtColor(v[:,:,:3],cv2.COLOR_RGB2BGR);a=v[:,:,3].astype('float32')/255
 if im.shape[1]>640:
  k=640/im.shape[1];size=(640,round(im.shape[0]*k));im=cv2.resize(im,size);a=cv2.resize(a,size)
 return im,a
phrases=[('الصوت','بيفــرق','في كل لحظة'),('من ضحكة','بتحــبها',''),('لكلمة','بتطمــنك',''),('كل تفصيلة','تســتاهل','تسمعها'),('في سيلا تون بنقدم','حلــول سمعية','متنوعة'),('وصيانة','وبــرمجة','للسماعات'),('عشان تفضل قريب من','الأصــوات','اللي تهمك')]
data=[]
for top,key,bottom in phrases:
 topi,topa=text(top,68 if len(top)>15 else 82,(31,54,55,255))
 # Keep an equal breathing space for animated sound bars on both sides.
 if topi.shape[1]>460:
  z=460/topi.shape[1];size=(460,round(topi.shape[0]*z));topi=cv2.resize(topi,size);topa=cv2.resize(topa,size)
 word,ka=text(key,102,(0,128,122,255));foot,fa=text(bottom,67,(31,54,55,255)) if bottom else (None,None)
 a8=np.uint8(ka*255);runs=[];start=0
 for x in range(1,a8.shape[1]):
  if not np.array_equal(a8[:,x],a8[:,x-1]):
   f=np.where(a8[:,x-1]>127)[0]
   if x-start>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-start,start,x-1))
   start=x
 if not runs:raise RuntimeError('No flat joining stroke: '+key)
 best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-word.shape[1]/2)));pos=(best[1]+best[2])//2
 data.append((topi,topa,word,ka,foot,fa,pos))
starts=[0,3.656,5.447,7.312,9.14,11.187,14.624,18.292];pic=[0,1,0,0,2,2,0]
# Derive a smooth per-frame energy envelope from the same recording, not invented beats.
raw=subprocess.run([ff,'-v','error','-i','sound_journey_cartoon.mp4','-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],capture_output=True,check=True).stdout
samples=np.frombuffer(raw,dtype='<f4');levels=[]
for j in range(round(18.292*FPS)):
 chunk=samples[j*16000//FPS:(j+1)*16000//FPS];levels.append(float(np.sqrt(np.mean(chunk*chunk))) if len(chunk) else 0.)
levels=np.convolve(levels,np.ones(5)/5,mode='same');levels=np.clip(levels/max(.001,np.percentile(levels,90)),0,1)
def draw_bars(frame,left,width,baseline,when,volume,opacity):
 layer=np.zeros((H,W,3),np.uint8)
 for direction in (-1,1):
  origin=left-14 if direction<0 else left+width+14
  space=(origin-15) if direction<0 else (W-15-origin)
  span=max(0,min(115,space))
  for k in range(0,int(span),8):
   x=round(origin+direction*k);envelope=math.sin(math.pi*(k+8)/(span+12))**.75
   beat=.35+.65*(.5+.5*math.sin(when*8+k*.18))
   h=2+round(19*envelope*(.3+.7*volume)*beat)
   cv2.line(layer,(x,baseline-h),(x,baseline+h),(110,135,0),2,cv2.LINE_AA)
 a=(layer.max(axis=2).astype(np.float32)/135).clip(0,1)*opacity*.76
 frame[:]=frame*(1-a[:,:,None])+np.array([110,135,0],np.float32)*a[:,:,None]
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','18.292','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','human_moments_soundwaves_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(round(18.292*FPS)):
  t=n/FPS;idx=max(i for i in range(7) if t>=starts[i]);local=t-starts[idx];remain=starts[idx+1]-t
  # One full-bleed illustration per moment, with very gentle 2D camera drift.
  src=images[pic[idx]];z=1+.025*ease(local/max(.1,starts[idx+1]-starts[idx]));cw=round(W/z);ch=round(H/z);x=(W-cw)//2;y=(H-ch)//2
  frame=cv2.resize(src[y:y+ch,x:x+cw],(W,H)).astype(np.float32)
  if idx>0 and local<.32 and pic[idx]!=pic[idx-1]:
   v=ease(local/.32);frame=images[pic[idx-1]].astype(np.float32)*(1-v)+frame*v
  opacity=ease(local/.22)*(ease(remain/.22) if idx<6 else 1)
  # Persistent brand identity, anchored to the same position across all moments.
  blend(frame,logo,loga,575,35,1)
  top,ta,key,ka,bottom,ba,stroke=data[idx]
  # Asymmetric, short kinetic titles live in the clean wall area above the story.
  y0=185;top_x=(W-top.shape[1])//2
  v=ease((local-(.4 if idx==0 else .12))/.3);title_x=top_x+round(10*(1-v))
  draw_bars(frame,title_x,top.shape[1],y0+top.shape[0]//2,t,levels[min(n,len(levels)-1)],v*opacity)
  blend(frame,top,ta,title_x,y0,v*opacity)
  start=.85 if idx==0 else .36;progress=ease((local-start)/.65);extra=round(min(120,max(0,620-key.shape[1]))*progress)
  word=np.concatenate((key[:,:stroke],np.repeat(key[:,stroke:stroke+1],extra,axis=1),key[:,stroke:]),axis=1)
  alpha=np.concatenate((ka[:,:stroke],np.repeat(ka[:,stroke:stroke+1],extra,axis=1),ka[:,stroke:]),axis=1)
  v=ease((local-start)/.4);visible=round(word.shape[0]*v);x=55 if idx in (0,2,4,6) else W-55-word.shape[1]
  if visible:blend(frame,word[-visible:],alpha[-visible:],x,y0+214-visible,v*opacity)
  if bottom is not None:
   v=ease((local-(1.65 if idx==0 else .82))/.3);x=W-55-bottom.shape[1] if idx in (0,2,4,6) else 55
   blend(frame,bottom,ba,x,y0+234+12*(1-v),v*opacity)
  p.stdin.write(np.clip(frame,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
