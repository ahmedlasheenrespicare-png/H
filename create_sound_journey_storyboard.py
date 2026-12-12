"""Seven illustrative concept stills for the Sela Tone sound journey (not rendered animation)."""
import math,os
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display
W,H=1440,1152;out='deliverables/sound_journey_stills';os.makedirs(out,exist_ok=True)
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
logo=Image.open('assets/selatone_reference/logo_teal.png').convert('RGBA');logo.thumbnail((130,130))
case=Image.open('assets/user_hearing_case_animation.webp');case.seek(12);case=case.convert('RGBA');case=case.crop(case.getchannel('A').getbbox())
pics=[Image.open('assets/story_laughter.png').convert('RGB'),Image.open('assets/story_connection.png').convert('RGB'),Image.open('assets/story_care.png').convert('RGB')]
def label(img,s,xy,size,fill=(7,102,97,255)):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Bold');ImageDraw.Draw(img).text(xy,get_display(r.reshape(s)),font=f,fill=fill,anchor='mm')
def put(im,obj,x,y,w):
 c=obj.copy();c.thumbnail((w,1200),Image.Resampling.LANCZOS);im.alpha_composite(c,(int(x-c.width/2),int(y-c.height/2)))
def card(im,pic,x,y,w,h):
 shadow=Image.new('RGBA',(W,H));d=ImageDraw.Draw(shadow);d.rounded_rectangle((x+5,y+15,x+w+5,y+h+15),radius=30,fill=(8,40,38,45));shadow=shadow.filter(ImageFilter.GaussianBlur(22));im.alpha_composite(shadow)
 p=ImageOps.fit(pic,(w,h),Image.Resampling.LANCZOS,centering=(.5,.72)).convert('RGBA');m=Image.new('L',(w,h));ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),radius=30,fill=255);p.putalpha(m);im.alpha_composite(p,(x,y))
def base(t):
 im=Image.new('RGBA',(W,H),(249,251,251,255));d=ImageDraw.Draw(im)
 for j in range(4):
  pts=[]
  for x in range(-20,W+20,4):
   y=620+j*14+math.sin(x/180-t*.6+j*.5)*(20+j*7)*math.exp(-((x-700)/900)**2);pts.append((x,int(y)))
  d.line(pts,fill=(40,160,150,80-j*12),width=3)
 im.alpha_composite(logo,(W-logo.width-72,60));return im
for t in [0,1.6,2.5,5,6.5,9.3,11]:
 im=base(t)
 if t==0:
  label(im,'رحلة الصوت',(730,440),69);label(im,'من هنا تبدأ الحكاية',(730,520),37);put(im,case,1140,790,280)
 elif t==1.6:
  put(im,case,755,635,710);label(im,'حلول سمعية تناسبك',(730,280),58)
 elif t==2.5:
  put(im,case,390,690,430);card(im,pics[0],760,300,390,550);label(im,'لكل لحظة قيمة',(900,930),52)
 elif t==5:
  card(im,pics[0],170,310,350,525);card(im,pics[1],545,245,350,525);card(im,pics[2],920,310,350,525);label(im,'نسمع لنكون أقرب',(720,920),57)
 elif t==6.5:
  card(im,pics[2],900,275,380,530)
  for i,(name,key) in enumerate([('فحص السمع','ear'),('سماعات','in_ear'),('الصيانة','service')]):
   x=250+i*260;im2=Image.open('assets/selatone_reference/'+key+'.png').convert('RGBA');put(im,im2,x,605,160);label(im,name,(x,760),37)
  label(im,'رعاية تبدأ بالاستماع',(590,265),54)
 elif t==9.3:
  put(im,case,720,620,350)
  for x,y,key in [(350,560,'ear'),(1050,560,'in_ear'),(720,355,'service')]:put(im,Image.open('assets/selatone_reference/'+key+'.png').convert('RGBA'),x,y,160)
  label(im,'كل التفاصيل تلتقي هنا',(720,890),53)
 else:
  put(im,logo,720,390,130);label(im,'الصوت يقرّبنا',(720,575),86);label(im,'في كل لحظة',(720,680),57,(109,133,130,255));label(im,'سيلا تون لحلول السمع',(720,890),35)
 im.convert('RGB').save(os.path.join(out,f'still_{str(t).replace(".","_")}.jpg'),quality=92)
# One contact sheet is a review document, not an additional design asset.
files=[('0s','still_0.jpg'),('1.6s','still_1_6.jpg'),('2.5s','still_2_5.jpg'),('5s','still_5.jpg'),('6.5s','still_6_5.jpg'),('9.3s','still_9_3.jpg'),('11s','still_11.jpg')]
thumbw,thumbh=480,384;board=Image.new('RGB',(thumbw*2+60,(thumbh+45)*4+30),'#e4eeec');d=ImageDraw.Draw(board);font=ImageFont.truetype('fonts/Cairo-Variable.ttf',24)
for i,(t,f) in enumerate(files):
 x=20+(i%2)*(thumbw+20);y=15+(i//2)*(thumbh+45);im=Image.open(os.path.join(out,f));im.thumbnail((thumbw,thumbh),Image.Resampling.LANCZOS);board.paste(im,(x,y));d.text((x,y+thumbh+5),t,font=font,fill='#125b55')
board.save('deliverables/sound_journey_storyboard.jpg',quality=92)
