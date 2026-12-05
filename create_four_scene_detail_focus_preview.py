"""A connected animated sound line carries a sliding camera between three scenes."""
import cv2,numpy as np,math,subprocess,imageio_ffmpeg
W,H,FPS=720,1280,30;spacing=600;ff=imageio_ffmpeg.get_ffmpeg_exe()
# Build lightweight decoder sources; the 4K previews themselves are upscaled from 720p.
for i,path in enumerate(('scene1_timing_camera_sequence.mp4','scene2_playful_laughter_preview.mp4','scene3_calm_reassurance_preview.mp4','scene4_detail_focus_preview.mp4')):
 subprocess.run([ff,'-y','-loglevel','error','-threads','2','-i',path,'-an','-vf','scale=720:1280,fps=30','-c:v','libx264','-preset','ultrafast','-crf','18',f'/tmp/continuous{i}.mp4'],check=True)
class Track:
 def __init__(self,path):self.cap=cv2.VideoCapture(path);self.fps=self.cap.get(cv2.CAP_PROP_FPS);self.idx=-1;self.frame=None
 def at(self,t):
  target=int(t*self.fps+1e-6)
  while self.idx<target:
   ok,frame=self.cap.read()
   if not ok:break
   self.idx+=1;self.frame=frame
  if self.frame is None:raise RuntimeError('Missing scene frame')
  return self.frame
tracks=[Track('/tmp/continuous%d.mp4'%i) for i in range(4)]
filter_audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[2:a]atrim=start=3:duration=7.4,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filter_audio,'-map','0:v','-map','[a]','-t','10.4','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','four_scene_detail_focus_preview.mp4'],stdin=subprocess.PIPE)
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def cam(t):return spacing*(ease((t-2.65)/1.05)+ease((t-4.95)/1.05)+ease((t-7.15)/1.05))
# One continuous path in world coordinates: wave, smile, wave, speech bubble.
def wave(x0,y0,x1,y1,amp):
 u=np.linspace(0,1,160); envelope=np.sin(np.pi*u)**.7
 route_around_face=220*np.exp(-((u-.46)/.20)**2)*envelope
 return np.stack((x0+(x1-x0)*u,y0+(y1-y0)*u+route_around_face+amp*envelope*np.sin(u*math.pi*14)),axis=1)
u=np.linspace(0,1,90)
first_wave=wave(500,785,1040,890,14)
smile=np.stack((1040+100*u,890+25*np.sin(np.pi*u)),axis=1)
second_wave=wave(1140,890,1580,850,12)
a=np.linspace(math.pi,math.pi+2*math.pi,200)
bubble=np.stack((1690+110*np.cos(a),850+115*np.sin(a)),axis=1)
# The line ends in a small speech tail, rather than an opaque wipe.
tail=np.array([[1580,850],[1585,915],[1565,960],[1615,945],[1630,940]],dtype=float)
parts=[first_wave,smile,second_wave,np.vstack((bubble,tail))]
def draw_sound_line(canvas,t,position):
 # Four sequential trim-like strokes share endpoints and form one continuous path.
 progresses=[ease((t-2.5)/.8),ease((t-3.25)/.55),ease((t-4.9)/.85),ease((t-5.6)/.85)]
 if t<2.5 or t>=6.95:return canvas
 points=[]
 for part,v in zip(parts,progresses):
  if v<=0:break
  count=max(2,min(len(part),int(1+(len(part)-1)*v)))
  points.extend(part[:count].tolist())
  if v<1:break
 if len(points)<2:return canvas
 pts=np.array(points,dtype=np.float32);pts[:,0]-=position;pts=np.rint(pts).astype(np.int32)
 layer=np.zeros((H,W,3),np.uint8);cv2.polylines(layer,[pts],False,(210,220,12),3,cv2.LINE_AA)
 fade=min(1.,(t-2.5)*5.,(6.95-t)*3.)
 return canvas+layer.astype(np.float32)*fade*.85+cv2.GaussianBlur(layer,(0,0),8).astype(np.float32)*fade*.75
try:
 for n in range(round(10.4*FPS)):
  t=n/FPS;position=cam(t);canvas=np.zeros((H,W,3),np.float32);weight_sum=np.zeros((1,W,1),np.float32)
  times=[min(t,2.64), min(2.95,.12+max(0,t-2.65)*.9),min(3.75,.05+max(0,t-4.95)*.82),min(2.95,max(0,t-7.55)*.90)]
  for i in range(4):
   # Clips remain in fixed world positions while the viewport moves continuously.
   tile_x=spacing*i;left=max(0,int(math.floor(tile_x-position)));right=min(W,int(math.ceil(tile_x+W-position)))
   if left>=right:continue
   im=tracks[i].at(times[i]);local=np.arange(left,right,dtype='float32')+position-tile_x
   xi=np.clip(np.rint(local).astype(int),0,W-1)
   weight=np.ones(len(xi),np.float32)
   if i>0:weight*=np.clip(local/120,0,1)
   if i<3:weight*=np.clip((W-local)/120,0,1)
   # Inactive scenes stay on the shared board, softly out of focus.
   distance=abs((tile_x+W/2)-(position+W/2));blur_amount=np.clip((distance-80)/360,0,1)
   if blur_amount>.02:
    blurred=cv2.GaussianBlur(im,(0,0),8);im=cv2.addWeighted(im,1-blur_amount,blurred,blur_amount,0)
   canvas[:,left:right]+=im[:,xi].astype('float32')*weight[None,:,None];weight_sum[:,left:right]+=weight[None,:,None]
  canvas/=np.maximum(weight_sum,1e-5)
  canvas=draw_sound_line(canvas,t,position)
  # Gentle virtual dolly while gliding, settling exactly when the focus lands.
  p1=np.clip((t-2.65)/1.05,0,1);p2=np.clip((t-4.95)/1.05,0,1)
  p3=np.clip((t-7.15)/1.05,0,1)
  pulse=max(math.sin(math.pi*p1) if 0<p1<1 else 0,math.sin(math.pi*p2) if 0<p2<1 else 0,math.sin(math.pi*p3) if 0<p3<1 else 0)
  if pulse>0:
   z=1+.035*pulse; mat=np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]])
   canvas=cv2.warpAffine(canvas,mat,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
  p.stdin.write(np.clip(canvas,0,255).astype('uint8').tobytes())
finally:
 for track in tracks:track.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg encoding failed')
