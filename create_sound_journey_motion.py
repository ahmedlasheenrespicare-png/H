"""A continuous 2.5D side-glide interpretation of the approved sound journey storyboard.
Assets originate in this repository; no original 3D camera or recovered 3D source is implied.
"""
import math,os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageSequence
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
W,H,FPS,DUR=1440,1152,60,14.5
ff=imageio_ffmpeg.get_ffmpeg_exe();r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def glyph(s,size,color=(6,103,98,255)):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Bold');s=get_display(r.reshape(s));b=f.getbbox(s);im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(im).text((12-b[0],12-b[1]),s,font=f,fill=color);return im
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def paste(im,img,cx,cy,w=None,opacity=1):
 if opacity<=.001:return
 scale=(w/img.width if w else 1);img=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<.999:img.putalpha(img.getchannel('A').point(lambda a:round(a*opacity)))
 im.alpha_composite(img,(round(cx-img.width/2),round(cy-img.height/2)))
def mkcard(path,w,h):
 src=Image.open(path).convert('RGB');src=ImageOps.fit(src,(w,h),Image.Resampling.LANCZOS,centering=(.5,.72)).convert('RGBA');mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=30,fill=255);src.putalpha(mask)
 canv=Image.new('RGBA',(w+100,h+100));shadow=Image.new('RGBA',canv.size);ImageDraw.Draw(shadow).rounded_rectangle((55,65,w+55,h+65),radius=30,fill=(20,50,45,45));canv.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(17)));canv.alpha_composite(src,(50,50));return canv
caseimg=Image.open('assets/user_hearing_case_animation.webp');frames=[x.convert('RGBA').copy() for x in ImageSequence.Iterator(caseimg)]
cards=[mkcard('assets/story_laughter.png',330,490),mkcard('assets/story_connection.png',330,490),mkcard('assets/story_care.png',330,490)]
icons=[Image.open('assets/selatone_reference/'+k+'.png').convert('RGBA') for k in ['ear','in_ear','service']]
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA')
txt={k:glyph(v,s) for k,v,s in [('start','رحلة الصوت',80),('product','حلول سمعية تناسبك',57),('moments','نسمع لنكون أقرب',65),('care','رعاية تبدأ بالاستماع',61),('closing','الصوت يقرّبنا',88),('tail','في كل لحظة',59),('end','سيلا تون لحلول السمع',36)]}
labels=[glyph(x,33) for x in ['فحص السمع','سماعات','الصيانة']]
# Continuous world: one scalar camera position travels monotonically across four stations.
# The movement is 2.5D (scaled sprites and parallax), not a WebGL 3D camera.
def cam(t):
 if t<.6:return 360*(t/.6)**2*.3
 if t<8.2:return 108+(t-.6)*525
 return 4098
with tempfile.TemporaryDirectory(prefix='sound_journey_') as td:
 silent=os.path.join(td,'silent.mp4');proc=subprocess.Popen([ff,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(DUR*FPS)):
   t=n/FPS;c=cam(t);final=ease((t-9.25)/.75)
   im=Image.new('RGBA',(W,H),(249,251,251,255));d=ImageDraw.Draw(im)
   # Stationary studio background, moving wave tracks the monotonic camera.
   for j in range(4):
    pts=[]
    for x in range(-10,W+20,8):
     wy=620+180*final+j*14+math.sin((x+c*.42)/170+j*.5)*((22+j*5)*(1-.55*final));pts.append((x,round(wy)))
    d.line(pts,fill=(39,156,148,80-j*13),width=3)
   # Motion elements are placed in the same virtual world, never hard-cut.
   fade=1-final
   paste(im,txt['start'],730-c,360,opacity=fade*(1-ease((t-.75)/.45)));idx=int(t*14)%(2*(len(frames)-1));idx=idx if idx<len(frames) else 2*(len(frames)-1)-idx
   paste(im,frames[idx],1040-c,675,570,fade);paste(im,txt['product'],1160-c,300,opacity=fade)
   for j,card in enumerate(cards):
    world=1850+j*430;dx=world-c;lift=math.sin(min(1,max(0,(t-2-j*.28)/.7))*math.pi/2)*35
    paste(im,card,dx,620-lift,390,fade)
   paste(im,txt['moments'],2280-c,940,opacity=fade)
   for j,icon in enumerate(icons):
    dx=3300+j*350-c;paste(im,icon,dx,610,170,fade);paste(im,labels[j],dx,790,opacity=fade)
   paste(im,txt['care'],3640-c,300,opacity=fade)
   paste(im,logo,4300-c,600,210,fade)
   # Final title emerges on the same plane; wave remains continuous beneath it.
   paste(im,logo,720,345,190,final);paste(im,txt['closing'],720,570,opacity=ease((t-10.05)/.45));paste(im,txt['tail'],720,675,opacity=ease((t-10.35)/.45));paste(im,txt['end'],720,900,opacity=ease((t-10.65)/.5))
   # Four tiny marks hover in the studio until the end card.
   for j,(x,y) in enumerate([(80,95),(1350,95),(95,1045),(1335,1045)]):paste(im,logo,x+7*math.sin(t*.7+j),y+8*math.cos(t*.5+j),45,0.45+0.3*final)
   proc.stdin.write(im.convert('RGB').tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise RuntimeError('video encode failed')
 subprocess.run([ff,'-y','-v','error','-i',silent,'-i','assets/user_audio/universfield-inspiring-technology-143015.mp3','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','afade=t=out:st=14.0:d=0.5','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart','sound_journey_motion_preview.mp4'],check=True)
