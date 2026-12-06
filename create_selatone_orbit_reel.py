"""Native 9:16 Sela Tone animation: linked word handoffs, case-to-services, connected close.
The audio is the user's reference track (including its temporary spoken narration).
"""
import math,subprocess,tempfile,os
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont,ImageSequence,ImageFilter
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
# Build a consistent translucent circular glass badge around each individual object.
def crop_object(path,remove_tile=False):
 im=Image.open(path).convert('RGBA')
 if remove_tile:
  a=np.asarray(im).copy();rgb=a[:,:,:3].astype(np.int16)
  # Keep the teal strokes and transparent antialiasing; discard the pale square tile.
  strength=np.clip((rgb[:,:,1]-rgb[:,:,0]-10)*10,0,255).astype('uint8')
  a[:,:,3]=np.minimum(a[:,:,3],strength);im=Image.fromarray(a,'RGBA')
 box=im.getchannel('A').getbbox()
 return im.crop(box) if box else im

def make_badge(obj):
 im=Image.new('RGBA',(240,240));d=ImageDraw.Draw(im)
 d.ellipse((10,16,232,238),fill=(15,96,91,23))
 d.ellipse((6,6,228,228),fill=(233,252,248,185),outline=(80,195,181,230),width=4)
 d.arc((15,15,219,219),195,310,fill=(255,255,255,220),width=5)
 obj=obj.copy();obj.thumbnail((151,151),Image.Resampling.LANCZOS);im.alpha_composite(obj,((234-obj.width)//2,(234-obj.height)//2))
 return im
caseim.seek(12);case_obj=caseim.convert('RGBA');case_obj=case_obj.crop(case_obj.getchannel('A').getbbox())
items=[('سماعات',crop_object('assets/selatone_reference/in_ear.png')),('فحص سمع',crop_object('assets/selatone_reference/ear.png')),('برمجة',crop_object('assets/selatone_ref_refined/program.png',True)),('متابعة',crop_object('assets/selatone_ref_refined/followup.png',True)),('إكسسوارات',case_obj),('صيانة',crop_object('assets/selatone_reference/service.png'))]
icons=[(make_badge(obj),glyph(label,31,DARK)) for label,obj in items]
blurred_badges={id(icon):icon.filter(ImageFilter.GaussianBlur(2.3)) for icon,_ in icons}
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
logo_top=logo.copy();logo_top.thumbnail((140,185),Image.Resampling.LANCZOS)
d.rounded_rectangle((40,1700,1040,1815),radius=29,fill=(8,79,76,238),outline=(89,184,174,255),width=3)
d.ellipse((62,1723,132,1793),outline=(123,214,203,255),width=3)
d.line([(85,1739),(80,1747),(83,1757),(91,1768),(103,1776),(113,1777),(118,1770)],fill=(191,238,229,255),width=4)
d.line([(85,1739),(91,1746),(86,1751)],fill=(191,238,229,255),width=4)
d.line((410,1730,410,1786),fill=(109,182,174,255),width=2)
draw_center(fixed,texts['number'],258,1757);draw_center(fixed,texts['branches'],722,1757)

def transform_text(img,scale=1,tilt_x=0,tilt_y=0,blur=0,shine=None):
 # Perspective-warped flat text: an editable 2.5D approximation, not an extruded 3D mesh.
 width=max(2,round(img.width*scale));height=max(2,round(img.height*scale))
 im=img.resize((width,height),Image.Resampling.LANCZOS)
 if shine is not None:
  arr=np.asarray(im).copy();alpha=arr[:,:,3].astype(np.float32)/255
  xx=np.arange(width)[None,:];band=np.exp(-((xx-shine*width)/(max(5,width*.08)))**2)*alpha
  for k,c in enumerate((92,241,221)):
   arr[:,:,k]=(arr[:,:,k]*(1-.75*band)+c*.75*band).astype('uint8')
  im=Image.fromarray(arr,'RGBA')
 if abs(tilt_x)>0.1 or abs(tilt_y)>0.1:
  xfactor=max(.06,abs(math.cos(math.radians(tilt_y))));yfactor=max(.06,abs(math.cos(math.radians(tilt_x))))
  pad=round(max(width,height)*.10)+4
  src=np.float32([[0,0],[width-1,0],[width-1,height-1],[0,height-1]])
  centerx=pad+width/2;centery=pad+height/2;halfwidth=width*xfactor/2;halfheight=height*yfactor/2
  skewx=math.sin(math.radians(tilt_x))*min(width*.07,height*.35)
  skewy=math.sin(math.radians(tilt_y))*min(height*.18,width*.05)
  dst=np.float32([[centerx-halfwidth-skewx,centery-halfheight-skewy],[centerx+halfwidth+skewx,centery-halfheight+skewy],[centerx+halfwidth-skewx,centery+halfheight-skewy],[centerx-halfwidth+skewx,centery+halfheight+skewy]])
  matrix=cv2.getPerspectiveTransform(src,dst);out=cv2.warpPerspective(np.asarray(im),matrix,(width+2*pad,height+2*pad),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));im=Image.fromarray(out,'RGBA')
 if blur>.15:im=im.filter(ImageFilter.GaussianBlur(blur))
 return im

def depth_intro(frame,t):
 if .1<=t<1.54:
  u=ease((t-.1)/.55);out=ease((t-1.16)/.38)
  scale=(1.75-.75*u)*(1-.35*out)
  img=transform_text(texts['intro'],scale,blur=(1-u)*8+out*8)
  draw_center(frame,img,540,795,opacity=ease((t-.1)/.15)*(1-out))
  if t>=1.0:
   pulse=ease((t-1.0)/.42);layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);rad=round(50+350*pulse);a=round(75*(1-pulse));d.ellipse((540-rad,795-rad,540+rad,795+rad),outline=(0,145,139,a),width=4);frame.alpha_composite(layer)
 if 1.28<=t<2.78:
  u=ease((t-1.28)/.55);out=ease((t-2.40)/.38)
  img=transform_text(texts['sound'],scale=.72+.28*u+.30*out,tilt_x=-88*(1-u),blur=2*(1-u))
  draw_center(frame,img,540-700*out,1018-223*u,opacity=u*(1-out))
 if 2.43<=t<4.18:
  u=ease((t-2.43)/.62);out=ease((t-3.80)/.38)
  img=transform_text(texts['near'],scale=.16+.84*u+1.05*out,tilt_y=10*(1-u),blur=7*(1-u)+4*out)
  draw_center(frame,img,540,795,opacity=ease((t-2.43)/.22)*(1-out))
 if 3.86<=t<5.98:
  u=ease((t-3.86)/.55);out=ease((t-5.45)/.53)
  img=transform_text(texts['question'],scale=.78+.22*u-.22*out,tilt_y=35*(1-u),blur=8*(1-u)+3*out,shine=(t-4.23)/.64 if 4.23<=t<4.87 else None)
  draw_center(frame,img,540,795-300*out,opacity=ease((t-3.86)/.20)*(1-out))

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
   depth_intro(frame,t)
   if 5.45<=t<10.85:
    ent=ease((t-5.45)/.55);out=ease((n-286)/13)
    draw_center(frame,texts['solutions'],540-140*out,590+240*(1-ent),opacity=ent*(1-out))
   # Case enters with the moving wave, then scales to the exact service-centre position.
   if 5.55<=t<11.15:
    entry=ease((t-5.55)/.70);shrink=ease((t-9.25)/1.40);fade=1-ease((t-10.45)/.65)
    cx=540;cy=980+340*(1-entry)-20*shrink;size=(420-245*shrink)*(.88+.12*entry)*(1+.075*ease((t-6.15)/2.90))
    draw_center(frame,case_at(t),cx,cy,w=size,opacity=entry*fade)
   # Pseudo-3D planetary orbit: perspective, depth-sorted camera-facing badges.
   if 9.55<=t<16.55:
    gather=ease((t-14.90)/1.35);v=1-gather
    title_in=ease((n-303)/10);draw_center(frame,texts['services'],540,410,opacity=title_in*(1-ease((t-14.5)/.4)))
    ring=ease((t-9.9)/.65)*(1-ease((t-14.85)/.55))
    rx,ry=400,169 # y/x ~= cos(65 degrees)
    orbital=(t-10.05)*.64+2.9*gather*gather
    pulse=-math.pi/2+orbital+3.15*max(0,t-10.05)
    orbit_layer=Image.new('RGBA',(W,H));od=ImageDraw.Draw(orbit_layer)
    if ring>.01:
     od.arc((540-rx,960-ry,540+rx,960+ry),180,360,fill=(28,159,149,round(115*ring)),width=3)
    frame.alpha_composite(orbit_layer)
    parts=[]
    for j,(icon,label) in enumerate(icons):
     angle=-math.pi/2+j*math.pi/3+orbital;individual=ease((t-9.65-j*.13)/.5);rad=individual*(1-gather)
     depth=math.sin(angle);cx=540+rx*math.cos(angle)*rad;cy=960+ry*math.sin(angle)*rad
     dist=abs((pulse-angle+math.pi)%(2*math.pi)-math.pi);spot=math.exp(-((dist/.27)**2))*ring
     size=(122+20*(depth+1)/2+16*spot)*(1-.5*gather)
     opacity=individual*v*(.65+.35*(depth+1)/2)
     parts.append((depth,cx,cy,size,opacity,spot,angle,icon,label,individual))
    def draw_badges(front):
     for depth,cx,cy,size,opacity,spot,angle,icon,label,individual in sorted(parts,key=lambda a:a[0]):
      if (depth>=0)!=front:continue
      # A short translucent trail suggests motion blur while the spiral accelerates.
      if gather>.04:
       for k in (2,1):
        oldang=angle-.08*k*gather;ox=540+rx*math.cos(oldang)*individual*(1-gather);oy=960+ry*math.sin(oldang)*individual*(1-gather)
        draw_center(frame,icon,ox,oy,w=size,opacity=opacity*.10*(3-k))
      draw_center(frame,blurred_badges[id(icon)] if depth<0 else icon,cx,cy,w=size,opacity=opacity)
      if spot>.04:
       glow=Image.new('RGBA',(W,H));gd=ImageDraw.Draw(glow);rr=size*.48;gd.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=(30,225,203,round(200*spot*opacity)),width=5);frame.alpha_composite(glow)
      label_op=opacity*ease((t-10.05)/.35)*(1-ease((t-14.75)/.32))*(.72+.28*(depth+1)/2)
      draw_center(frame,label,cx,cy+(size*.56+26)*(1 if front else -1),w=min(150,label.width),opacity=label_op)
    draw_badges(False)
    # Logo is in front of the rear badges but behind the foreground badges.
    logo_in=ease((t-10.50)/.55);impact=math.exp(-((t-16.25)/.20)**2)
    if impact>.02:
     glow=Image.new('RGBA',(W,H));gd=ImageDraw.Draw(glow);gd.ellipse((365,785,715,1135),fill=(31,195,169,round(45*impact)));glow=glow.filter(ImageFilter.GaussianBlur(40));frame.alpha_composite(glow)
    draw_center(frame,logo,540,960,w=(160+90*gather)*(1+.14*impact),opacity=logo_in)
    front_ring=Image.new('RGBA',(W,H));fd=ImageDraw.Draw(front_ring)
    if ring>.01:
     fd.arc((540-rx,960-ry,540+rx,960+ry),0,180,fill=(28,159,149,round(185*ring)),width=4)
     px=540+rx*math.cos(pulse);py=960+ry*math.sin(pulse);fd.ellipse((px-11,py-11,px+11,py+11),fill=(31,212,196,round(240*ring)))
    frame.alpha_composite(front_ring);draw_badges(True)
   if t>=16.55:
    move=ease((t-16.55)/.55);draw_center(frame,logo,540,960-125*move,w=250+60*move)
    draw_center(frame,texts['end'],540,1150,opacity=ease((t-16.9)/.5))
   frame.alpha_composite(fixed)
   top_opacity=1-ease((t-15.0)/1.0)
   if top_opacity>0:
    top=logo_top.copy();top.putalpha(top.getchannel('A').point(lambda a:round(a*top_opacity)));frame.alpha_composite(top,(W-logo_top.width-65,70))
   # A soft accent draws attention to the existing contact strip at the end.
   if t>=17.1:
    a=round(70*ease((t-17.1)/.6));d=ImageDraw.Draw(frame);d.rounded_rectangle((40,1700,1040,1815),radius=29,outline=(155,235,219,a),width=4)
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','selatone_hd_reference_audio_temp.mp4','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-t',str(DURATION),'-movflags','+faststart','selatone_orbit_reel.mp4'],check=True)
