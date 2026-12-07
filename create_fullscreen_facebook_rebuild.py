"""Rebuild the supplied landscape ad into a native, full-screen 9:16 layout.
Pictures are excerpts of the supplied flat video; Arabic copy is redrawn. Original audio is retained.
"""
import os,math,subprocess,tempfile
import numpy as np
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageDraw,ImageFont,ImageOps
W,H,FPS,N=1080,1920,30,653
ff=imageio_ffmpeg.get_ffmpeg_exe()
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
font='fonts/Cairo-Variable.ttf';A='assets/vertical_rebuild'
def text(s,size,color,ar=True):
 f=ImageFont.truetype(font,size);f.set_variation_by_name('Bold' if ar else 'SemiBold');s=get_display(r.reshape(s)) if ar else s;b=f.getbbox(s);im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(im).text((12-b[0],12-b[1]),s,font=f,fill=color);return im
black=(11,28,27,255);teal=(0,146,133,255);white=(255,255,255,255)
T={'brand':text('صلة تون',110,black),'eng':text('SELA TONE',76,black,False),'sub':text('للحلول السمعية',45,teal),
 'headline':text('أحدث السماعات',87,white),'countries':text('الأوروبية والأمريكية',66,white),'services':text('ومختلف الخدمات السمعية',47,black),
 'repair1':text('برمجة وصيانة',88,white),'repair2':text('مختلف السماعات',82,white),
 'our':text('بنقدملك',70,black),'card1':text('برمجة سماعات التأمين الصحي',39,black),'card1sub':text('خدمات صيانة ومتابعة دورية',34,teal),
 'card2':text('برمجة سماعات نفقة الدولة',40,black),'card2sub':text('مع متابعة وصيانة دورية',34,teal),
 'card3':text('برمجة وصيانة',46,black),'card3sub':text('مختلف السماعات',40,teal),
 'tag':text('Your link for better hearing',39,black,False)}
photos={k:Image.open(os.path.join(A,k+'.png')).convert('RGB') for k in ['woman','elder','child','card_insurance','card_state','card_repair']}
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA');logo.thumbnail((125,170),Image.Resampling.LANCZOS)
# Native-sized, continuous background; no horizontal video frame or blurred letterbox.
y=np.arange(H)[:,None];x=np.arange(W)[None,:];z=np.exp(-(((x-120)/500)**2+((y-500)/1100)**2));arr=np.empty((H,W,3),np.uint8);arr[:,:,0]=np.clip(248-28*z,0,255);arr[:,:,1]=np.clip(252-2*z,0,255);arr[:,:,2]=np.clip(250-7*z,0,255);bg=Image.fromarray(arr).convert('RGBA')
# Images carry some source-video graphic overlays and inherit its native resolution.
def photo(src,w,h):
 im=ImageOps.fit(src,(w,h),method=Image.Resampling.LANCZOS,centering=(.5,.5)).convert('RGBA')
 mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask);d.polygon([(w*.16,0),(w*.84,0),(w,h*.5),(w*.84,h),(w*.16,h),(0,h*.5)],fill=255);im.putalpha(mask);return im
hero={k:photo(photos[k],840,820) for k in ['woman','elder','child']}
thumb={k:ImageOps.fit(photos[k],(280,190),method=Image.Resampling.LANCZOS).convert('RGBA') for k in ['card_insurance','card_state','card_repair']}
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def center(frame,img,x,y,w=None,scale=1,opacity=1):
 if opacity<=0:return
 if w is not None:scale=w/img.width
 im=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<1:im.putalpha(im.getchannel('A').point(lambda a:round(a*opacity)))
 frame.alpha_composite(im,(round(x-im.width/2),round(y-im.height/2)))
def panel(frame,top,opacity):
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);d.rounded_rectangle((100,top,980,top+300),radius=28,fill=(4,25,24,round(245*opacity)));d.rounded_rectangle((100,top,121,top+300),radius=7,fill=(4,184,162,round(255*opacity)));frame.alpha_composite(layer)
def base_frame(t):
 im=bg.copy();d=ImageDraw.Draw(im)
 # Teal geometric accents echo the supplied artwork while leaving room for vertical copy.
 shift=round(20*math.sin(t*.4));d.polygon([(0,260+shift),(165,220+shift),(235,380+shift),(160,530+shift),(0,490+shift)],fill=(12,186,164,90));d.polygon([(945,1310-shift),(1080,1250-shift),(1080,1640-shift),(950,1580-shift),(895,1450-shift)],fill=(14,185,166,110));im.alpha_composite(logo,(W-logo.width-55,70));return im
with tempfile.TemporaryDirectory(prefix='facebook_rebuild_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(N):
   t=n/FPS;frame=base_frame(t)
   if t<5.1:
    enter=ease(t/.5);leave=ease((5.1-t)/.25);v=enter*leave
    center(frame,T['brand'],540,355-50*(1-enter),opacity=v);center(frame,T['eng'],540,475,opacity=v);center(frame,T['sub'],540,565,opacity=v)
    center(frame,hero['woman'],540,1110+80*(1-enter),w=840*(.97+.03*enter),opacity=v)
   elif t<9.4:
    enter=ease((t-5.1)/.4);leave=ease((9.4-t)/.25);v=enter*leave;panel(frame,290,v)
    center(frame,T['headline'],540,380,opacity=v);center(frame,T['countries'],540,490,opacity=v);center(frame,T['services'],540,670,opacity=v)
    center(frame,hero['elder'],540,1165+60*(1-enter),w=840,opacity=v)
   elif t<13.4:
    enter=ease((t-9.4)/.4);leave=ease((13.4-t)/.25);v=enter*leave;panel(frame,290,v)
    center(frame,T['repair1'],540,380,opacity=v);center(frame,T['repair2'],540,490,opacity=v)
    center(frame,hero['child'],540,1100+60*(1-enter),w=840,opacity=v)
   elif t<18.6:
    enter=ease((t-13.4)/.4);leave=ease((18.6-t)/.25);v=enter*leave
    center(frame,T['our'],540,255,opacity=v)
    cards=[('card_insurance','card1','card1sub'),('card_state','card2','card2sub'),('card_repair','card3','card3sub')]
    for j,(img,title,subtitle) in enumerate(cards):
     u=ease((t-13.45-j*.18)/.35);yy=520+j*350;layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);d.rounded_rectangle((52,yy-130,1028,yy+130),radius=30,fill=(255,255,255,round(245*v*u)),outline=(36,188,169,round(200*v*u)),width=3);frame.alpha_composite(layer)
     center(frame,thumb[img],210,yy,w=275,opacity=v*u);center(frame,T[title],675,yy-38,w=min(620,T[title].width),opacity=v*u);center(frame,T[subtitle],675,yy+48,w=min(620,T[subtitle].width),opacity=v*u)
   else:
    enter=ease((t-18.6)/.6);center(frame,T['brand'],540,710,opacity=enter);center(frame,T['eng'],540,835,opacity=enter);center(frame,T['tag'],540,930,opacity=enter)
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('video encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','assets/user_video/selatone_facebook_source.mp4','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-movflags','+faststart','selatone_fullscreen_facebook_reel.mp4'],check=True)
