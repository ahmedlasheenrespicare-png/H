"""Two-scene camera turn preview: perspective-warped 2.5D walls, not true 3D geometry."""
import cv2, numpy as np, subprocess, imageio_ffmpeg
W,H,FPS=720,1280,30
ff=imageio_ffmpeg.get_ffmpeg_exe()
for i,source in enumerate(['scene1_timing_camera_sequence.mp4','scene2_laughter_motion_preview.mp4']):
 subprocess.run([ff,'-y','-loglevel','error','-threads','2','-i',source,'-an','-vf','scale=720:1280,fps=30','-c:v','libx264','-preset','ultrafast','-crf','18',f'/tmp/corner_scene_{i}.mp4'],check=True)
class Track:
 def __init__(self,path): self.cap=cv2.VideoCapture(path);self.n=-1;self.frame=None
 def at(self,t):
  target=int(t*FPS+1e-5)
  while self.n<target:
   ok,frame=self.cap.read()
   if not ok:break
   self.n+=1;self.frame=frame
  if self.frame is None: raise RuntimeError('Missing video frame')
  return self.frame
tracks=[Track(f'/tmp/corner_scene_{i}.mp4') for i in range(2)]
audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a];[2:a]atrim=start=3:duration=2.8,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',audio,'-map','0:v','-map','[out]','-t','5.8','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene1_scene2_corner_turn.mp4'],stdin=subprocess.PIPE)
src=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def project(img,quad,out):
 matrix=cv2.getPerspectiveTransform(src,np.float32(quad));warped=cv2.warpPerspective(img,matrix,(W,H),flags=cv2.INTER_LINEAR)
 mask=cv2.warpPerspective(np.full((H,W),255,np.uint8),matrix,(W,H),flags=cv2.INTER_LINEAR)
 a=mask.astype(np.float32)[:,:,None]/255
 return out*(1-a)+warped.astype(np.float32)*a
try:
 for n in range(round(5.8*FPS)):
  t=n/FPS; u=ease((t-2.70)/.9)
  first=tracks[0].at(min(t,2.68)); second=tracks[1].at(min(2.95,.12+max(0,t-2.7)*.93))
  if u<=0: result=first
  elif u>=1:result=second
  else:
   # The common wall edge travels across the viewport; far edges recede vertically.
   seam=W*(1-u); drop=165*np.sin(np.pi*u)
   backdrop=cv2.GaussianBlur(cv2.addWeighted(first,1-u,second,u,0),(0,0),45).astype(np.float32)*.55
   incoming=[[0,drop],[seam,0],[seam,H-1],[0,H-1-drop]]
   outgoing=[[seam,0],[W-1,drop],[W-1,H-1-drop],[seam,H-1]]
   result=project(second,incoming,backdrop)
   result=project(first,outgoing,result)
   result=np.clip(result,0,255).astype(np.uint8)
  p.stdin.write(result.tobytes())
finally:
 for tr in tracks:tr.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
