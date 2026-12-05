"""Replace the second scene's typography with an animated frosted-glass card.
Uses the previously approved video for other scenes, original logo-only video for this scene,
and copies the original audio without re-encoding.
"""
import os,math,tempfile,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
ff=imageio_ffmpeg.get_ffmpeg_exe(); src='presenter_full_logo_only.mp4'; existing='presenter_timed_behind_kashida.mp4'; out='presenter_scene2_glass.mp4'
base=cv2.VideoCapture(src);old=cv2.VideoCapture(existing);fps=base.get(cv2.CAP_PROP_FPS);W=int(base.get(3));H=int(base.get(4));count=int(base.get(7))
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});font='fonts/Cairo-Variable.ttf'
scenes=[(1.640,2.830,'من ضحكة','بتحــبها'),(2.830,4.020,'لكلمة','بتطمــنك'),(4.020,4.970,'كل','تفصــيلة')]
CW,CH=432,228

def prepare(top,key):
 im=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(im)
 for s,y,size,col in [(top,20,55,(255,255,255,255)),(key,84,70,(38,222,211,255))]:
  f=ImageFont.truetype(font,size);f.set_variation_by_name('Black');txt=get_display(r.reshape(s));box=d.textbbox((0,0),txt,font=f);width=box[2]-box[0];d.text(((CW-width)//2-box[0],y-box[1]),txt,font=f,fill=col,stroke_width=1,stroke_fill=(0,0,0,110))
 return cv2.cvtColor(np.asarray(im)[:,:,:3],cv2.COLOR_RGB2BGR),np.asarray(im)[:,:,3].astype(np.float32)/255
labels=[prepare(s[2],s[3]) for s in scenes]
raw=subprocess.run([ff,'-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],check=True,capture_output=True).stdout;audio=np.frombuffer(raw,dtype='<f4');levels=[]
for i in range(count):
 a=audio[int(i*16000/fps):int((i+1)*16000/fps)];levels.append(np.sqrt(np.mean(a*a)) if len(a) else 0.)
levels=np.clip(np.convolve(levels,np.ones(5)/5,mode='same')/max(.001,np.percentile(levels,90)),0,1)
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
with tempfile.TemporaryDirectory(prefix='glass_card_') as td:
 video=os.path.join(td,'frames.mp4');enc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',video],stdin=subprocess.PIPE)
 try:
  for n in range(count):
   ok,frame=base.read();ok2,prior=old.read()
   if not(ok and ok2):raise RuntimeError('Cannot read input frame')
   t=n/fps;scene=next((j for j,(s,e,_,_) in enumerate(scenes) if s<=t<e),None)
   if scene is None:enc.stdin.write(prior.tobytes());continue
   start,end,_,_=scenes[scene];enter=smooth((t-start)*fps/10);exit=smooth((end-t)*fps/4);opacity=enter*exit;scale=.85+.15*enter
   w=int(CW*scale);h=int(CH*scale);x=int(32+(CW-w)/2);y=int(80+(CH-h)/2);radius=int(26*scale)
   # Round matte confines both the video blur and the translucent white fill.
   mask=np.zeros((h,w),np.uint8);cv2.rectangle(mask,(radius,0),(w-radius-1,h-1),255,-1);cv2.rectangle(mask,(0,radius),(w-1,h-radius-1),255,-1)
   for xx,yy in [(radius,radius),(w-radius-1,radius),(radius,h-radius-1),(w-radius-1,h-radius-1)]:cv2.circle(mask,(xx,yy),radius,255,-1,cv2.LINE_AA)
   crop=frame[y:y+h,x:x+w].astype(np.float32);blur=cv2.GaussianBlur(frame,(0,0),30)[y:y+h,x:x+w].astype(np.float32)
   glass=blur*.82+255*.18;m=mask.astype(np.float32)[:,:,None]/255*opacity;crop=crop*(1-m)+glass*m
   border=np.zeros((h,w),np.uint8);cv2.rectangle(border,(radius,0),(w-radius-1,h-1),255,2,cv2.LINE_AA);cv2.rectangle(border,(0,radius),(w-1,h-radius-1),255,2,cv2.LINE_AA)
   # Draw a continuous rounded outline; discard the straight cross-lines from the construction rectangles.
   border[:]=0;cv2.line(border,(radius,1),(w-radius-1,1),255,2,cv2.LINE_AA);cv2.line(border,(radius,h-2),(w-radius-1,h-2),255,2,cv2.LINE_AA);cv2.line(border,(1,radius),(1,h-radius-1),255,2,cv2.LINE_AA);cv2.line(border,(w-2,radius),(w-2,h-radius-1),255,2,cv2.LINE_AA)
   for cx,cy,aa,bb in [(radius,radius,180,270),(w-radius-1,radius,270,360),(radius,h-radius-1,90,180),(w-radius-1,h-radius-1,0,90)]:cv2.ellipse(border,(cx,cy),(radius-1,radius-1),0,aa,bb,255,2,cv2.LINE_AA)
   b=border.astype(np.float32)[:,:,None]/255*.4*opacity;crop=crop*(1-b)+255*b
   text,alpha=labels[scene];text=cv2.resize(text,(w,h),interpolation=cv2.INTER_AREA);alpha=cv2.resize(alpha,(w,h),interpolation=cv2.INTER_AREA)*opacity
   crop=crop*(1-alpha[:,:,None])+text.astype(np.float32)*alpha[:,:,None]
   wave=np.zeros((h,w),np.uint8);baseline=int(h*.82);center=w//2
   for k in range(-18,19):
    xx=center+int(k*8*scale);envelope=max(0,1-abs(k)/20)**.6;v=.35+.65*levels[n];beat=.65+.35*math.sin(t*9+abs(k)*.45);height=int((2+15*envelope*v*beat)*scale);cv2.line(wave,(xx,baseline-height),(xx,baseline+height),255,max(1,int(2*scale)),cv2.LINE_AA)
   wa=wave.astype(np.float32)[:,:,None]/255*opacity;crop=crop*(1-wa)+np.array([205,225,40],np.float32)*wa
   frame[y:y+h,x:x+w]=np.uint8(np.clip(crop,0,255));enc.stdin.write(frame.tobytes())
 finally:enc.stdin.close();base.release();old.release()
 if enc.wait():raise RuntimeError('Encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',video,'-i',src,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
