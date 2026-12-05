"""Preview user-supplied animated case on presenter product shot.
The case is isolated approximately from its source video, repeated forward/backward,
with a small added floating motion. The original presenter's audio is copied exactly.
"""
import os,subprocess,tempfile,math
import cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageSequence
ff=imageio_ffmpeg.get_ffmpeg_exe();source='presenter_all_scenes_contact.mp4';out='presenter_hearing_case_preview.mp4';cap=cv2.VideoCapture(source);W=int(cap.get(3));H=int(cap.get(4));fps=cap.get(cv2.CAP_PROP_FPS);N=int(cap.get(7));assert(W,H)==(1280,720)
case=Image.open('assets/user_hearing_case_animation.webp');frames=[cv2.cvtColor(np.asarray(f.convert('RGBA')),cv2.COLOR_RGBA2BGRA) for f in ImageSequence.Iterator(case)];assert len(frames)>3

def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
with tempfile.TemporaryDirectory(prefix='case_overlay_') as td:
 video=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',video],stdin=subprocess.PIPE)
 try:
  for n in range(N):
   ok,frame=cap.read()
   if not ok:raise RuntimeError('Missing frame')
   t=n/fps
   if 5.02<=t<8.20:
    local=t-5.02;vis=ease(local/.38)*ease((8.20-t)/.28);period=2*(len(frames)-1);pos=int(local*24)%period;idx=pos if pos<len(frames) else period-pos
    img=frames[idx];scale=(.92+.08*ease(local/.4))*(1+.025*math.sin(local*2.5));w=round(235*scale);h=round(w*img.shape[0]/img.shape[1]);im=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA);x=1018+round((235-w)/2);y=252+round(5*math.sin(local*2.5));alpha=im[:,:,3].astype('float32')[:,:,None]/255*vis;crop=frame[y:y+h,x:x+w].astype('float32');frame[y:y+h,x:x+w]=np.uint8(np.clip(crop*(1-alpha)+im[:,:,:3]*alpha,0,255))
   p.stdin.write(frame.tobytes())
 finally:p.stdin.close();cap.release()
 if p.wait():raise RuntimeError('Video encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',video,'-i',source,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
