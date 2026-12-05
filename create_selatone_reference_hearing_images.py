"""Rebuild the complete user-supplied 18.3-second reference as editable animation code.
The opening is separately re-rendered; logo, product illustrations and phone are still
crops from the supplied reference, reanimated here. Timing and typography are approximate.
Requires running recreate_reference_opening.py and extract_reference_rebuild_assets.py first.
"""
import os,math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H=1024,576;FPS=30;DURATION=18.30;SRC='reference_exact_copy.mp4';OPENING='selatone_reference_opening_words.mp4';OUT='selatone_reference_hearing_images.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();assets='assets/reference_rebuild'
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});amiri='fonts/Amiri-Bold.ttf';cairo='fonts/Cairo-Variable.ttf'
def glyph(s,size,col,arabic=True,face='amiri'):
 f=ImageFont.truetype(amiri if face=='amiri' else cairo,size)
 if face!='amiri':f.set_variation_by_name('Bold')
 t=get_display(r.reshape(s)) if arabic else s;bb=f.getbbox(t);im=Image.new('RGBA',(bb[2]-bb[0]+16,bb[3]-bb[1]+16));ImageDraw.Draw(im).text((8-bb[0],8-bb[1]),t,font=f,fill=col);return im
red=(230,33,13,255);gold=(245,167,3,255);black=(15,15,15,255)
texts={
 'brand':glyph('سيلا تون',78,gold), 'easy':glyph('تسمع معــــانا',78,black),
 'offers':glyph('حلولنا',126,red), 'phrase_white_new':glyph('تسمعها',112,(255,255,255,255)), 'below':glyph('حلول سمعية تناسب احتياجاتك',36,black),
 'subtitle':glyph('ورعايتنا مكملة معاك',36,black),
 'pharm':glyph('الصيانة',35,black,face='cairo'),
 'meds1':glyph('معاك',44,(193,81,62,255),face='cairo'),
 'meds2':glyph('برمجة',44,(193,81,62,255),face='cairo'),
 'meds3':glyph('ومتابعة',44,(193,81,62,255),face='cairo'),
 'monthly':glyph('دائماً',83,(255,255,255,255),face='cairo'),
 'to':glyph('اهتمام',80,(210,69,46,255),face='cairo'),
 'dinar':glyph('بسمعك',65,gold),
 'credit':glyph('سيلا تون:',40,(191,105,112,255),face='cairo'),
 'credit_handle':glyph('SELA TONE',40,(191,105,112,255),False,'cairo')}
imgs={k:Image.open(os.path.join(assets,k+'.png')).convert('RGBA') for k in ['logo','app_icon','food','pharmacy','vegetables','cards','restaurants','stores','phone','phrase_white','outro_avatar']}
# Keep reference choreography and text, substituting only the image layers.
replacement='assets/selatone_reference_edit'
for key in ['logo','app_icon','food','pharmacy','vegetables','cards','restaurants','stores']:
 imgs[key]=Image.open(os.path.join(replacement,key+'.png')).convert('RGBA')
imgs['phone']=Image.open(os.path.join(replacement,'case.png')).convert('RGBA')
imgs['outro_avatar']=imgs['app_icon']
categories=[('food','سماعات',512,90),('vegetables','فحص سمع',685,176),('restaurants','برمجة',681,370),('stores','متابعة',520,460),('cards','إكسسوارات',350,370),('pharmacy','الصيانة',345,176)]
labels={k:glyph(s,22,black,face='cairo') for k,s,_,_ in categories}
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def center(bg,img,cx,cy,w=None,scale=1,opacity=1):
 if opacity<=0:return
 if w is not None:scale=w/img.width
 if scale<=0:return
 im=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<1:im.putalpha(im.getchannel('A').point(lambda x:round(x*opacity)))
 bg.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
def reference_watermark(frame,redbg=False):
 # Reproduce the visible reference source attribution in a lightweight typographic form.
 d=ImageDraw.Draw(frame);f=ImageFont.truetype(cairo,15);f.set_variation_by_name('Bold');d.text((876,523),'TikTok',font=f,fill=(255,255,255,210) if redbg else (208,208,208,180));d.text((900,544),'@valn_9',font=f,fill=(255,255,255,230) if redbg else (222,222,222,190))
open_cap=cv2.VideoCapture(OPENING);assert open_cap.isOpened()
with tempfile.TemporaryDirectory(prefix='reference_rebuild_full_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(DURATION*FPS)):
   t=n/FPS
   if t<4.30:
    ok,raw=open_cap.read()
    if not ok:raise RuntimeError('Opening preview ended early')
    p.stdin.write(cv2.cvtColor(raw,cv2.COLOR_BGR2RGB).tobytes());continue
   redbg=(8.56<=t<9.10) or (11.75<=t<13.20);dark=t>=16.45
   frame=Image.new('RGBA',(W,H),(13,15,24,255) if dark else ((237,27,10,255) if redbg else (255,255,255,255)));d=ImageDraw.Draw(frame)
   if 4.30<=t<4.67:
    center(frame,imgs['logo'],512,286,w=128,opacity=ease((t-4.3)/.10))
   elif 4.67<=t<6.82:
    u=ease((t-4.67)/.48);v=ease((6.82-t)/.13);center(frame,imgs['logo'],512+430*u,280+60*u,w=128+540*u,opacity=v)
    u2=ease((t-4.80)/.30)*v;center(frame,texts['brand'],550,228,scale=.8,opacity=u2);center(frame,texts['easy'],432,304,scale=.78,opacity=u2)
    if t>5.12:d.rounded_rectangle((238,345,round(238+305*ease((t-5.12)/.6)),354),radius=4,fill=(240,169,0,round(255*v)))
   elif 6.82<=t<8.56:
    u=ease((t-6.82)/.24);v=ease((8.56-t)/.10);center(frame,texts['offers'],510,289,scale=.82+.18*u,opacity=u*v);center(frame,imgs['phone'],525+85*ease((t-7.65)/.5),285,w=(270+20*u)*(.08+.92*ease((t-6.82)/.40)),opacity=u*v);center(frame,texts['below'],512,533,scale=.84,opacity=ease((t-7.48)/.3)*v)
   elif 8.56<=t<9.10:
    u=ease((t-8.56)/.12);center(frame,texts['phrase_white_new'],350,285,w=310,opacity=u);center(frame,imgs['phone'],710,290,w=285,opacity=u);center(frame,texts['below'],512,533,scale=.85,opacity=u)
   elif 9.10<=t<9.85:
    u=ease((t-9.10)/.20);center(frame,imgs['app_icon'],512,287,w=190-30*u,opacity=u);center(frame,texts['subtitle'],180,535,scale=.85,opacity=ease((t-9.40)/.2))
   elif 9.85<=t<11.10:
    u=ease((t-9.85)/.28);d.arc((333,89,691,467),0,360,fill=(218,167,32,255),width=4);center(frame,imgs['app_icon'],512,287,w=130,opacity=u)
    for j,(k,_,x,y) in enumerate(categories):
     z=ease((t-9.86-j*.055)/.22);center(frame,imgs[k],x,y,w=116*(.9+.1*z),opacity=z);center(frame,labels[k],x,y+77,opacity=z)
    center(frame,texts['subtitle'],186,540,scale=.85,opacity=u)
   elif 11.10<=t<11.75:
    u=ease((t-11.10)/.25);center(frame,imgs['pharmacy'],490,286,w=180+30*u);center(frame,texts['pharm'],500,440,opacity=u);center(frame,texts['meds1'],270,226,opacity=u);center(frame,texts['meds2'],270,290,opacity=u);center(frame,texts['meds3'],270,354,opacity=u);center(frame,imgs['food'],800,150,w=175,opacity=.52);center(frame,imgs['app_icon'],765,500,w=195,opacity=.70);center(frame,texts['subtitle'],180,540,scale=.85)
   elif 11.75<=t<13.20:
    u=(t-11.75)/1.45;num=min(100,round(100*u));ghost=glyph(str(num)+'%',220,(255,122,65,40),False,'cairo');center(frame,ghost,512,288,opacity=.6);center(frame,texts['monthly'],512,285,opacity=ease(u/.08))
   elif 13.20<=t<14.38:
    u=ease((t-13.20)/.9)
    if u<.8:
     ghost=glyph(str(round(60+40*u))+'%',220,(244,198,90,45),False,'cairo');center(frame,ghost,512,280,opacity=.55);center(frame,texts['to'],512,294,opacity=1-u*.45)
    else:
     three=glyph('1',180,red,False,'cairo');zero=glyph('00%',180,gold,False,'cairo');center(frame,three,349,286);center(frame,zero,565,286);center(frame,texts['dinar'],313,405,scale=.8)
   elif 14.38<=t<16.45:
    v=ease((t-14.38)/.25)*ease((16.45-t)/.4);center(frame,texts['credit'],635,290,opacity=v);center(frame,texts['credit_handle'],405,290,opacity=v)
   else:
    u=ease((t-16.45)/.30);center(frame,imgs['outro_avatar'],512,112,w=100,opacity=u)
    f=ImageFont.truetype(cairo,29);f.set_variation_by_name('Bold');d.text((337,190),'Discover more creators',font=f,fill=(255,255,255,round(255*u)));d.text((438,233),'on TikTok',font=f,fill=(255,255,255,round(255*u)))
    d.rounded_rectangle((285,322,739,386),radius=14,fill=(250,250,250,round(255*u)));f2=ImageFont.truetype(cairo,22);f2.set_variation_by_name('Bold');d.text((468,338),'@valn_9',font=f2,fill=(20,20,25,round(255*u)));d.text((455,506),'TikTok',font=f,fill=(255,255,255,round(255*u)))
   if not dark:reference_watermark(frame,redbg)
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close();open_cap.release()
 if p.wait():raise RuntimeError('Encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','/tmp/selatone_instrumental_sfx.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
