"""Sela Tone adaptation of the reference montage, without narration.
The phone, case, logo, service cutouts and contact strip are existing session assets.
Animation, Arabic text, music and sound effects are recreated; this is not frame-identical.
Run prepare_selatone_reference_assets.py and create_selatone_music_and_sfx.py first.
"""
import math,os,subprocess,tempfile,json
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageSequence
from bidi.algorithm import get_display
W,H=1024,576;FPS=30;DUR=18.3;OUT='selatone_reference_frame_tracked.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();audio=os.environ.get('MUSIC_OUT','/tmp/selatone_instrumental_sfx.wav');assert os.path.exists(audio)
reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});amiri='fonts/Amiri-Bold.ttf';cairo='fonts/Cairo-Variable.ttf'
TEAL=(0,149,145,255);DARK=(25,43,41,255);GOLD=(213,168,80,255);WHITE=(255,255,255,255)
def glyph(s,size,color,ar=True,face='amiri'):
 f=ImageFont.truetype(amiri if face=='amiri' else cairo,size)
 if face!='amiri':f.set_variation_by_name('Bold')
 s=get_display(reshaper.reshape(s)) if ar else s;bb=f.getbbox(s);im=Image.new('RGBA',(bb[2]-bb[0]+20,bb[3]-bb[1]+20));ImageDraw.Draw(im).text((10-bb[0],10-bb[1]),s,font=f,fill=color);return im
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def put(bg,img,cx,cy,w=None,scale=1,opacity=1):
 if opacity<=0:return
 if w is not None:scale=w/img.width
 if scale<=.001:return
 im=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<1:im.putalpha(im.getchannel('A').point(lambda x:round(x*opacity)))
 bg.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
def soundbars(draw,x,y,amp,t,clr=TEAL,span=92):
 for i in range(11):
  v=math.sin(math.pi*(i+1)/12)**.75;h=round(3+amp*v*(.6+.4*math.sin(t*8+i*.42)));xx=round(x+i*span/11);draw.rounded_rectangle((xx,y-h,xx+3,y+h),radius=2,fill=clr)
def program_icon():
 S=3;im=Image.new('RGBA',(250*S,190*S));d=ImageDraw.Draw(im)
 def B(c):return tuple(int(v*S) for v in c)
 d.rounded_rectangle(B((21,20,229,153)),radius=22*S,fill=(212,221,218,150));d.rounded_rectangle(B((16,14,224,147)),radius=22*S,fill=(246,249,245,255),outline=(201,213,207,255),width=3*S);d.rounded_rectangle(B((29,28,211,132)),radius=13*S,fill=(79,175,167,255));d.rounded_rectangle(B((17,149,223,164)),radius=7*S,fill=(239,245,239,255),outline=(190,207,201,255),width=2*S)
 for x,y in [(77,62),(120,95),(163,58)]:
  d.rounded_rectangle(B((x-3,44,x+3,114)),radius=3*S,fill=(222,241,231,255));d.rounded_rectangle(B((x-10,y-7,x+10,y+7)),radius=5*S,fill=(253,250,235,255))
 return im.resize((250,190),Image.Resampling.LANCZOS)
logo_white=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo_white=logo_white.crop(logo_white.getchannel('A').getbbox());logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA');ear=Image.open('assets/selatone_reference/ear.png').convert('RGBA');aid=Image.open('assets/selatone_reference/in_ear.png').convert('RGBA');service=Image.open('assets/selatone_reference/service.png').convert('RGBA');program=program_icon()
casefile=Image.open('assets/user_hearing_case_animation.webp');case=[f.convert('RGBA').copy() for f in ImageSequence.Iterator(casefile)];assert case
text={'sound':glyph('الصوت',100,DARK),'ghost':glyph('الصوت',250,(16,167,156,35)), 'moment':glyph('في كل لحظة',104,DARK), 'details':glyph('كل تفصيلة',90,TEAL),'worthy':glyph('تستاهل تسمعها',104,WHITE),'brand':glyph('سيلا تون',86,GOLD),'solutions':glyph('حلول سمعية',90,DARK),'various':glyph('حلول سمعية متنوعة',97,TEAL),'hearwhite':glyph('تسمعها',115,WHITE),'maint':glyph('صيانة',50,DARK),'prog':glyph('برمجة',50,DARK),'hearing':glyph('سماعات',50,DARK),'earlabel':glyph('السمع',50,DARK),'maint_big':glyph('صيانة',91,TEAL),'prog_big':glyph('برمجة',91,TEAL),'near':glyph('عشان تفضل قريب',90,WHITE),'relevant':glyph('من الأصوات اللي تهمك',90,TEAL),'last':glyph('قريب من الأصوات اللي تهمك',66,DARK),'call':glyph('+20 10 04960009',45,TEAL,False,'cairo')}
key_variants=[glyph('بيف'+'ـ'*n+'رق',102,TEAL) for n in range(0,15)]
# Track reference position, source flashes and product position for every frame.
tracks=json.load(open('assets/reference_rebuild/frame_motion.json'))['frames']
tracked={
 'sound':(glyph('الصوت',110,TEAL),glyph('الصوت',110,WHITE)),
 'phrase':(glyph('الصوت بيفــرق',110,TEAL),glyph('الصوت بيفــرق',110,WHITE)),
 'moment':(glyph('في كل لحظة',110,DARK),glyph('في كل لحظة',110,WHITE)),
 'detail':(glyph('كل تفصيلة',110,TEAL),glyph('كل تفصيلة',110,WHITE)),
 'worthy':(glyph('تستاهل تسمعها',110,TEAL),glyph('تستاهل تسمعها',110,WHITE))}
tracked_phrase=[(glyph('الصوت بيف'+'ـ'*k+'رق',110,TEAL),glyph('الصوت بيف'+'ـ'*k+'رق',110,WHITE)) for k in range(16)]
tracked_moment=[(glyph('في ك'+'ـ'*k+'ل لحظة',110,DARK),glyph('في ك'+'ـ'*k+'ل لحظة',110,WHITE)) for k in range(22)]
various_white=glyph('حلول سمعية متنوعة',97,WHITE);hear_teal=glyph('تسمعها',115,TEAL);near_teal=glyph('عشان تفضل قريب',90,TEAL);relevant_white=glyph('من الأصوات اللي تهمك',90,WHITE);call_white=glyph('+20 10 04960009',45,WHITE,False,'cairo')
# Approved contact strip, always visible. An opaque soft teal glass base ensures readable white text.
strip=Image.open('assets/contact_strip_foreground.png').convert('RGBA').crop((12,570,1267,710));strip=strip.resize((1000,112),Image.Resampling.LANCZOS)
contactbase=Image.new('RGBA',(1000,112));dd=ImageDraw.Draw(contactbase);dd.rounded_rectangle((9,21,990,108),radius=25,fill=(8,74,72,215));contactbase.alpha_composite(strip)
# Brand mark remains small top right like prior versions.
smalllogo=logo.copy();smalllogo.thumbnail((74,78),Image.Resampling.LANCZOS)
with tempfile.TemporaryDirectory(prefix='sela_ref_ad_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(DUR*FPS)):
   t=n/FPS;track=tracks[min(n,len(tracks)-1)];reference_flash=track['red'];reference_dark=track['dark']
   tealbg=reference_flash if (t<4.30 or 6.82<=t<9.10 or 11.58<=t<14.38) else False
   darkbg=reference_dark and t>=16.40
   frame=Image.new('RGBA',(W,H),(4,148,142,255) if tealbg else ((12,39,38,255) if darkbg else (255,255,255,255)));d=ImageDraw.Draw(frame)
   if t<4.30:
    # Actual per-frame tracked bounds from the reference drive the replacement text.
    box=track['box']
    if box is not None:
     x0,y0,x1,y1=box;bw=x1-x0;bh=y1-y0
     name=('sound' if t<.90 else 'phrase') if t<1.85 else ('moment' if t<2.68 else ('detail' if t<3.3 else 'worthy'))
     color_index=1 if tealbg else 0
     if name=='phrase':img=tracked_phrase[min(15,round(15*ease((t-.94)/.45)))][color_index]
     elif name=='moment':img=tracked_moment[min(21,round(21*ease((t-1.96)/.42)))][color_index]
     else:img=tracked[name][color_index]
     scale=min(bw/img.width,bh/img.height)*1.06
     put(frame,img,(x0+x1)/2,(y0+y1)/2,scale=scale)
   elif 4.30<=t<4.67:put(frame,logo,512,230,w=155,opacity=ease((t-4.3)/.12))
   elif 4.67<=t<6.82:
    u=ease((t-4.67)/.48);v=ease((6.82-t)/.12);put(frame,logo,512+410*u,230+65*u,w=155+480*u,opacity=v)
    u2=ease((t-4.8)/.30)*v;put(frame,text['brand'],515,191,scale=.75,opacity=u2);put(frame,text['solutions'],398,269,scale=.77,opacity=u2)
    if t>5.12:d.rounded_rectangle((214,318,round(214+278*ease((t-5.12)/.6)),327),radius=4,fill=(220,177,89,round(255*v)))
   elif 6.82<=t<9.10:
    u=ease((t-6.82)/.18);v=ease((9.10-t)/.10)
    if t<8.50:
     put(frame,various_white if tealbg else text['various'],505,217,scale=.78,opacity=u*v)
    else:
     put(frame,text['hearwhite'] if tealbg else hear_teal,330,235,scale=.85,opacity=u*v)
    period=2*(len(case)-1);pos=int((t-6.82)*24)%period;idx=pos if pos<len(case) else period-pos;box=track.get('phone')
    if box:
     px=(box[0]+box[2])/2;py=(box[1]+box[3])/2;pw=max(35,min(250,(box[2]-box[0])*1.12));put(frame,case[idx],px,py,w=pw,opacity=u*v)
    if t<8.50:put(frame,various_white if tealbg else text['various'],512,393,scale=.34,opacity=ease((t-7.3)/.25)*v)
   elif 9.10<=t<9.85:
    u=ease((t-9.10)/.23);put(frame,logo,512,220,w=165,opacity=u)
   elif 9.85<=t<10.60:
    u=ease((t-9.85)/.25);put(frame,logo,512,232,w=108,opacity=u)
    entries=[(ear,text['earlabel'],245,155),(aid,text['hearing'],755,155),(service,text['maint'],325,340),(program,text['prog'],700,340)]
    for i,(obj,label,x,y) in enumerate(entries):
     v=ease((t-9.85-i*.075)/.23);put(frame,obj,x,y,w=115*(.88+.12*v),opacity=v);put(frame,label,x,y+(110 if i==0 else 80),scale=.65,opacity=v)
   elif 10.60<=t<11.58:
    u=ease((t-10.60)/.23);put(frame,service,595,226,w=215);put(frame,text['maint_big'],280,200,scale=.70,opacity=u);put(frame,text['prog_big'],280,275,scale=.70,opacity=ease((t-10.90)/.20))
   elif 11.58<=t<13.20:
    u=ease((t-11.58)/.15);put(frame,text['near'] if tealbg else near_teal,512,230,scale=.86,opacity=u);soundbars(d,155,250,30,t,GOLD,span=100);soundbars(d,780,250,30,t,GOLD,span=100)
   elif 13.20<=t<14.38:
    u=ease((t-13.2)/.25);put(frame,relevant_white if tealbg else text['relevant'],512,245,scale=.68+.07*u,opacity=u);soundbars(d,155,248,15,t,WHITE if tealbg else TEAL);soundbars(d,795,248,15,t,WHITE if tealbg else TEAL)
   elif 14.38<=t<16.45:
    u=ease((t-14.38)/.28);v=ease((16.45-t)/.25);put(frame,logo,512,185,w=180,opacity=u*v);put(frame,text['last'],512,365,scale=.72,opacity=u*v)
   else:
    u=ease((t-16.45)/.35);put(frame,logo_white if darkbg else logo,512,170,w=205,opacity=u);put(frame,call_white if darkbg else text['call'],512,346,scale=.82,opacity=u)
   if not tealbg and not darkbg and not (4.30<=t<4.67):frame.alpha_composite(smalllogo,(W-smalllogo.width-22,22))
   elif tealbg or darkbg:
    white=logo_white.copy();white.thumbnail((74,78),Image.Resampling.LANCZOS);frame.alpha_composite(white,(W-white.width-22,22))
   frame.alpha_composite(contactbase,(12,H-112-4));p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True)
