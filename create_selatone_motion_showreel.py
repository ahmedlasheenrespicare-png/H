"""15-second energetic Sela Tone motion-design showreel; original assets and user-supplied music.
2D/2.5D procedural animation, no claim of real 3D rendering.
"""
import math,os,subprocess,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageSequence
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
W,H,FPS,DUR=1440,1152,60,15
ff=imageio_ffmpeg.get_ffmpeg_exe();r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});FONT='fonts/Cairo-Variable.ttf'
CREAM=(247,250,248,255);INK=(5,44,43,255);TEAL=(0,145,137,255);MINT=(174,235,218,255);GOLD=(222,177,87,255);WHITE=(255,255,255,255)
def glyph(s,size,col=INK,ar=True):
 f=ImageFont.truetype(FONT,size);f.set_variation_by_name('Bold');s=get_display(r.reshape(s)) if ar else s;b=f.getbbox(s);im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(im).text((12-b[0],12-b[1]),s,font=f,fill=col);return im
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def out(t,a,d):return ease((t-a)/d)
def paste(dst,img,cx,cy,w=None,scale=1,opacity=1,angle=0):
 if opacity<=.001:return
 if w is not None:scale=w/img.width
 if scale<=.001:return
 im=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if angle:im=im.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
 if opacity<.999:im.putalpha(im.getchannel('A').point(lambda v:round(v*opacity)))
 dst.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
def portrait(path,w,h):
 im=ImageOps.fit(Image.open(path).convert('RGB'),(w,h),Image.Resampling.LANCZOS,centering=(.5,.72)).convert('RGBA');mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=35,fill=255);im.putalpha(mask);return im
imcase=Image.open('assets/user_hearing_case_animation.webp');case=[i.convert('RGBA').copy() for i in ImageSequence.Iterator(imcase)]
images=[portrait('assets/story_laughter.png',410,560),portrait('assets/story_connection.png',410,560),portrait('assets/story_care.png',410,560)]
icons=[Image.open('assets/selatone_reference/'+x+'.png').convert('RGBA') for x in ['ear','in_ear','service']]
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA');white_logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');white_logo=white_logo.crop(white_logo.getchannel('A').getbbox())
T={}
for key,s,size,col in [('sound','الصوت',210,INK),('diff','يفرق',205,TEAL),('moment','في كل لحظة',109,WHITE),('hear','اسمع',155,INK),('clear','أوضح',155,TEAL),('connection','نسمع لنكون أقرب',89,INK),('care','كل تفصيلة تهم',96,WHITE),('services','حلول سمعية متكاملة',93,INK),('ear','فحص السمع',42,INK),('aid','سماعات',42,INK),('svc','صيانة وبرمجة',42,INK),('close','الصوت يقرّبنا',122,WHITE),('tail','في كل لحظة',72,MINT),('brand','سيلا تون لحلول السمع',37,WHITE)]:T[key]=glyph(s,size,col)
small=glyph('SELA TONE    /    HEARING SOLUTIONS',22,INK,False)
# Fade-in/out masking confines each piece while the energetic background carries through.
def vis(t,a,b):return out(t,a,.20)*(1-out(t,b-.22,.22))
def draw_wave(d,t,cy=580,col=(5,151,138,155),amplitude=45):
 for j in range(5):
  pts=[]
  for x in range(-20,W+21,10):
   envelope=math.exp(-((x-720)/650)**2);y=cy+(j-2)*19+math.sin(x/116-t*5+j*.4)*amplitude*envelope;pts.append((x,round(y)))
  d.line(pts,fill=col,width=3)
with tempfile.TemporaryDirectory(prefix='sela_showreel_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(FPS*DUR):
   t=n/FPS;dark=2.55<=t<3.65 or 8.85<=t<10.25 or t>=12.50
   im=Image.new('RGBA',(W,H),INK if dark else CREAM);d=ImageDraw.Draw(im)
   if not dark:
    # Thin editorial grid and moving geometric shapes add detail without obscuring type.
    for x in range(0,W,120):d.line((x,0,x,H),fill=(235,244,240,255),width=1)
    d.ellipse((1040+90*math.sin(t*.7),-220,1730+90*math.sin(t*.7),470),fill=(196,240,226,110))
    d.ellipse((-260,860,-10,1110),outline=(0,145,137,55),width=3)
   else:
    for i in range(8):
     x=round((i*227+t*24)%W);d.line((x,0,x,H),fill=(10,55,52,255),width=1)
   if t<2.65:
    u=out(t,.08,.42);v=vis(t,0,2.65);paste(im,T['sound'],720+260*(1-u),435,opacity=v);u2=out(t,.68,.38);paste(im,T['diff'],720-260*(1-u2),690,opacity=v*u2)
    draw_wave(d,t,560,(7,156,141,130),40);d.rounded_rectangle((120,930,round(120+800*out(t,.35,1.7)),937),radius=3,fill=TEAL)
   if 2.55<=t<3.65:
    v=vis(t,2.55,3.65);paste(im,T['moment'],720,540,scale=.8+.2*out(t,2.55,.35),opacity=v);draw_wave(d,t,720,(119,222,204,160),32)
   if 3.55<=t<6.0:
    v=vis(t,3.55,6.0);u=out(t,3.55,.5);paste(im,T['hear'],255-140*(1-u),400,opacity=v);paste(im,T['clear'],1180+140*(1-u),735,opacity=v)
    idx=int((t-3.55)*22)%(2*(len(case)-1));idx=idx if idx<len(case) else 2*(len(case)-1)-idx
    d.ellipse((400,260,1040,900),outline=(9,164,149,95),width=4);paste(im,case[idx],720,575,w=590*(.8+.2*u),opacity=v,angle=2*math.sin(t*2))
   if 5.9<=t<8.95:
    v=vis(t,5.9,8.95);paste(im,T['connection'],720,195,opacity=v*out(t,6,.4))
    for j,card in enumerate(images):
     u=out(t,6.0+j*.18,.55);x=240+j*480;y=650+130*(1-u)+25*math.sin(t*1.7+j)
     paste(im,card,x,y,w=410*(.9+.1*u),opacity=v*u,angle=(-3+j*3)*(1-u))
   if 8.85<=t<10.25:
    v=vis(t,8.85,10.25);paste(im,T['care'],720,540,scale=.85+.15*out(t,8.9,.35),opacity=v);draw_wave(d,t,740,(106,223,199,145),25)
   if 10.15<=t<12.6:
    v=vis(t,10.15,12.6);paste(im,T['services'],720,220,opacity=v)
    for j,(icon,key) in enumerate(zip(icons,['ear','aid','svc'])):
     u=out(t,10.25+j*.17,.50);x=300+j*420;y=610+120*(1-u)
     d.ellipse((x-165,y-165,x+165,y+165),outline=(14,155,141,100),width=3)
     paste(im,icon,x,y,w=210*(.8+.2*u),opacity=v*u);paste(im,T[key],x,865,opacity=v*u)
   if t>=12.5:
    u=out(t,12.5,.6);paste(im,white_logo,720,320,w=200,opacity=u);paste(im,T['close'],720,585,opacity=out(t,12.75,.45));paste(im,T['tail'],720,730,opacity=out(t,13.05,.45));paste(im,T['brand'],720,935,opacity=out(t,13.35,.35));draw_wave(d,t,830,(108,214,194,60),14)
   if not dark:paste(im,small,720,1060,opacity=.65)
   p.stdin.write(im.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('video encoding failed')
 subprocess.run([ff,'-y','-v','error','-i',silent,'-i','assets/user_audio/universfield-inspiring-technology-143015.mp3','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','afade=t=out:st=14.5:d=0.5','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart','selatone_dynamic_showreel.mp4'],check=True)
