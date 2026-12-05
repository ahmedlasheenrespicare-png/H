"""Continuous horizontal whip pan and upward heart-follow on a connected 2.5D stage."""
import cv2,numpy as np,math,subprocess,imageio_ffmpeg
W,H,FPS=720,1280,30;spacing=600;ff=imageio_ffmpeg.get_ffmpeg_exe()
# Build lightweight decoder sources; the 4K previews themselves are upscaled from 720p.
for i,path in enumerate(('scene1_timing_camera_sequence.mp4','scene2_laughter_motion_preview.mp4','scene3_reassurance_motion_preview.mp4')):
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
tracks=[Track('/tmp/continuous%d.mp4'%i) for i in range(3)]
filter_audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[2:a]atrim=start=3:duration=5.2,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filter_audio,'-map','0:v','-map','[a]','-t','8.2','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','three_scene_wave_heart_journey.mp4'],stdin=subprocess.PIPE)
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def cam(t):
 # Move between fixed positions: ear -> laughter, then rise to reassurance.
 return spacing*ease((t-2.76)/.63), -1050*ease((t-4.98)/.78)

def heart(layer, x, y, size, alpha):
 # A softly glowing gold heart, drawn in screen coordinates as a transient guide.
 x,y=int(x),int(y); size=int(size)
 pts=np.array([(x,y+size),(x-size,y+size//5),(x-size,y-size//3),
               (x-size//2,y-size*3//4),(x,y-size//3),
               (x+size//2,y-size*3//4),(x+size,y-size//3),
               (x+size,y+size//5)],np.int32)
 glow=np.zeros_like(layer); cv2.fillPoly(glow,[pts],(18,125,230),cv2.LINE_AA)
 layer += cv2.GaussianBlur(glow,(0,0),12).astype(np.float32)*alpha*.8
 layer += glow.astype(np.float32)*alpha
 cv2.circle(layer,(x-size//3,y-size//3),max(2,size//6),(100*alpha,210*alpha,255*alpha),-1,cv2.LINE_AA)
try:
 for n in range(round(8.2*FPS)):
  t=n/FPS; px,py=cam(t); canvas=np.zeros((H,W,3),np.float32); weights=np.zeros((H,W,1),np.float32)
  times=[min(t,2.68),min(2.95,.55+max(0,t-2.7)*.91),min(2.95,.55+max(0,t-4.95)*.78)]
  positions=[(0,0),(spacing,0),(spacing,-1050)]
  for i,(tx,ty) in enumerate(positions):
   if i==2 and t<4.98:continue
   left=max(0,int(math.floor(tx-px)));right=min(W,int(math.ceil(tx+W-px)))
   top=max(0,int(math.floor(ty-py)));bottom=min(H,int(math.ceil(ty+H-py)))
   if left>=right or top>=bottom:continue
   im=tracks[i].at(times[i]); lx=np.arange(left,right,dtype=np.float32)+px-tx;ly=np.arange(top,bottom,dtype=np.float32)+py-ty
   xi=np.clip(np.rint(lx).astype(int),0,W-1);yi=np.clip(np.rint(ly).astype(int),0,H-1)
   wx=np.ones(len(xi),np.float32);wy=np.ones(len(yi),np.float32)
   if i==0:wx*=np.clip((W-lx)/120,0,1)
   if i==1:
    wx*=np.clip(lx/120,0,1)
    if t>=4.98:wy*=np.clip(ly/230,0,1)
   if i==2:wy*=np.clip((H-ly)/230,0,1)
   distance=math.hypot(tx-px,ty-py);blur=np.clip((distance-180)/500,0,1)
   if blur>.02:im=cv2.addWeighted(im,1-blur,cv2.GaussianBlur(im,(0,0),3),blur,0)
   w=wy[:,None]*wx[None,:];canvas[top:bottom,left:right]+=im[yi[:,None],xi[None,:]].astype(np.float32)*w[:,:,None];weights[top:bottom,left:right]+=w[:,:,None]
  canvas/=np.maximum(weights,1e-5)
  # A transient sound waveform travels across the board, then fades away.
  if 2.76<t<3.43:
   u=(t-2.76)/.67; fade=min(1,u*6,(1-u)*6)
   xw=np.linspace(470,1130,220); phase=(xw-470)/660
   amp=10+23*np.exp(-((phase-.5)/.3)**2)
   yy=765+amp*np.sin(phase*math.pi*22-t*12)
   pts=np.stack((xw-px,yy-py),axis=1).astype(np.int32)
   overlay=np.zeros((H,W,3),np.uint8);cv2.polylines(overlay,[pts],False,(210,210,0),4,cv2.LINE_AA)
   canvas+=cv2.GaussianBlur(overlay,(0,0),8).astype(np.float32)*fade*.7+overlay.astype(np.float32)*fade
  # The heart rises in world space, leading the camera toward the upper scene.
  if 4.97<t<5.85:
   u=ease((t-4.97)/.88); fade=min(1,(t-4.97)*8,(5.85-t)*8)
   heart(canvas,spacing+530-px,405-1050*u-py,24,fade)
  p.stdin.write(np.clip(canvas,0,255).astype('uint8').tobytes())
finally:
 for track in tracks:track.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg encoding failed')
