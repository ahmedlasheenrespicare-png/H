"""Rebuild the complete user-supplied 18.3-second reference as editable animation code.
The opening is separately re-rendered; logo, product illustrations and phone are still
crops from the supplied reference, reanimated here. Timing and typography are approximate.
Requires running recreate_reference_opening.py and extract_reference_rebuild_assets.py first.
"""
import os,math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from bidi.algorithm import get_display
S=1.875;W,H=1920,1080;FPS=30;DURATION=20.30;SRC='reference_exact_copy.mp4';OPENING='selatone_hd_opening.mp4';OUT='selatone_hd_final.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();assets='assets/reference_rebuild'
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});amiri='fonts/Amiri-Bold.ttf';cairo='fonts/Cairo-Variable.ttf'
def glyph(s,size,col,arabic=True,face='amiri'):
 f=ImageFont.truetype(amiri if face=='amiri' else cairo,round(size*S))
 if face!='amiri':f.set_variation_by_name('Bold')
 t=get_display(r.reshape(s)) if arabic else s;bb=f.getbbox(t);im=Image.new('RGBA',(bb[2]-bb[0]+round(16*S),bb[3]-bb[1]+round(16*S)));ImageDraw.Draw(im).text((round(8*S)-bb[0],round(8*S)-bb[1]),t,font=f,fill=col);return im
red=(0,145,139,255);gold=(245,167,3,255);black=(15,15,15,255)
texts={
 'brand':glyph('سيلا تون',78,gold), 'easy':glyph('تسمع معــــانا',78,black),
 'offers':glyph('حلول تناسبك',92,red), 'phrase_white_new':glyph('اسمع أوضح',96,(255,255,255,255)), 'below':glyph('حلول سمعية تناسب احتياجاتك',36,black), 'below_white':glyph('حلول سمعية تناسب احتياجاتك',36,(255,255,255,255)),
 'subtitle':glyph('من فحص السمع للمتابعة',34,black),
 'pharm':glyph('الصيانة',35,black,face='cairo'),
 'meds1':glyph('صيانة',44,(0,139,133,255),face='cairo'),
 'meds2':glyph('برمجة',44,(0,139,133,255),face='cairo'),
 'meds3':glyph('متابعة',44,(0,139,133,255),face='cairo'),
 'monthly':glyph('دائماً',83,(255,255,255,255),face='cairo'),
 'to':glyph('اهتمام',80,(0,139,133,255),face='cairo'),
 'dinar':glyph('بسمعك',65,gold),
 'credit':glyph('سيلا تون',43,(0,124,119,255),face='cairo'),
 'credit_handle':glyph('حلول سمعية',43,(0,124,119,255),face='cairo')}
imgs={k:Image.open(os.path.join(assets,k+'.png')).convert('RGBA') for k in ['logo','app_icon','food','pharmacy','vegetables','cards','restaurants','stores','phone','phrase_white','outro_avatar']}
# Keep reference choreography and text, substituting only the image layers.
replacement='assets/selatone_reference_edit'
for key in ['logo','app_icon','food','pharmacy','vegetables','cards','restaurants','stores']:
 imgs[key]=Image.open(os.path.join(replacement,key+'.png')).convert('RGBA')
imgs['phone']=Image.open(os.path.join(replacement,'case.png')).convert('RGBA')
imgs['outro_avatar']=imgs['app_icon']
imgs['restaurants']=Image.open('assets/selatone_ref_refined/program.png').convert('RGBA')
imgs['stores']=Image.open('assets/selatone_ref_refined/followup.png').convert('RGBA')
case_animation=Image.open('assets/user_hearing_case_animation.webp')
case_frames=[f.convert('RGBA').copy() for f in ImageSequence.Iterator(case_animation)]
def animated_case(t):
 # Blend neighbouring frames while traversing slowly forwards and backwards.
 period=2*(len(case_frames)-1);p=max(0,(t-6.82)*11)%period
 pos=p if p<len(case_frames)-1 else period-p
 lo=int(pos);hi=min(lo+1,len(case_frames)-1)
 return Image.blend(case_frames[lo],case_frames[hi],pos-lo)

categories=[('food','سماعات',512,90),('vegetables','فحص سمع',685,176),('restaurants','برمجة',681,370),('stores','متابعة',520,460),('cards','إكسسوارات',350,370),('pharmacy','الصيانة',345,176)]
labels={k:glyph(s,26,black,face='cairo') for k,s,_,_ in categories}
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def center(bg,img,cx,cy,w=None,scale=1,opacity=1):
 if opacity<=0:return
 if w is not None:scale=w*S/img.width
 if scale<=0:return
 im=img.resize((max(1,round(img.width*scale)),max(1,round(img.height*scale))),Image.Resampling.LANCZOS)
 if opacity<1:im.putalpha(im.getchannel('A').point(lambda x:round(x*opacity)))
 bg.alpha_composite(im,(round(cx*S-im.width/2),round(cy*S-im.height/2)))
def reference_watermark(frame,redbg=False):
 # Reproduce the visible reference source attribution in a lightweight typographic form.
 d=ScaledDraw(frame);f=ImageFont.truetype(cairo,15);f.set_variation_by_name('Bold');d.text((876,523),'TikTok',font=f,fill=(255,255,255,210) if redbg else (208,208,208,180));d.text((900,544),'@valn_9',font=f,fill=(255,255,255,230) if redbg else (222,222,222,190))
class ScaledDraw:
 def __init__(self,im):self.d=ImageDraw.Draw(im)
 def arc(self,box,start,end,**kw):self.d.arc(tuple(round(v*S) for v in box),start,end,**{k:(round(v*S) if k=='width' else v) for k,v in kw.items()})
 def rounded_rectangle(self,box,**kw):self.d.rounded_rectangle(tuple(round(v*S) for v in box),**{k:(round(v*S) if k in ('width','radius') else v) for k,v in kw.items()})
open_cap=cv2.VideoCapture(OPENING);assert open_cap.isOpened()
with tempfile.TemporaryDirectory(prefix='reference_rebuild_full_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(DURATION*FPS)):
   t=n/FPS
   if t<4.30:
    ok,raw=open_cap.read()
    if not ok:raise RuntimeError('Opening preview ended early')
    p.stdin.write(cv2.cvtColor(raw,cv2.COLOR_BGR2RGB).tobytes());continue
   redbg=(8.56<=t<9.10) or (13.15<=t<14.05);dark=t>=16.45
   frame=Image.new('RGBA',(W,H),(13,15,24,255) if dark else ((0,145,139,255) if redbg else (255,255,255,255)));d=ScaledDraw(frame)
   if 4.30<=t<4.67:
    center(frame,imgs['logo'],512,286,w=128,opacity=ease((t-4.3)/.10))
   elif 4.67<=t<6.82:
    u=ease((t-4.67)/.48);v=ease((6.82-t)/.13);center(frame,imgs['logo'],512+430*u,280+60*u,w=128+540*u,opacity=v)
    u2=ease((t-4.80)/.30)*v;center(frame,texts['brand'],550,228,scale=.8,opacity=u2);center(frame,texts['easy'],432,304,scale=.78,opacity=u2)
    if t>5.12:d.rounded_rectangle((238,345,round(238+305*ease((t-5.12)/.6)),354),radius=4,fill=(240,169,0,round(255*v)))
   elif 6.82<=t<8.56:
    u=ease((t-6.82)/.24);v=ease((8.56-t)/.10);center(frame,texts['offers'],305,285,scale=.75+.08*u,opacity=u*v);center(frame,animated_case(t),650+25*ease((t-7.3)/.65),285+5*math.sin((t-6.82)*2),w=300*(.80+.20*ease((t-6.82)/.55)),opacity=u*v);center(frame,texts['below'],512,533,scale=.84,opacity=ease((t-7.48)/.3)*v)
   elif 8.56<=t<9.10:
    u=ease((t-8.56)/.12);center(frame,texts['phrase_white_new'],350,285,w=310,opacity=u);center(frame,animated_case(t),710,290+5*math.sin((t-6.82)*2),w=295,opacity=u);center(frame,texts['below_white'],512,533,scale=.85,opacity=u)
   elif 9.10<=t<9.85:
    u=ease((t-9.10)/.20);center(frame,imgs['app_icon'],512,287,w=190-30*u,opacity=u);center(frame,texts['subtitle'],210,535,scale=.85,opacity=ease((t-9.40)/.2))
   elif 9.85<=t<11.65:
    u=ease((t-9.85)/.28);v=ease((11.65-t)/.20);arc=(round(255-37*u*v),round(255-88*u*v),round(255-223*u*v),255);d.arc((333,89,691,467),0,360,fill=arc,width=4);center(frame,imgs['app_icon'],512,287,w=130,opacity=u*v)
    for j,(k,_,x,y) in enumerate(categories):
     z=ease((t-9.86-j*.18)/.25)*v;center(frame,imgs[k],x,y,w=116*(.9+.1*z),opacity=z);center(frame,labels[k],x,y+77,opacity=z)
    center(frame,texts['subtitle'],210,540,scale=.85,opacity=u*v)
   elif 11.65<=t<13.15:
    u=ease((t-11.65)/.25);v=ease((13.15-t)/.18)
    center(frame,imgs['pharmacy'],490,286,w=180+30*u,opacity=v)
    center(frame,texts['pharm'],500,440,opacity=u*v)
    center(frame,texts['meds1'],270,226,opacity=ease((t-11.65)/.20)*v)
    center(frame,texts['meds2'],270,290,opacity=ease((t-12.10)/.20)*v)
    center(frame,texts['meds3'],270,354,opacity=ease((t-12.55)/.20)*v)
    center(frame,imgs['food'],800,150,w=175,opacity=.52*v)
    center(frame,imgs['app_icon'],800,410,w=140,opacity=.70*v)
    center(frame,texts['subtitle'],210,540,scale=.85,opacity=v)
   elif 13.15<=t<14.05:
    u=ease((t-13.15)/.20);v=ease((14.05-t)/.18)
    center(frame,glyph('اهتمام',102,(255,255,255,255)),512,285,scale=.80+.14*u,opacity=u*v)
   elif 14.05<=t<15.15:
    u=ease((t-14.05)/.24);v=ease((15.15-t)/.18)
    center(frame,glyph('بكل تفصيلة',104,(0,145,139,255)),512,286,scale=.78+.08*u,opacity=u*v)
   elif 15.15<=t<16.45:
    v=ease((t-15.15)/.25)*ease((16.45-t)/.25);center(frame,glyph('سيلا تون لحلول السمع',49,(0,124,119,255),face='cairo'),512,290,opacity=v)
   else:
    u=ease((t-16.45)/.30);center(frame,imgs['outro_avatar'],512,102,w=132,opacity=u)
    center(frame,glyph('سيلا تون',48,(255,255,255,255),face='cairo'),512,206,opacity=u)
    d.rounded_rectangle((265,267,759,334),radius=14,fill=(250,250,250,round(255*u)))
    center(frame,glyph('+20 10 04960009',37,(0,100,96,255),False,'cairo'),512,300,opacity=u)
    center(frame,glyph('القاهرة • الإسماعيلية • السويس • العريش • الشرقية',31,(255,255,255,255),face='cairo'),512,409,opacity=u)

   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close();open_cap.release()
 if p.wait():raise RuntimeError('Encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','/tmp/selatone_smoother_music.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
