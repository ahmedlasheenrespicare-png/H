"""Native 9:16 Sela Tone animation: linked word handoffs, case-to-services, connected close.
The audio is the user's reference track (including its temporary spoken narration).
"""
import math,subprocess,tempfile,os
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
import arabic_reshaper,imageio_ffmpeg
from bidi.algorithm import get_display
W,H,FPS,DURATION=1080,1920,30,20.30
ff=imageio_ffmpeg.get_ffmpeg_exe();font='fonts/Cairo-Variable.ttf'
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
TEAL=(0,130,125,255);DARK=(20,60,57,255);GOLD=(196,157,74,255);WHITE=(255,255,255,255)
def glyph(s,size,color=TEAL,arabic=True):
 f=ImageFont.truetype(font,size);f.set_variation_by_name('Bold')
 s=get_display(r.reshape(s)) if arabic else s;b=f.getbbox(s)
 im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),s,font=f,fill=color);return im
texts={
 'intro':glyph('في سيلا تون',83), 'sound':glyph('الصوت',110), 'near':glyph('دايمًا أقرب',100),
 'question':glyph('عايز تسمع بوضوح؟',70), 'solutions':glyph('حلول تناسبك',86),
 'services':glyph('حلول سمعية متكاملة',64), 'end':glyph('سيلا تون لحلول السمع',61),
 'number':glyph('+20 10 04960009',29,WHITE,False),
 'branches':glyph('القاهرة • الإسماعيلية • السويس • العريش • الشرقية',25,WHITE),
}
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA')
logo_white=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo_white=logo_white.crop(logo_white.getchannel('A').getbbox())
caseim=Image.open('assets/user_hearing_case_animation.webp');case=[f.convert('RGBA').copy() for f in ImageSequence.Iterator(caseim)]
icons=[]
for label,path in [('سماعات','assets/selatone_reference_edit/food.png'),('فحص سمع','assets/selatone_reference_edit/vegetables.png'),('برمجة','assets/selatone_ref_refined/program.png'),('متابعة','assets/selatone_ref_refined/followup.png'),('إكسسوارات','assets/selatone_reference_edit/cards.png'),('صيانة','assets/selatone_reference_edit/pharmacy.png')]:
 icons.append((Image.open(path).convert('RGBA'),glyph(label,34,DARK)))
def ease(v):
 v=max(0,min(1,v));return v*v*(3-2*v)
def draw_center(bg,img,cx,cy,w=None,scale=1,opacity=1):
 if opacity<=.001:return
 if w is not None:scale=w/img.width
 if scale<=.001:return
 z=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<.999:z.putalpha(z.getchannel('A').point(lambda a:round(a*opacity)))
 bg.alpha_composite(z,(round(cx-z.width/2),round(cy-z.height/2)))
def case_at(t):
 period=2*(len(case)-1);v=max(0,(t-5.6)*12)%period;p=v if v<len(case)-1 else period-v;lo=int(p);return Image.blend(case[lo],case[min(lo+1,len(case)-1)],p-lo)
# Build a subtle pale vertical wash once; the moving sound lines are drawn separately.
y=np.arange(H)[:,None];x=np.arange(W)[None,:];glow=np.exp(-(((x-800)/650)**2+((y-340)/900)**2))
bg=np.empty((H,W,3),dtype=np.uint8)
bg[:,:,0]=np.clip(248-5*y/H-4*glow,0,255);bg[:,:,1]=np.clip(252-4*y/H+1*glow,0,255);bg[:,:,2]=np.clip(251-3*y/H+1*glow,0,255)
bg=Image.fromarray(bg,'RGB').convert('RGBA')
# Brand and contact line are genuinely independent of the moving scenes.
fixed=Image.new('RGBA',(W,H));d=ImageDraw.Draw(fixed)
logo_top=logo.copy();logo_top.thumbnail((140,185),Image.Resampling.LANCZOS);fixed.alpha_composite(logo_top,(W-logo_top.width-65,70))
d.rounded_rectangle((40,1700,1040,1815),radius=29,fill=(8,79,76,238),outline=(89,184,174,255),width=3)
d.ellipse((62,1723,132,1793),outline=(123,214,203,255),width=3)
d.line([(85,1739),(80,1747),(83,1757),(91,1768),(103,1776),(113,1777),(118,1770)],fill=(191,238,229,255),width=4)
d.line([(85,1739),(91,1746),(86,1751)],fill=(191,238,229,255),width=4)
d.line((410,1730,410,1786),fill=(109,182,174,255),width=2)
draw_center(fixed,texts['number'],258,1757);draw_center(fixed,texts['branches'],722,1757)

def slide_word(frame,img,t,start,end,y=795):
 # At a handoff the outgoing word moves left and the next arrives from the right.
 entry=ease((t-start)/.42);exit=ease((t-(end-.42))/.42)
 alpha=entry*(1-exit)
 x=540+650*(1-entry)-650*exit
 draw_center(frame,img,x,y,scale=.96+.04*entry,opacity=alpha)

with tempfile.TemporaryDirectory(prefix='sela_connected_') as td:
 silent=os.path.join(td,'frames.mp4')
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(DURATION*FPS)):
   t=n/FPS;frame=bg.copy();wave_layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(wave_layer)
   # One continuous moving sound wave connects each scene, without a framing box.
   for j in range(3):
    pts=[]
    for xx in range(-30,1111,12):
     envelope=math.exp(-((xx-540)/590)**2)
     yy=1020+j*20+envelope*(20+j*9)*math.sin(xx/155+t*1.5+j*.6)
     pts.append((xx,round(yy)))
    d.line(pts,fill=(0,140,133,28+10*j),width=3)
   frame.alpha_composite(wave_layer);d=ImageDraw.Draw(frame)
   for key,start,end in [('intro',.10,1.54),('sound',1.18,2.75),('near',2.40,4.18),('question',3.83,5.95)]:
    if start<=t<end:slide_word(frame,texts[key],t,start,end)
   if 5.45<=t<10.85:
    ent=ease((t-5.45)/.45);out=ease((t-10.15)/.55)
    draw_center(frame,texts['solutions'],540+160*(1-ent)-140*out,590,opacity=ent*(1-out))
   # Case enters with the moving wave, then scales to the exact service-centre position.
   if 5.55<=t<11.15:
    entry=ease((t-5.55)/.70);shrink=ease((t-9.25)/1.40);fade=1-ease((t-10.45)/.65)
    cx=540+490*(1-entry);cy=980-20*shrink;size=(420-245*shrink)*(.88+.12*entry)
    draw_center(frame,case_at(t),cx,cy,w=size,opacity=entry*fade)
   # The service icons fan out from the case position and return there at the end.
   if 9.55<=t<16.55:
    fan=ease((t-9.55)/.9);gather=ease((t-14.90)/1.35);v=1-gather
    title_in=ease((t-10.0)/.35);draw_center(frame,texts['services'],540,410,opacity=title_in*(1-ease((t-14.5)/.4)))
    ring=ease((t-9.9)/.65)*(1-ease((t-14.85)/.55))
    # Line fades rather than switching off as the icons gather.
    if ring>.01:d.arc((215,625,865,1295),0,360,fill=(195,157,79,round(130*ring)),width=4)
    for j,(icon,label) in enumerate(icons):
     angle=-math.pi/2+j*math.pi/3;individual=ease((t-9.65-j*.13)/.5);radius=individual*(1-gather)
     cx=540+325*math.cos(angle)*radius;cy=960+335*math.sin(angle)*radius
     size=(140+28*individual)*(1-.5*gather)
     draw_center(frame,icon,cx,cy,w=size,opacity=individual*v)
     draw_center(frame,label,cx,cy+105,w=min(178,label.width),opacity=individual*v*ease((t-10.05-j*.13)/.32)*(1-ease((t-14.85)/.30)))
    # The case resolves into the Sela Tone mark in the same central position.
    logo_in=ease((t-10.50)/.55);draw_center(frame,logo,540,960,w=160+90*gather,opacity=logo_in)
   if t>=16.55:
    move=ease((t-16.55)/.55);draw_center(frame,logo,540,960-125*move,w=250+60*move)
    draw_center(frame,texts['end'],540,1150,opacity=ease((t-16.9)/.5))
   frame.alpha_composite(fixed)
   # A soft accent draws attention to the existing contact strip at the end.
   if t>=17.1:
    a=round(70*ease((t-17.1)/.6));d=ImageDraw.Draw(frame);d.rounded_rectangle((40,1700,1040,1815),radius=29,outline=(155,235,219,a),width=4)
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','selatone_hd_reference_audio_temp.mp4','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-t',str(DURATION),'-movflags','+faststart','selatone_connected_reel.mp4'],check=True)
