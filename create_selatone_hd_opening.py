"""Recreate the first 4.3 seconds of the supplied reference as new animated layers.
No reference video frames are used in the rendered picture; audio is sourced from the reference.
This is an approximation, not a recovered After Effects project.
"""
import math,os,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from bidi.algorithm import get_display
S=1.875;W,H=1920,1080;FPS=30;END=4.30;SRC='reference_exact_copy.mp4';OUT='selatone_hd_opening.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe()
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});font='fonts/Amiri-Bold.ttf';sans='fonts/Cairo-Variable.ttf'
def glyph(s,size,fill,arabic=True):
 f=ImageFont.truetype(font if arabic else sans,round(size*S))
 if not arabic:f.set_variation_by_name('Bold')
 s=get_display(r.reshape(s)) if arabic else s;bb=f.getbbox(s);im=Image.new('RGBA',(bb[2]-bb[0]+round(20*S),bb[3]-bb[1]+round(20*S)));ImageDraw.Draw(im).text((round(10*S)-bb[0],round(10*S)-bb[1]),s,font=f,fill=fill);return im
text={
 'start':glyph('في سيلا تون',78,(0,139,133,255)),
 'in':glyph('في سيلا تون',72,(17,17,17,255)),
 'year':glyph('الصوت',72,(0,145,139,255)),
 'year_ghost':glyph('الصوت',250,(242,224,211,50)),
 'remain':glyph('دايماً',110,(13,13,13,255)),
 'good':glyph('أقرب',110,(0,145,139,255)),
 'question':glyph('عايز تسمع بوضوح؟',118,(0,145,139,255)),
 'question_white':glyph('عايز تسمع بوضوح؟',118,(255,255,255,255)),
}
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def paste_center(bg,img,cx,cy,scale=1,opacity=1):
 if scale<.01 or opacity<=0:return
 nw=max(1,round(img.width*scale));nh=max(1,round(img.height*scale));layer=img.resize((nw,nh),Image.Resampling.LANCZOS)
 if opacity<1:layer.putalpha(layer.getchannel('A').point(lambda a:round(a*opacity)))
 bg.alpha_composite(layer,(round(cx*S-nw/2),round(cy*S-nh/2)))
def stretched_word(s,n):return glyph(s[:3]+'ـ'*n+s[3:],110,(13,13,13,255))
variants=[stretched_word('دايماً',i) for i in range(0,13)]
class ScaledDraw:
 def __init__(self,im): self.d=ImageDraw.Draw(im)
 def line(self,xy,**kw):
  self.d.line([(round(x*S),round(y*S)) for x,y in xy],**{k:(round(v*S) if k=='width' else v) for k,v in kw.items()})
 def ellipse(self,box,**kw):self.d.ellipse(tuple(round(v*S) for v in box),**kw)
 def rounded_rectangle(self,box,**kw):
  self.d.rounded_rectangle(tuple(round(v*S) for v in box),**{k:(round(v*S) if k in ('width','radius') else v) for k,v in kw.items()})
with tempfile.TemporaryDirectory(prefix='reference_rebuild_') as td:
 silent=os.path.join(td,'opening.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for n in range(round(END*FPS)):
   t=n/FPS;red=t>=3.82;frame=Image.new('RGBA',(W,H),(0,145,139,255) if red else (255,255,255,255));d=ScaledDraw(frame)
   if .15<=t<.82:
    u=ease((t-.15)/.24);v=ease((.82-t)/.14);paste_center(frame,text['start'],545,292,.32+.48*u,u*v)
   if .72<=t<1.98:
    u=ease((t-.72)/.32);v=ease((1.98-t)/.13);paste_center(frame,text['year_ghost'],510,286,.83+.17*u,.55*u*v);paste_center(frame,text['year'],512,277,.95+.16*u,u*v)
    if t>1.08:d.line([(446,318),(578,318)],fill=(15,15,15,round(255*v)),width=8)
   if 1.98<=t<3.06:
    u=ease((t-1.98)/.50);v=ease((3.06-t)/.15);word=variants[min(12,round(u*12))];paste_center(frame,word,607,288,.82,v);paste_center(frame,text['good'],310,288,.78+.08*u,v)
   if 3.06<=t<END:
    u=ease((t-3.06)/.25);v=ease((END-t)/.09);paste_center(frame,text['question_white' if red else 'question'],512,290,.70+.12*u,u*v)
    for k,(x,y) in enumerate([(65,329),(466,10),(91,414)]):
     if not red:
      length=20+28*(.5+.5*math.sin(t*5+k));d.rounded_rectangle((x,y,x+17,y+length),radius=8,fill=(255,204,0,220))
     else:d.ellipse((x+180,y+90,x+210,y+120),fill=(255,189,0,255))
   p.stdin.write(frame.convert('RGB').tobytes())
 finally:p.stdin.close()
 if p.wait():raise RuntimeError('Encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i','/tmp/selatone_instrumental_sfx.wav','-map','0:v:0','-map','1:a:0','-t',str(END),'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
