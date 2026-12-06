"""Create a 9:16 reel with the complete landscape montage, brand and contact details."""
import math,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import imageio_ffmpeg
W,H=1080,1920
im=Image.new('RGB',(W,H));px=im.load()
for y in range(H):
 for x in range(W):
  glow=math.exp(-(((x-800)/650)**2+((y-160)/900)**2))*8
  t=y/H
  px[x,y]=(int(246-5*t),int(251-4*t+glow*.35),int(250-4*t+glow*.32))
im=im.convert('RGBA');d=ImageDraw.Draw(im)
# A quiet sound-wave motif, kept away from the original video area.
for j in range(3):
 pts=[]
 for x in range(-20,1101,5):
  y=1610+j*33+17*math.sin(x/105+j*.8);pts.append((x,round(y)))
 d.line(pts,fill=(6,145,139,25),width=3)
# Top-right brand mark.
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA');logo.thumbnail((156,210),Image.Resampling.LANCZOS);im.alpha_composite(logo,(W-65-logo.width,85))
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,color,center,ar=True):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Bold')
 s=get_display(r.reshape(s)) if ar else s;bb=d.textbbox((0,0),s,font=f)
 d.text((round(center[0]-(bb[2]-bb[0])/2-bb[0]),round(center[1]-(bb[3]-bb[1])/2-bb[1])),s,font=f,fill=color)
text('حلول سمعية تناسبك',49,(0,114,109,255),(540,440))
d.rounded_rectangle((455,495,625,500),radius=2,fill=(205,166,81,255))
# The contact line keeps phone and branches on the same baseline.
d.rounded_rectangle((40,1414,1040,1536),radius=30,fill=(8,83,81,245),outline=(89,187,177,255),width=3)
d.ellipse((61,1441,129,1509),outline=(100,205,193,255),width=3)
# Phone glyph as a simple handset mark.
d.line([(83,1457),(79,1464),(81,1474),(89,1484),(99,1491),(109,1492),(114,1486)],fill=(174,235,226,255),width=4);d.line([(83,1457),(89,1464),(84,1469)],fill=(174,235,226,255),width=4);d.line([(102,1486),(109,1492),(114,1486)],fill=(174,235,226,255),width=4)
text('+20 10 04960009',29,(255,255,255,255),(255,1475),False)
d.line((409,1446,409,1505),fill=(103,182,174,255),width=2)
text('القاهرة • الإسماعيلية • السويس • العريش • الشرقية',25,(255,255,255,255),(722,1475))
text('SELA TONE  |  HEARING SOLUTIONS',21,(0,126,120,255),(540,1760),False)
Path('assets/selatone_reel').mkdir(parents=True,exist_ok=True)
im.convert('RGB').save('assets/selatone_reel/background.png')
ff=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff,'-y','-loglevel','error','-i','selatone_hd_reference_audio_temp.mp4','-loop','1','-framerate','30','-i','assets/selatone_reel/background.png','-filter_complex','[0:v]scale=1080:608:flags=lanczos,setsar=1[video];[1:v][video]overlay=0:656:shortest=1,format=yuv420p[out]','-map','[out]','-map','0:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','copy','-movflags','+faststart','selatone_reel_reference_audio.mp4'],check=True)
