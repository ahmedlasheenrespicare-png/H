"""Enhanced preview of the user-supplied case with refined edges and new acoustic arcs.
The case uses the short extracted source animation; arcs and float are added effects.
"""
import os,subprocess,tempfile,math
import cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageSequence
ff=imageio_ffmpeg.get_ffmpeg_exe();source='presenter_all_scenes_contact.mp4';out='presenter_hearing_case_enhanced.mp4';cap=cv2.VideoCapture(source);W=int(cap.get(3));H=int(cap.get(4));fps=cap.get(cv2.CAP_PROP_FPS);N=int(cap.get(7));assert(W,H)==(1280,720)
case=Image.open('assets/user_hearing_case_animation.webp');frames=[cv2.cvtColor(np.asarray(f.convert('RGBA')),cv2.COLOR_RGBA2BGRA) for f in ImageSequence.Iterator(case)];assert len(frames)>3
# Smooth tiny flickers in the extracted alpha without blurring the case itself.
for n in range(1,len(frames)-1):
 alpha=frames[n][:,:,3].astype('float32')*.7+frames[n-1][:,:,3].astype('float32')*.15+frames[n+1][:,:,3].astype('float32')*.15
 frames[n][:,:,3]=np.uint8(cv2.GaussianBlur(alpha,(3,3),.45))
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def overlay_region(frame,layer,x,y):
 h,w=layer.shape[:2];x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 src=layer[y0-y:y1-y,x0-x:x1-x];a=src[:,:,3].astype('float32')[:,:,None]/255;dst=frame[y0:y1,x0:x1].astype('float32');frame[y0:y1,x0:x1]=np.uint8(np.clip(dst*(1-a)+src[:,:,:3]*a,0,255))
with tempfile.TemporaryDirectory(prefix='enhanced_case_') as td:
 video=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',video],stdin=subprocess.PIPE)
 try:
  for n in range(N):
   ok,frame=cap.read()
   if not ok:raise RuntimeError('Missing frame')
   t=n/fps
   if 5.02<=t<8.20:
    local=t-5.02;entr=ease(local/.48);vis=entr*ease((8.20-t)/.35);period=2*(len(frames)-1);pos=int(local*24)%period;idx=pos if pos<len(frames) else period-pos
    img=frames[idx];scale=(.88+.12*entr)*(1+.014*math.sin(local*2.4));w=round(226*scale);h=round(w*img.shape[0]/img.shape[1]);im=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA);x=956+round((226-w)/2)+round((1-entr)*14);y=247+round((1-entr)*12)+round(4*math.sin(local*2.4))
    # Dark, feathered shadow and subtle turquoise aura are composited behind the case.
    pad=45;canvas=np.zeros((h+pad*2,w+pad*2),np.uint8);canvas[pad:pad+h,pad:pad+w]=im[:,:,3];shadow=cv2.GaussianBlur(canvas,(0,0),11);glow=cv2.GaussianBlur(canvas,(0,0),23)
    bg=np.zeros((canvas.shape[0],canvas.shape[1],4),np.uint8);bg[:,:,:3]=[74,165,129];bg[:,:,3]=np.uint8(glow*(.14*vis));overlay_region(frame,bg,x-pad,y-pad)
    bg[:,:,:3]=[8,18,16];bg[:,:,3]=np.uint8(shadow*(.28*vis));overlay_region(frame,bg,x-pad+4,y-pad+8)
    # Two light arcs on each side; they are newly drawn, not the source-video arcs.
    aw=w+140;ah=h+80;wave=np.zeros((ah,aw),np.uint8);center=(aw//2,ah//2);pulse=.72+.28*math.sin(local*4.4)
    for k in range(2):
     axes=(round(w*.50+22+k*18),round(h*.44+4+k*10));opacity=int((155-35*k)*pulse*vis)
     cv2.ellipse(wave,center,axes,0,145,215,opacity,2,cv2.LINE_AA);cv2.ellipse(wave,center,axes,0,-35,35,opacity,2,cv2.LINE_AA)
    glowwave=cv2.GaussianBlur(wave,(0,0),5);wave_layer=np.zeros((ah,aw,4),np.uint8);wave_layer[:,:,:3]=[221,232,57];wave_layer[:,:,3]=np.maximum(wave,np.uint8(glowwave*.8));overlay_region(frame,wave_layer,x-70,y-40)
    im=im.copy();im[:,:,3]=np.uint8(im[:,:,3].astype('float32')*vis);overlay_region(frame,im,x,y)
   p.stdin.write(frame.tobytes())
 finally:p.stdin.close();cap.release()
 if p.wait():raise RuntimeError('Video encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',video,'-i',source,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
