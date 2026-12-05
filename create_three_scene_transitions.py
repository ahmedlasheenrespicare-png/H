"""Join the three scenes with continuous glowing circle reveals and a smile bridge."""
import cv2,numpy as np,math,subprocess,imageio_ffmpeg
W,H,FPS=720,1280,30
class Track:
 def __init__(self,path):
  self.cap=cv2.VideoCapture(path);assert self.cap.isOpened(),path
  self.fps=self.cap.get(cv2.CAP_PROP_FPS);self.last=-1;self.frame=None
 def at(self,t):
  idx=int(t*self.fps+1e-6)
  while self.last<idx:
   ok,frame=self.cap.read()
   if not ok:break
   self.frame=cv2.resize(frame,(W,H),interpolation=cv2.INTER_AREA);self.last+=1
  if self.frame is None:raise RuntimeError('missing frames')
  return self.frame
# Decode each large preview once at the source composition resolution to limit memory.
ff=imageio_ffmpeg.get_ffmpeg_exe()
for i,path in enumerate(('scene1_timing_camera_sequence.mp4','scene2_laughter_motion_preview.mp4','scene3_reassurance_motion_preview.mp4')):
 subprocess.run([ff,'-y','-loglevel','error','-threads','2','-i',path,'-an','-vf','scale=720:1280,fps=30','-c:v','libx264','-preset','ultrafast','-crf','18',f'/tmp/small-scene{i}.mp4'],check=True)
tracks=[Track('/tmp/small-scene%d.mp4'%i) for i in range(3)]
filters='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[2:a]atrim=start=3:duration=5.2,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filters,'-map','0:v','-map','[a]','-t','8.2','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','three_scene_transitions.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
yy,xx=np.ogrid[:H,:W]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def circle_mix(a,b,progress,center):
 d=np.sqrt((xx-center[0])**2+(yy-center[1])**2).astype('float32');rad=ease(progress)*(d.max()+40)
 mask=np.clip((rad-d)/22+.5,0,1)[:,:,None];out=a.astype('float32')*(1-mask)+b.astype('float32')*mask
 if 0<progress<1:
  edge=np.exp(-(np.abs(d-rad)/4)**2)*math.sin(math.pi*progress)**.5;glow=np.exp(-np.abs(d-rad)/20)*math.sin(math.pi*progress)**.5
  out+=edge[:,:,None]*np.array([150,145,15],np.float32)+glow[:,:,None]*np.array([36,46,4],np.float32)
 return np.clip(out,0,255).astype('uint8')
def smile_bridge(out,t):
 # The outgoing sound-wave arc bends into a smile as the iris opens.
 v=ease((t-2.68)/.50);ang=np.linspace(-.75,.75,45);u=np.linspace(-1,1,45)
 xa=495+90*np.cos(ang);ya=783+100*np.sin(ang);xb=477+u*95;yb=830+44*(1-u*u)
 pts=np.stack(((1-v)*xa+v*xb,(1-v)*ya+v*yb),axis=1).astype('int32')
 layer=np.zeros_like(out);cv2.polylines(layer,[pts],False,(220,220,0),3,cv2.LINE_AA)
 opacity=min(1,(t-2.68)*7)*max(0,min(1,(3.28-t)*7));return cv2.addWeighted(out,1,layer,max(0,opacity),0)
try:
 for n in range(round(8.2*FPS)):
  t=n/FPS
  if t<2.7:out=tracks[0].at(min(t,2.88)).copy()
  elif t<3.35:
   a=tracks[0].at(min(t,2.88)).copy();a=smile_bridge(a,t)
   b=tracks[1].at(.55+(t-2.7)*.89)
   out=circle_mix(a,b,(t-2.7)/.65,(477,783))
  elif t<4.85:out=tracks[1].at(min(2.98,.55+(t-2.7)*.89)).copy()
  elif t<5.50:
   a=tracks[1].at(min(2.98,.55+(t-2.7)*.89));b=tracks[2].at(.55+(t-4.85)*.73)
   out=circle_mix(a,b,(t-4.85)/.65,(490,850))
  else:out=tracks[2].at(min(2.98,.55+(t-4.85)*.73)).copy()
  p.stdin.write(out.tobytes())
finally:
 for x in tracks:x.cap.release()
 p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
