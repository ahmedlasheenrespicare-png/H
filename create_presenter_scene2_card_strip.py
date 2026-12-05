"""Three persistent glass cards in a horizontal strip; highlight each at its phrase.
Requires pillow, opencv-python-headless, numpy, arabic-reshaper, python-bidi, imageio-ffmpeg.
"""
import os,math,tempfile,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
ff=imageio_ffmpeg.get_ffmpeg_exe();original='presenter_full_logo_only.mp4';other='presenter_timed_behind_kashida.mp4';out='presenter_scene2_three_cards.mp4'
a=cv2.VideoCapture(original);b=cv2.VideoCapture(other);fps=a.get(cv2.CAP_PROP_FPS);W=int(a.get(3));H=int(a.get(4));frames=int(a.get(7));font='fonts/Cairo-Variable.ttf'
reshape=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
entries=[(1.640,2.830,'من ضحكة','بتحــبها'),(2.830,4.020,'لكلمة','بتطمــنك'),(4.020,4.970,'كل','تفصــيلة')]
# Arabic reading order: first card is on the right, last on the left.
CW,CH=360,154; xs=[890,460,30];y0=545

def label(t1,t2):
 im=Image.new('RGBA',(CW,CH));draw=ImageDraw.Draw(im)
 for text,y,size,color in [(t1,9,41,(255,255,255,255)),(t2,54,49,(36,215,205,255))]:
  f=ImageFont.truetype(font,size);f.set_variation_by_name('Black');s=get_display(reshape.reshape(text));box=draw.textbbox((0,0),s,font=f);draw.text(((CW-box[2]+box[0])//2-box[0],y-box[1]),s,font=f,fill=color,stroke_width=1,stroke_fill=(0,0,0,110))
 arr=np.asarray(im);return cv2.cvtColor(arr[:,:,:3],cv2.COLOR_RGB2BGR),arr[:,:,3].astype('float32')/255
labels=[label(*entry[2:]) for entry in entries]
raw=subprocess.run([ff,'-v','error','-i',original,'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],check=True,capture_output=True).stdout;audio=np.frombuffer(raw,dtype='<f4');levels=[]
for i in range(frames):
 chunk=audio[int(i*16000/fps):int((i+1)*16000/fps)];levels.append(np.sqrt(np.mean(chunk*chunk)) if len(chunk) else 0)
levels=np.clip(np.convolve(levels,np.ones(5)/5,'same')/max(.001,np.percentile(levels,90)),0,1)
def smooth(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
def rounded(w,h,r):
 mask=np.zeros((h,w),np.uint8);cv2.rectangle(mask,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(mask,(0,r),(w-1,h-1),255,-1)
 for xx,yy in [(r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)]:cv2.circle(mask,(xx,yy),r,255,-1,cv2.LINE_AA)
 return mask
with tempfile.TemporaryDirectory(prefix='card_strip_') as td:
 tmp=os.path.join(td,'temp.mp4');enc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
 try:
  for n in range(frames):
   ok,frame=a.read();ok2,prev=b.read()
   if not(ok and ok2):raise RuntimeError('Missing frame')
   t=n/fps
   if not(1.640<=t<4.970):enc.stdin.write(prev.tobytes());continue
   entry=smooth((t-1.640)*fps/10);end=smooth((4.970-t)*fps/4);vis=entry*end
   blurred=cv2.GaussianBlur(frame,(0,0),30)
   for j,(start,finish,_,_) in enumerate(entries):
    active=smooth((t-start)*fps/3)*smooth((finish-t)*fps/3);active=max(active,0)
    sc=(.85+.15*entry)*(1+.03*active);w=round(CW*sc);h=round(CH*sc);x=round(xs[j]+(CW-w)/2);y=round(y0+(CH-h)/2);r=round(20*sc)
    mask=rounded(w,h,r);m=(mask.astype('float32')/255*vis)[:,:,None];crop=frame[y:y+h,x:x+w].astype('float32');blur=blurred[y:y+h,x:x+w].astype('float32')
    # Dark veil on idle cards makes the active card and its text clearly readable.
    opacity=.17+.03*active;glass=blur*(1-opacity)+255*opacity;glass*=.80+.20*active;crop=crop*(1-m)+glass*m
    border=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype('float32')/255*vis*(.22+.36*active);bc=np.array([220+35*active,255,255-70*active],np.float32);crop=crop*(1-border[:,:,None])+bc*border[:,:,None]
    text,alpha=labels[j];text=cv2.resize(text,(w,h));alpha=cv2.resize(alpha,(w,h))*vis*(.58+.42*active);crop=crop*(1-alpha[:,:,None])+text*alpha[:,:,None]
    wave=np.zeros((h,w),np.uint8);baseline=round(h*.83);center=w//2
    for k in range(-15,16):
     xx=round(center+k*7*sc);envelope=max(0,1-abs(k)/17)**.6;v=.15+active*(.25+.65*levels[n]);beat=.7+.3*math.sin(t*9+abs(k)*.5);height=round((2+12*envelope*v*beat)*sc);cv2.line(wave,(xx,baseline-height),(xx,baseline+height),255,max(1,round(2*sc)),cv2.LINE_AA)
    wa=wave.astype('float32')[:,:,None]/255*vis*(.38+.62*active);crop=crop*(1-wa)+np.array([205,225,40],np.float32)*wa
    frame[y:y+h,x:x+w]=np.uint8(np.clip(crop,0,255))
   enc.stdin.write(frame.tobytes())
 finally:enc.stdin.close();a.release();b.release()
 if enc.wait():raise RuntimeError('Encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',tmp,'-i',original,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
