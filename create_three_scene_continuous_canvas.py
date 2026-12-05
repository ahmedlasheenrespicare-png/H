"""A single wide stage with continuous camera pan between the first three phrases."""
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
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filter_audio,'-map','0:v','-map','[a]','-t','8.2','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','three_scene_continuous_canvas.mp4'],stdin=subprocess.PIPE)
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def cam(t):return spacing*(ease((t-2.70)/.75)+ease((t-4.95)/.75))
try:
 for n in range(round(8.2*FPS)):
  t=n/FPS;position=cam(t);canvas=np.zeros((H,W,3),np.float32);weight_sum=np.zeros((1,W,1),np.float32)
  times=[min(t,2.68), min(2.95,.55+max(0,t-2.7)*.91),min(2.95,.55+max(0,t-4.95)*.78)]
  for i in range(3):
   # Clips remain in fixed world positions while the viewport moves continuously.
   tile_x=spacing*i;left=max(0,int(math.floor(tile_x-position)));right=min(W,int(math.ceil(tile_x+W-position)))
   if left>=right:continue
   im=tracks[i].at(times[i]);local=np.arange(left,right,dtype='float32')+position-tile_x
   xi=np.clip(np.rint(local).astype(int),0,W-1)
   weight=np.ones(len(xi),np.float32)
   if i>0:weight*=np.clip(local/120,0,1)
   if i<2:weight*=np.clip((W-local)/120,0,1)
   # Inactive scenes stay on the shared board, softly out of focus.
   distance=abs((tile_x+W/2)-(position+W/2));blur_amount=np.clip((distance-180)/380,0,1)
   if blur_amount>.02:
    blurred=cv2.GaussianBlur(im,(0,0),3);im=cv2.addWeighted(im,1-blur_amount,blurred,blur_amount,0)
   canvas[:,left:right]+=im[:,xi].astype('float32')*weight[None,:,None];weight_sum[:,left:right]+=weight[None,:,None]
  canvas/=np.maximum(weight_sum,1e-5)
  # Floating sound line curves into a smile while the camera travels, not a screen wipe.
  if 2.72<t<3.38:
   progress=ease((t-2.72)/.58);angle=np.linspace(-.75,.75,45);u=np.linspace(-1,1,45)
   x1=495+90*np.cos(angle);y1=783+100*np.sin(angle)
   x2=600+470+u*85;y2=780+35*(1-u*u)
   x=(1-progress)*x1+progress*x2-position;y=(1-progress)*y1+progress*y2
   points=np.stack((x,y),axis=1).astype('int32');overlay=np.zeros((H,W,3),np.uint8)
   cv2.polylines(overlay,[points],False,(220,220,0),3,cv2.LINE_AA)
   fade=min(1,(t-2.72)*6)*max(0,min(1,(3.38-t)*6));canvas+=overlay.astype('float32')*fade
  p.stdin.write(np.clip(canvas,0,255).astype('uint8').tobytes())
finally:
 for track in tracks:track.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg encoding failed')
