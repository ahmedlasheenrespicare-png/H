"""Approximate 2.5D orbit: glass cards revolve around a segmented speaker.
Cards pass behind the person through the rear semicircle and in front through the foreground semicircle at approximate phrase boundaries.
Requires MediaPipe 0.10.21, opencv-contrib-python-headless, Pillow and imageio-ffmpeg.
"""
import os,math,tempfile,subprocess
import cv2,numpy as np,mediapipe as mp,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
ff=imageio_ffmpeg.get_ffmpeg_exe();source='presenter_full_logo_only.mp4';prev='presenter_timed_behind_kashida.mp4';output='presenter_scene2_behind_front.mp4'
a=cv2.VideoCapture(source);b=cv2.VideoCapture(prev);fps=a.get(cv2.CAP_PROP_FPS);W=int(a.get(3));H=int(a.get(4));count=int(a.get(7));font='fonts/Cairo-Variable.ttf'
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});words=[('من ضحكة','بتحــبها'),('لكلمة','بتطمــنك'),('كل','تفصــيلة')];CW,CH=350,155

def label(t1,t2):
 im=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(im)
 for s,y,size,col in [(t1,10,41,(255,255,255,255)),(t2,55,50,(36,220,210,255))]:
  f=ImageFont.truetype(font,size);f.set_variation_by_name('Black');s=get_display(r.reshape(s));bb=d.textbbox((0,0),s,font=f);d.text(((CW-(bb[2]-bb[0]))//2-bb[0],y-bb[1]),s,font=f,fill=col,stroke_width=1,stroke_fill=(0,0,0,115))
 arr=np.asarray(im);return cv2.cvtColor(arr[:,:,:3],cv2.COLOR_RGB2BGR),arr[:,:,3].astype('float32')/255
labels=[label(*s) for s in words]
raw=subprocess.run([ff,'-v','error','-i',source,'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],capture_output=True,check=True).stdout;audio=np.frombuffer(raw,dtype='<f4');lev=[]
for n in range(count):
 chunk=audio[int(n*16000/fps):int((n+1)*16000/fps)];lev.append(np.sqrt(np.mean(chunk*chunk)) if len(chunk) else 0)
lev=np.clip(np.convolve(lev,np.ones(5)/5,'same')/max(.001,np.percentile(lev,90)),0,1)
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def card(dst,blur,j,cx,cy,scale,brightness,vis,t,n):
 w=round(CW*scale);h=round(CH*scale);x=round(cx-w/2);y=round(cy-h/2);r=round(18*scale)
 if x<0 or y<0 or x+w>W or y+h>H:raise ValueError((x,y,w,h))
 mask=np.zeros((h,w),np.uint8);cv2.rectangle(mask,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(mask,(0,r),(w-1,h-r-1),255,-1)
 for xx,yy in [(r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)]:cv2.circle(mask,(xx,yy),r,255,-1,cv2.LINE_AA)
 m=(mask.astype('float32')/255*vis)[:,:,None];crop=dst[y:y+h,x:x+w];glass=blur[y:y+h,x:x+w].astype('float32')*.82+255*.18;glass*=.75+.25*brightness;crop[:]=crop*(1-m)+glass*m
 border=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype('float32')[:,:,None]/255*vis*(.25+.35*brightness);crop[:]=crop*(1-border)+np.array([220+35*brightness,255,255-65*brightness])*border
 text,alpha=labels[j];text=cv2.resize(text,(w,h));alpha=cv2.resize(alpha,(w,h))*vis*(.60+.40*brightness);crop[:]=crop*(1-alpha[:,:,None])+text*alpha[:,:,None]
 wave=np.zeros((h,w),np.uint8);baseline=round(h*.83)
 for k in range(-15,16):
  xx=round(w/2+k*7*scale);env=max(0,1-abs(k)/17)**.6;v=.15+brightness*(.25+.65*lev[n]);hgt=round((2+12*env*v*(.7+.3*math.sin(t*9+abs(k)*.5)))*scale);cv2.line(wave,(xx,baseline-hgt),(xx,baseline+hgt),255,max(1,round(2*scale)),cv2.LINE_AA)
 wa=wave.astype('float32')[:,:,None]/255*vis*(.4+.6*brightness);crop[:]=crop*(1-wa)+np.array([205,225,40])*wa
with tempfile.TemporaryDirectory(prefix='card_orbit_') as td:
 tmp=os.path.join(td,'silent.mp4');enc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
 maskold=None
 try:
  with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as model:
   for n in range(count):
    ok,frame=a.read();ok2,old=b.read()
    if not(ok and ok2):raise RuntimeError('Missing frame')
    t=n/fps
    if not 1.640<=t<4.970:enc.stdin.write(old.tobytes());continue
    # Orbit progresses from one card to the next at the approximate phrase boundaries.
    phase=smooth((t-2.830)/.32)+smooth((t-4.020)/.32);vis=smooth((t-1.640)*fps/10)*smooth((4.970-t)*fps/4)
    small=cv2.resize(frame,(640,360));conf=model.process(cv2.cvtColor(small,cv2.COLOR_BGR2RGB)).segmentation_mask;binary=(conf>.40).astype('uint8');num,labels_mask,stats,_=cv2.connectedComponentsWithStats(binary,8)
    if num>1:
     keep=(labels_mask==1+np.argmax(stats[1:,cv2.CC_STAT_AREA])).astype('uint8');keep=cv2.dilate(keep,np.ones((5,5),np.uint8));conf=conf*keep
    if maskold is not None:conf=.68*conf+.32*maskold
    maskold=conf;matte=cv2.GaussianBlur(cv2.resize(conf,(W,H)),(0,0),2);matte=np.clip((matte-.2)/.55,0,1)[:,:,None]
    blur=cv2.GaussianBlur(frame,(0,0),30);layer=frame.astype('float32');front=[];back=[]
    for j in range(3):
     theta=(j-phase)*2*math.pi/3;z=math.cos(theta);cx=640+325*math.sin(theta);cy=435+125*z;scale=.70+.25*(z+1)/2;bright=.48+.52*((z+1)/2)**3
     item=(j,cx,cy,scale,bright,vis,t,n)
     (front if z>0 else back).append((z,item))
    for _,item in sorted(back):card(layer,blur,*item)
    layer=layer*(1-matte)+frame.astype('float32')*matte
    for _,item in sorted(front):card(layer,blur,*item)
    enc.stdin.write(np.uint8(np.clip(layer,0,255)).tobytes())
 finally:enc.stdin.close();a.release();b.release()
 if enc.wait():raise RuntimeError('Encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',tmp,'-i',source,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',output],check=True)
