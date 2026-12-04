"""Standalone first-scene concept: desaturated interference and an expanding cyan reveal."""
import math, subprocess
import cv2, numpy as np, imageio_ffmpeg
SRC='sound_journey_cartoon.mp4'; OUT='scene1_glitch_preview.mp4'
W,H,FPS=720,1280,60
DURATION=3.35
ff=imageio_ffmpeg.get_ffmpeg_exe();cap=cv2.VideoCapture(SRC)
if not cap.isOpened():raise RuntimeError('Missing source video')
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',SRC,'-map','0:v','-map','1:a','-t',str(DURATION),'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',OUT]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
y,x=np.ogrid[:H,:W];cx,cy=480,785
dist=np.sqrt((x-cx)**2+(y-cy)**2).astype(np.float32);maxr=float(dist.max()+50)
rng=np.random.default_rng(1947);frame=None;read_idx=-1
try:
 for n in range(round(DURATION*FPS)):
  t=n/FPS;idx=int(t*24)
  while read_idx<idx:
   ok,frame=cap.read();read_idx+=1
   if not ok:raise RuntimeError('Source ended early')
  # Slow virtual camera push, avoiding scale distortion.
  zoom=1+.022*t/DURATION;cw=int(W/zoom);ch=int(H/zoom)
  bx=(W-cw)//2;by=(H-ch)//2
  clean=cv2.resize(frame[by:by+ch,bx:bx+cw],(W,H),interpolation=cv2.INTER_LINEAR)
  mono=cv2.cvtColor(clean,cv2.COLOR_BGR2GRAY);mono=cv2.GaussianBlur(mono,(0,0),2.1)
  mono=np.clip(mono.astype(np.float32)*.72+65,0,255).astype(np.uint8)
  old=cv2.cvtColor(mono,cv2.COLOR_GRAY2BGR)
  # Sparse random tearing bands and low-amplitude scanline/static texture.
  for _ in range(5):
   yy=int(rng.integers(0,H-10));height=int(rng.integers(2,15));shift=int(rng.integers(-50,51))
   old[yy:yy+height]=np.roll(old[yy:yy+height],shift,axis=1)
  noise=rng.normal(0,5,(H,W,1)).astype(np.float32);old=np.clip(old.astype(np.float32)+noise,0,255)
  old[::4]*=.85
  progress=max(0,min(1,(t-.8)/.95));ease=1-(1-progress)**2;radius=maxr*ease
  mask=np.clip((radius-dist)/25+.5,0,1)[:,:,None]
  out=old*(1-mask)+clean.astype(np.float32)*mask
  # Expanding shockwave: broad soft light and a crisp cyan leading edge.
  if 0<progress<1:
   delta=np.abs(dist-radius);fade=min(1,progress*8)*min(1,(1-progress)*6)
   glow=np.exp(-delta/22)*fade;edge=np.exp(-(delta/3.0)**2)*fade
   out+=glow[:,:,None]*np.array([45,65,14],np.float32)+edge[:,:,None]*np.array([165,150,20],np.float32)
  # Ear pulse and sound arcs; confined near the existing icon.
  if t>=.78:
   pulse=math.exp(-max(0,t-.82)*4) if t<1.7 else .08
   local=np.exp(-((x-cx)**2+(y-cy)**2)/(2*75**2)).astype(np.float32)
   out+=local[:,:,None]*np.array([50,45,0],np.float32)*pulse
   overlay=np.zeros((H,W,3),np.uint8)
   for k in range(3):
    intensity=int(95+80*(.5+.5*math.sin(t*4-k*.65)))
    cv2.ellipse(overlay,(cx+15,cy-3),(55+k*20,72+k*14),0,-48,48,(intensity,intensity,0),2,cv2.LINE_AA)
   out+=overlay.astype(np.float32)*(.32+.35*pulse)
  p.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes())
finally:cap.release();p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg render failed')
