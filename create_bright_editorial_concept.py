"""Alternative light editorial 2D concept using the same original recording.
Illustrated poses and ceramic assets are independently animated; timing is approximate.
"""
import math,subprocess,cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe();yy,xx=np.ogrid[:H,:W]
# A fixed ivory studio with gentle teal light and a floor, not a moving camera path.
light=np.exp(-((xx-600)**2/(2*350**2)+(yy-1020)**2/(2*400**2))).astype('float32')
bg=np.empty((H,W,3),np.float32);bg[:]=[244,248,248];bg+=light[:,:,None]*np.array([-14,-4,-9],np.float32)
yshade=np.clip((yy-1130)/150,0,1).astype('float32');bg-=yshade[:,:,None]*np.array([8,7,6],np.float32)
def cut(path,size,rect,components=1,detail=False):
 im=cv2.resize(cv2.imread(path),size);mask=np.zeros(im.shape[:2],np.uint8);cv2.grabCut(im,mask,rect,None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==1)|(mask==3),255,0).astype('uint8');_,lab,stats,_=cv2.connectedComponentsWithStats(a,8);ids=np.argsort(stats[1:,cv2.CC_STAT_AREA])[::-1][:components]+1
 a=np.where(np.isin(lab,ids),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0);x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));im=im[y:y+h,x:x+w];a=a[y:y+h,x:x+w].astype('float32')/255
 if detail:
  yy0=np.arange(a.shape[0])[:,None];val=im.max(axis=2).astype('float32');a*=np.where(yy0>a.shape[0]*.78,np.clip((val-30)/55,0,1),1)
 return im,a
def fit(im,a,w,h):
 z=min(w/im.shape[1],h/im.shape[0]);size=(max(1,round(im.shape[1]*z)),max(1,round(im.shape[0]*z)));return cv2.resize(im,size),cv2.resize(a,size)
def rgba(path):
 q=cv2.imread(path,cv2.IMREAD_UNCHANGED);x,y,w,h=cv2.boundingRect(cv2.findNonZero(q[:,:,3]));return q[y:y+h,x:x+w,:3],q[y:y+h,x:x+w,3].astype('float32')/255
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 a=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-a)+img[y0-y:y1-y,x0-x:x1-x]*a
poses=[]
for name in ['01_sound','02_laughter','03_reassurance','04_detail','05_hearing_solutions','06_service','07_connection']:
 im,a=cut('character_poses/'+name+'.png',(512,640),(8,8,496,624));poses.append(fit(im,a,225,410))
icons=[]
for f,c,d in [('assets/ear_no_arcs.png',1,False),('icon_previews/ceramic_02_laughter.png',2,False),('icon_previews/ceramic_03_reassurance.png',2,False),('icon_previews/ceramic_04_detail.png',1,True),('icon_previews/05_hearing_aid.png',1,False),('icon_previews/ceramic_06_service.png',1,False)]:
 im,a=cut(f,(512,512),(20,20,472,472),c,d);icons.append(fit(im,a,250,250))
# Three illustrative product shapes for the diversity scene (no orbit line).
real,real_a=rgba('assets/reel_hearing_cutout.png');real,real_a=fit(real,real_a,105,145)
im=cv2.resize(cv2.imread('assets/hearing_in_ear_concept.png'),(704,384));value=im.max(axis=2).astype(np.float32);ia=np.clip((value-65)/35,0,1)
_,labels,stats,_=cv2.connectedComponentsWithStats((ia>.5).astype('uint8'),8);keep=labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);ia*=cv2.GaussianBlur(keep.astype(np.float32),(3,3),0)
x,y,w,h=cv2.boundingRect(cv2.findNonZero((ia>.1).astype('uint8')));ine,ine_a=fit(im[y:y+h,x:x+w],ia[y:y+h,x:x+w],105,145)
other,other_a=fit(icons[4][0],icons[4][1],105,145);variety=[(real,real_a),(ine,ine_a),(other,other_a)]
logo,loga=rgba('deliverables/logo_clean_transparent.png');logo,loga=fit(logo,loga,135,160);logo[:]=[80,66,14]
reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,colour):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(reshaper.reshape(s));b=f.getbbox(v);img=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(img).text((10-b[0],10-b[1]),v,font=f,fill=colour);p=np.asarray(img);im=cv2.cvtColor(p[:,:,:3],cv2.COLOR_RGB2BGR);a=p[:,:,3].astype('float32')/255
 if im.shape[1]>650:im,a=fit(im,a,650,1000)
 return im,a
# Main copy remains flat, accurate Arabic; length comes only from the actual kashida.
scenes=[('الصوت','بيفــرق','في كل لحظة'),('من ضحكة','بتحــبها',''),('لكلمة','بتطمــنك',''),('كل تفصيلة','تســتاهل','تسمعها'),('في سيلا تون بنقدم','حلــول سمعية','متنوعة'),('وصيانة','وبــرمجة','للسماعات'),('عشان تفضل قريب من','الأصــوات','اللي تهمك')]
text_data=[]
for top,key,bottom in scenes:
 topi,topa=text(top,75 if len(top)>15 else 102,(21,51,57,255));word,ka=text(key,98,(0,145,140,255));foot,foota=text(bottom,74,(21,51,57,255)) if bottom else (None,None)
 a8=np.uint8(ka*255);runs=[];start=0
 for x in range(1,a8.shape[1]):
  if not np.array_equal(a8[:,x],a8[:,x-1]):
   f=np.where(a8[:,x-1]>127)[0]
   if x-start>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-start,start,x-1))
   start=x
 if not runs:raise RuntimeError('No flat kashida for '+key)
 best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-word.shape[1]/2)));pos=(best[1]+best[2])//2
 text_data.append((topi,topa,word,ka,foot,foota,pos))
starts=[0,3.656,5.447,7.312,9.14,11.187,14.624,18.292]
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','18.292','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','bright_editorial_reel_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(round(18.292*FPS)):
  t=n/FPS;out=bg.copy()
  idx=max(i for i in range(7) if t>=starts[i]);local=t-starts[idx];remaining=starts[idx+1]-t
  # Fade between scenes in place; keeps typography readable and avoids ghosting poses.
  enter=ease(local/.25);leave=ease(remaining/.22) if idx<6 else 1;op=enter*leave
  person,pa=poses[idx];person_left=idx%2==0
  pcx=360 if idx==6 else (180 if person_left else 540);icx=530 if person_left else 190
  if idx==6:
   wh=(round(person.shape[1]*1.38),round(person.shape[0]*1.38));person=cv2.resize(person,wh);pa=cv2.resize(pa,wh)
  yperson=1138-person.shape[0]+3*math.sin(local*1.7)
  blend(out,person,pa,pcx-person.shape[1]//2,yperson,op)
  if idx==4:
   for j,(im,a) in enumerate(variety):
    pop=ease((local-(.28+j*.18))/.28);x=330+j*125;y=900-55*(j==1)
    blend(out,im,a,x-im.shape[1]//2,y-im.shape[0]//2+10*(1-pop),pop*op)
  elif idx<6:
   icon,ia=icons[idx];pop=ease((local-.24)/.38);scale=.82+.18*pop+.035*math.exp(-max(0,local-.62)*6)*math.sin(max(0,local-.62)*17)
   iw,ih=max(1,round(icon.shape[1]*scale)),max(1,round(icon.shape[0]*scale))
   # Small detached shadow provides depth without a box or orbit line.
   spot=np.exp(-((xx-icx)**2/(2*125**2)+(yy-1075)**2/(2*24**2))).astype('float32')*pop*op
   out-=spot[:,:,None]*np.array([15,17,15],np.float32)
   blend(out,cv2.resize(icon,(iw,ih)),cv2.resize(ia,(iw,ih)),icx-iw//2,900-ih//2+5*math.sin(local*1.8),pop*op)
  if idx in (4,6):
   logo_v=ease((local-.10)/.4)*op;blend(out,logo,loga,360-logo.shape[1]//2,55,logo_v)
  topi,topa,word,ka,foot,foota,cutpos=text_data[idx];y0=260 if idx not in (4,6) else 300
  v=ease((local-.12)/.32);blend(out,topi,topa,360-topi.shape[1]//2,y0-15*(1-v),v*op)
  progress=ease((local-.46)/.65);extra=round(max(0,610-word.shape[1])*progress)
  im=np.concatenate((word[:,:cutpos],np.repeat(word[:,cutpos:cutpos+1],extra,axis=1),word[:,cutpos:]),axis=1)
  a=np.concatenate((ka[:,:cutpos],np.repeat(ka[:,cutpos:cutpos+1],extra,axis=1),ka[:,cutpos:]),axis=1)
  reveal=ease((local-.38)/.45);visible=round(im.shape[0]*reveal)
  if visible:blend(out,im[-visible:],a[-visible:],360-im.shape[1]//2,y0+250-visible,reveal*op)
  if foot is not None:
   v=ease((local-.9)/.38);blend(out,foot,foota,360-foot.shape[1]//2,y0+290+15*(1-v),v*op)
  # A temporary voice-wave graphic in the opening; no line joins or frames the scenes.
  if idx==0 and local>.4:
   alpha=ease((local-.4)/.3)*op;center=900;wave=np.zeros((H,W,3),np.uint8)
   for k in range(4):
    amplitude=8+5*k+4*math.sin(local*4-k*.9);cv2.ellipse(wave,(icx+30,center),(68+18*k,round(amplitude*3)),0,-44,44,(132,135,3),2,cv2.LINE_AA)
   out=out*(1-alpha*.45)+wave.astype(np.float32)*(alpha*.45)+(out*alpha*.45)*(wave.max(axis=2,keepdims=True)==0)
  # A few gold glints accompany laughter and reassurance, no separate frames.
  if idx in (1,2):
   for k in range(3):
    u=(local*.4+k*.31)%1;x=icx-70+70*k;y=int(760-u*55);cv2.circle(out,(x,y),2,(52,158,196),-1,cv2.LINE_AA)
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
