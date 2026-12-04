"""Render one continuous illustrated canvas through a moving vertical camera."""
import math,subprocess
import cv2, numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
W,H=2000,10600
# A single, vertically continuous dark teal canvas.
y=np.linspace(0,1,H,dtype=np.float32)[:,None]; x=np.linspace(0,1,W,dtype=np.float32)[None,:]
bg=np.empty((H,W,3),np.uint8)
bg[:,:,0]=np.clip(5+6*np.sin(y*18)+3*x,0,255);bg[:,:,1]=np.clip(19+10*(1-x)+5*np.sin(y*12),0,255);bg[:,:,2]=np.clip(32+9*x+5*np.sin(y*14),0,255)
canvas=Image.fromarray(bg,'RGB').convert('RGBA');d=ImageDraw.Draw(canvas)
centers=[(790,1000),(1210,2200),(780,3400),(1200,4600),(790,5800),(1200,7000),(790,8200),(1100,9500)]
# One continuous curving trail, with layered light for a restrained glow.
pts=[]
for (x0,y0),(x1,y1) in zip(centers,centers[1:]):
 for k in range(41):
  t=k/40; p=t*t*(3-2*t);pts.append((int(x0+(x1-x0)*p),int(y0+(y1-y0)*t)))
trail=Image.new('RGBA',(W,H));td=ImageDraw.Draw(trail)
td.line(pts,fill=(29,220,213,100),width=32,joint='curve');canvas=Image.alpha_composite(canvas,trail.filter(ImageFilter.GaussianBlur(22)))
d=ImageDraw.Draw(canvas);d.line(pts,fill=(20,149,150,115),width=6,joint='curve');d.line(pts,fill=(139,235,224,140),width=2,joint='curve')
reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def ar(t):return get_display(reshaper.reshape(t))
f1=ImageFont.truetype('fonts/Amiri-Bold.ttf',95);f2=ImageFont.truetype('fonts/Amiri-Bold.ttf',145);f3=ImageFont.truetype('fonts/Amiri-Bold.ttf',75)
scenes=[('الصوت','بيفرق','في كل لحظة'),('من ضحكة','بتحبها',''),('لكلمة','بتطمنك',''),('كل تفصيلة','تستاهل','تسمعها'),('في','سيلا تون','بنقدم'),('حلول سمعية متنوعة','وصيانة','وبرمجة للسماعات'),('عشان تفضل قريب من','الأصوات','اللي تهمك')]
for i,((cx,cy),(top,key,bottom)) in enumerate(zip(centers,scenes)):
 # Deep translucent panel holds text legibly while preserving the shared path.
 card=Image.new('RGBA',(W,H));cd=ImageDraw.Draw(card)
 cd.rounded_rectangle((cx-430,cy-380,cx+430,cy+380),radius=52,fill=(5,23,31,190),outline=(36,119,121,125),width=3)
 canvas=Image.alpha_composite(canvas,card);d=ImageDraw.Draw(canvas)
 d.text((cx,cy-260),ar(top),font=f3 if len(top)>17 else f1,fill=(245,248,244,255),anchor='mm',stroke_width=1)
 d.text((cx,cy-112),ar(key),font=f2,fill=(45,210,205,255),anchor='mm')
 if bottom:d.text((cx,cy+20),ar(bottom),font=f3,fill=(241,245,241,255),anchor='mm')
 icon=Image.open('/tmp/reel_icons/%d.png'%i).convert('RGBA');icon.thumbnail((270,270),Image.Resampling.LANCZOS)
 canvas.alpha_composite(icon,(int(cx-icon.width/2),int(cy+80)))
 d=ImageDraw.Draw(canvas);d.ellipse((cx-7,cy+430,cx+7,cy+444),fill=(222,190,105,230))
# Closing identity is part of the same uninterrupted canvas.
logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo.thumbnail((430,430),Image.Resampling.LANCZOS)
cx,cy=centers[-1];canvas.alpha_composite(logo,(cx-logo.width//2,cy-logo.height//2))
canvas=canvas.convert('RGB'); arr=np.asarray(canvas)
# Hold at each stop, then smoothly travel, with no cuts or resets.
times=[0,3.656,5.447,7.312,9.14,11.187,14.624,17.4]
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def camera(t):
 for i in range(len(times)-1):
  if t<times[i+1]:
   dur=min(.75,(times[i+1]-times[i])*.38);p=ease((t-(times[i+1]-dur))/dur)
   return tuple(centers[i][k]*(1-p)+centers[i+1][k]*p for k in range(2))
 return centers[-1]
ff=imageio_ffmpeg.get_ffmpeg_exe();cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','pipe:0','-i','/tmp/arena-coding-uploads/mDDVycR652OlYc0djh5qkf-TZx9PVMw_forhQdkKogI.mp3.txt','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t','18.28','-movflags','+faststart','sound_journey_reel.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for i in range(439):
  t=i/24;cx,cy=camera(t); zoom=1.0+.035*math.sin(t*.32); vw=1080/zoom; vh=1920/zoom
  x0=max(0,min(W-vw,cx-vw/2));y0=max(0,min(H-vh,cy-vh/2))
  frame=arr[int(y0):int(y0+vh),int(x0):int(x0+vw)]
  p.stdin.write(cv2.resize(frame,(720,1280),interpolation=cv2.INTER_AREA).tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('render failed')
