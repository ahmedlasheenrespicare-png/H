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
# Animated low-resolution gradient is scaled smoothly, while text is drawn at native resolution.
GX=np.linspace(0,1,270,dtype=np.float32)[None,:];GY=np.linspace(0,1,480,dtype=np.float32)[:,None]
def glow_at(cx,cy,sx,sy):return np.exp(-(((GX-cx)/sx)**2+((GY-cy)/sy)**2))
def dark_mix(t):return ease((t-15.55)/1.0)
def dynamic_background(t):
 base=np.empty((480,270,3),np.float32);base[:]=[244,249,249]
 # Luminous pastel corners move throughout, with restrained strength.
 g1=glow_at(.13+.08*math.sin(t*.32),.15+.08*math.cos(t*.25),.38,.32)
 g2=glow_at(.87+.07*math.sin(t*.23+2),.72+.08*math.cos(t*.31),.40,.35)
 for k in range(3):base[:,:,k]+=g1*[-22,0,-2][k]+g2*[-13,-1,4][k]
 # Concentrated teal and warm-gold halo expands behind the case.
 case_in=ease((t-5.6)/.8)*(1-ease((t-9.45)/.8))
 grow=.18+.10*ease((t-6.0)/3.2)
 halo=glow_at(.50,.51,grow,grow*.75)*case_in
 gold=glow_at(.57,.47,grow*.65,grow*.52)*case_in
 base[:,:,0]+=-18*halo+7*gold;base[:,:,1]+=2*halo+2*gold;base[:,:,2]+=-1*halo-9*gold
 # A slow rotating, pale gradient behind the orbit.
 orbit_in=ease((t-9.7)/.75)*(1-ease((t-15.1)/.8));angle=(t-10)*.38
 og=glow_at(.5+.21*math.cos(angle),.50+.11*math.sin(angle),.3,.22)*orbit_in
 base[:,:,0]-=15*og;base[:,:,1]+=2*og;base[:,:,2]+=2*og
 dm=dark_mix(t);base=base*(1-dm)+np.array([6,59,64],np.float32)*dm
 return Image.fromarray(np.clip(base,0,255).astype('uint8'),'RGB').resize((W,H),Image.Resampling.BILINEAR).convert('RGBA')
# A pair of adjacent glass pills; the number and branches remain on one baseline.
logo_top=logo.copy();logo_top.thumbnail((140,185),Image.Resampling.LANCZOS)
CW,CH=1040,180
base=Image.new('RGBA',(CW,CH));shadow=Image.new('RGBA',(CW,CH));sd=ImageDraw.Draw(shadow)
sd.rounded_rectangle((4,26,371,149),radius=34,fill=(0,46,43,65));sd.rounded_rectangle((385,26,1036,149),radius=34,fill=(0,46,43,65));shadow=shadow.filter(ImageFilter.GaussianBlur(10));base.alpha_composite(shadow)
bd=ImageDraw.Draw(base)
for rect in [(5,13,371,136),(385,13,1035,136)]:
 bd.rounded_rectangle(rect,radius=32,fill=(5,89,85,239),outline=(100,199,187,255),width=3)
 bd.arc((rect[0]+4,rect[1]+3,rect[2]-4,rect[3]-3),190,290,fill=(219,255,248,95),width=2)
phone=Image.new('RGBA',(78,78));pd=ImageDraw.Draw(phone)
pd.ellipse((5,5,73,73),outline=(134,224,211,255),width=3)
pd.line([(27,20),(22,29),(25,39),(33,50),(45,58),(55,59),(60,52)],fill=(220,255,250,255),width=4)
pd.line([(27,20),(33,27),(28,32)],fill=(220,255,250,255),width=4)
pd.line([(49,53),(55,59),(60,52)],fill=(220,255,250,255),width=4)
branch_names=['القاهرة','الإسماعيلية','السويس','العريش','الشرقية']
def branch_glyph(name,color):
 im=glyph(name,24,color);return im.crop(im.getchannel('A').getbbox())
branch_white=[branch_glyph(name,WHITE) for name in branch_names]
branch_lit=[branch_glyph(name,(137,246,225,255)) for name in branch_names]
cta=glyph('احجز فحصك الآن',43,(0,126,119,255));cta_white=glyph('احجز فحصك الآن',43,WHITE);end_white=glyph('سيلا تون لحلول السمع',61,WHITE)

def draw_contact(frame,t):
 ent=ease(t/.62);end=ease((t-16.4)/.75)
 if ent<=0:return
 layer=base.copy();ld=ImageDraw.Draw(layer)
 # Every four seconds, a quiet ring and a few degrees of handset wiggle.
 phase=(t%4)/.75;ring=(1-ease(phase)) if phase<1 else 0
 if ring>0:
  rr=34+22*(1-ring);ld.ellipse((65-rr,74-rr,65+rr,74+rr),outline=(103,236,218,round(150*ring)),width=3)
 angle=5*math.sin(t*24)*ring
 ph=phone.rotate(angle,resample=Image.Resampling.BICUBIC,expand=False)
 layer.alpha_composite(ph,(26,35));draw_center(layer,texts['number'],230,75)
 # Arabic place names progress from right to left in the user's stated order.
 right=1010
 active=max(0,int(max(0,t-.65)//3))%len(branch_names)
 phase=max(0,(t-.65)%3)/3
 level=math.sin(math.pi*phase)**2 if t>=.65 else 0
 for j,(normal,lit) in enumerate(zip(branch_white,branch_lit)):
  cx=right-normal.width/2;strength=level if j==active else 0
  draw_center(layer,normal,cx,75,opacity=1-strength*.65)
  draw_center(layer,lit,cx,75,scale=1+.05*strength,opacity=strength)
  right-=normal.width+8
  if j<len(branch_names)-1:
   ld.ellipse((right+1,72,right+5,76),fill=(170,228,218,210));right-=10
 # Two soft, clipped, oblique light sweeps across both pills.
 for at in (5,12):
  u=(t-at)/.75
  if 0<=u<=1:
   sweep=Image.new('RGBA',(CW,CH));gd=ImageDraw.Draw(sweep);cx=-100+1240*u
   gd.polygon([(cx-40,140),(cx+20,8),(cx+65,8),(cx+5,140)],fill=(195,255,242,70));sweep=sweep.filter(ImageFilter.GaussianBlur(13))
   mask=Image.new('L',(CW,CH));md=ImageDraw.Draw(mask);md.rounded_rectangle((5,13,371,136),radius=32,fill=255);md.rounded_rectangle((385,13,1035,136),radius=32,fill=255)
   sweep.putalpha(Image.fromarray(np.minimum(np.asarray(sweep.getchannel('A')),np.asarray(mask)).astype('uint8')));layer.alpha_composite(sweep)
 # Simulate an X-axis tilt on entry and a gentle 2.5 percent rise at the end.
 width=round(CW*(1+.025*end));height=max(1,round(CH*(.62+.38*ent)*(1+.025*end)))
 layer=layer.resize((width,height),Image.Resampling.LANCZOS)
 if ent<1:layer.putalpha(layer.getchannel('A').point(lambda a:round(a*ent)))
 frame.alpha_composite(layer,(round((W-width)/2),round(1668+140*(1-ent)-20*end)))
 draw_center(frame,cta,540,1602,w=min(450,cta.width),opacity=ease((t-16.4)/.6)*(1-dark_mix(t)));draw_center(frame,cta_white,540,1602,w=min(450,cta_white.width),opacity=ease((t-16.4)/.6)*dark_mix(t))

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
   t=n/FPS;frame=dynamic_background(t);wave_layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(wave_layer)
   # One continuous moving sound wave connects each scene, without a framing box.
   for j in range(3):
    pts=[]
    for xx in range(-30,1111,12):
     envelope=math.exp(-((xx-540)/590)**2)
     beats=sum(math.exp(-((t-v)/.22)**2) for v in (.15,1.28,2.43,3.86));yy=1020+j*20+envelope*(20+j*9)*(1+1.2*beats)*math.sin(xx/155+t*1.5+j*.6)
     pts.append((xx,round(yy)))
    dm=dark_mix(t);wave_col=(round(105*dm),round(140+70*dm),round(133+65*dm),28+10*j);d.line(pts,fill=wave_col,width=3)
   frame.alpha_composite(wave_layer);d=ImageDraw.Draw(frame)
   # Gentle radar rings and sparse drifting light particles behind the service orbit.
   if 9.8<=t<15.9:
    strength=ease((t-9.8)/.5)*(1-ease((t-15.15)/.75));layer=Image.new('RGBA',(W,H));ld=ImageDraw.Draw(layer)
    for k in range(2):
     phase=((t-9.8)/1.8+k*.5)%1;rad=round(65+680*phase);alpha=round(40*strength*(1-phase))
     ld.ellipse((540-rad,960-rad,540+rad,960+rad),outline=(0,150,140,alpha),width=3)
    for k in range(22):
     px=round(80+(k*173)%920+12*math.sin(t*.6+k));py=round(1350-((t*30+k*79)%950));rr=2+(k%3)
     ld.ellipse((px-rr,py-rr,px+rr,py+rr),fill=(0,165,150,round((22+k%3*8)*strength)))
    frame.alpha_composite(layer);d=ImageDraw.Draw(frame)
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
    draw_center(frame,logo,540,960,w=(160+90*gather)*(1+.14*impact),opacity=logo_in*(1-dark_mix(t)));draw_center(frame,logo_white,540,960,w=(160+90*gather)*(1+.14*impact),opacity=logo_in*dark_mix(t))
    front_ring=Image.new('RGBA',(W,H));fd=ImageDraw.Draw(front_ring)
    if ring>.01:
     fd.arc((540-rx,960-ry,540+rx,960+ry),0,180,fill=(28,159,149,round(185*ring)),width=4)
     px=540+rx*math.cos(pulse);py=960+ry*math.sin(pulse);fd.ellipse((px-11,py-11,px+11,py+11),fill=(31,212,196,round(240*ring)))
    frame.alpha_composite(front_ring);draw_badges(True)
   if t>=16.55:
    move=ease((t-16.55)/.55);draw_center(frame,logo_white,540,960-125*move,w=250+60*move)
    draw_center(frame,end_white,540,1150,opacity=ease((t-16.9)/.5))
   draw_contact(frame,t)
   top_opacity=1-ease((t-15.0)/1.0)
   if top_opacity>0:
    top=logo_top.copy();top.putalpha(top.getchannel('A').point(lambda a:round(a*top_opacity)));frame.alpha_composite(top,(W-logo_top.width-65,70))
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','selatone_reel_half_second_fade.mp4','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-t',str(DURATION),'-movflags','+faststart','selatone_color_evolution_reel.mp4'],check=True)
