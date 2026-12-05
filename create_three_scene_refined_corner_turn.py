"""Three-scene camera turn preview: perspective-warped 2.5D walls, not true 3D geometry."""
import cv2, numpy as np, subprocess, imageio_ffmpeg
W,H,FPS=720,1280,30
ff=imageio_ffmpeg.get_ffmpeg_exe()
for i,source in enumerate(['scene1_timing_camera_sequence.mp4','scene2_laughter_motion_preview.mp4','scene3_reassurance_motion_preview.mp4']):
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
tracks=[Track(f'/tmp/corner_scene_{i}.mp4') for i in range(3)]
audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a];[2:a]atrim=start=3:duration=5.2,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',audio,'-map','0:v','-map','[out]','-t','8.2','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','three_scene_refined_corner_turn.mp4'],stdin=subprocess.PIPE)
src=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def project(img,quad,out):
 matrix=cv2.getPerspectiveTransform(src,np.float32(quad));warped=cv2.warpPerspective(img,matrix,(W,H),flags=cv2.INTER_LINEAR)
 mask=cv2.warpPerspective(np.full((H,W),255,np.uint8),matrix,(W,H),flags=cv2.INTER_LINEAR)
 a=mask.astype(np.float32)[:,:,None]/255
 return out*(1-a)+warped.astype(np.float32)*a
def turn(first,second,u):
 # Shared architectural corner, with a small perspective shift and a soft-focus sweep.
 seam=W*(1-u); drop=130*np.sin(np.pi*u)
 backdrop=cv2.GaussianBlur(cv2.addWeighted(first,1-u,second,u,0),(0,0),38).astype(np.float32)*.65
 incoming=[[0,drop],[seam,0],[seam,H-1],[0,H-1-drop]]
 outgoing=[[seam,0],[W-1,drop],[W-1,H-1-drop],[seam,H-1]]
 result=project(second,incoming,backdrop)
 result=project(first,outgoing,result)
 result=np.clip(result,0,255).astype(np.uint8)
 # A slight directional blur only while the camera is moving fastest.
 strength=np.sin(np.pi*u)**4
 if strength>.01:
  blurred=cv2.GaussianBlur(result,(9,1),0)
  result=cv2.addWeighted(result,1-.3*strength,blurred,.3*strength,0)
 return result
try:
 for n in range(round(8.2*FPS)):
  t=n/FPS
  first=tracks[0].at(min(t,2.68))
  # Skip the old circular wipes so the new turns are the only transitions.
  second=tracks[1].at(min(2.95,.56+max(0,t-2.7)*.90))
  third=tracks[2].at(min(2.95,.56+max(0,t-5.0)*.85))
  u=ease((t-2.70)/.85);v=ease((t-5.00)/.85)
  if t<2.70:result=first
  elif t<3.55:result=turn(first,second,u)
  elif t<5.00:result=second
  elif t<5.85:result=turn(second,third,v)
  else:result=third
  p.stdin.write(result.tobytes())
finally:
 for tr in tracks:tr.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
