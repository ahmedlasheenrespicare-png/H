"""Four phrases in a fixed room. Only icon layers travel between scenes; text and poses crossfade."""
import math,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe()
bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype(np.float32)

def cut(path,size,rect,components=1,detail=False):
 im=cv2.resize(cv2.imread(path),size);mask=np.zeros(im.shape[:2],np.uint8)
 cv2.grabCut(im,mask,rect,None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==1)|(mask==3),255,0).astype('uint8')
 _,labels,stats,_=cv2.connectedComponentsWithStats(a,8)
 ids=np.argsort(stats[1:,cv2.CC_STAT_AREA])[::-1][:components]+1
 a=np.where(np.isin(labels,ids),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));im=im[y:y+h,x:x+w];a=a[y:y+h,x:x+w].astype(np.float32)/255
 if detail:
  y=np.arange(a.shape[0])[:,None];v=im.max(axis=2).astype(np.float32)
  a*=np.where(y>a.shape[0]*.78,np.clip((v-30)/55,0,1),1)
 return im,a

def fit(im,a,maxw,maxh):
 k=min(maxw/im.shape[1],maxh/im.shape[0]);wh=(round(im.shape[1]*k),round(im.shape[0]*k));return cv2.resize(im,wh),cv2.resize(a,wh)
people=[]
for name in ['01_sound','02_laughter','03_reassurance','04_detail']:
 im,a=cut('character_poses/'+name+'.png',(512,640),(8,8,496,624));people.append(fit(im,a,195,385))
icons=[]
for file,components,detail in [('assets/ear_no_arcs.png',1,False),('icon_previews/ceramic_02_laughter.png',2,False),('icon_previews/ceramic_03_reassurance.png',2,False),('icon_previews/ceramic_04_detail.png',1,True)]:
 im,a=cut(file,(512,512),(20,20,472,472),components,detail);icons.append(fit(im,a,235,250))
reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
f=ImageFont.truetype('fonts/Cairo-Variable.ttf',106);f.set_variation_by_name('Black');small=ImageFont.truetype('fonts/Cairo-Variable.ttf',70);small.set_variation_by_name('Black')
def text(s,color,font=f):
 visual=get_display(reshaper.reshape(s));b=font.getbbox(visual);img=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(img).text((10-b[0],10-b[1]),visual,font=font,fill=color);a=np.array(img)
 return cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2BGR),a[:,:,3].astype(np.float32)/255
text_data=[]
for top,key,bottom in [('الصوت','بيفــرق','في كل لحظة'),('من ضحكة','بتحــبها',''),('لكلمة','بتطمــنك',''),('كل تفصيلة','تســتاهل','تسمعها')]:
 white,wa=text(top,(250,250,246,255));word,ka=text(key,(32,203,199,255));foot,fa=text(bottom,(250,250,246,255),small) if bottom else (None,None)
 a8=np.uint8(ka*255);runs=[];start=0
 for x in range(1,a8.shape[1]):
  if not np.array_equal(a8[:,x],a8[:,x-1]):
   filled=np.where(a8[:,x-1]>127)[0]
   if x-start>3 and 2<len(filled)<30 and filled[-1]-filled[0]+1==len(filled):runs.append((x-start,start,x-1))
   start=x
 if not runs:raise RuntimeError('No clean kashida for '+key)
 best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-word.shape[1]/2)));cutpos=(best[1]+best[2])//2
 text_data.append((white,wa,word,ka,foot,fa,cutpos))
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def blend(dst,img,alpha,x,y,opacity=1):
 x=int(x);y=int(y);h,w=alpha.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 a=alpha[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-a)+img[y0-y:y1-y,x0-x:x1-x]*a
starts=[0,2.65,4.95,7.15];duration=.8
filter_audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[2:a]atrim=start=3:duration=7.4,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filter_audio,'-map','0:v','-map','[a]','-t','10.4','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','four_scene_fixed_room.mp4'],stdin=subprocess.PIPE)
try:
 for n in range(round(10.4*FPS)):
  t=n/FPS;out=bg.copy()
  for i,start in enumerate(starts):
   local=t-start
   if local<0:continue
   enter=ease(local/duration) if i else 1
   exit=ease((t-starts[i+1])/duration) if i<3 else 0
   active=enter*(1-exit)
   # Fade text/poses out before the next ones enter: avoid unreadable double exposure.
   text_enter=ease((local/duration-.48)/.40) if i else 1
   text_exit=ease((t-starts[i+1])/(duration*.42)) if i<3 else 0
   text_active=text_enter*(1-text_exit)
   if active<=0 and text_active<=0:continue
   # Character illustrations change in place; the room is never translated or zoomed.
   person_enter=ease((local/duration-.35)/.30) if i else 1
   person_exit=ease(((t-starts[i+1])/duration-.35)/.30) if i<3 else 0
   person,pa=people[i];blend(out,person,pa,140,1120-person.shape[0],person_enter*(1-person_exit))
   # Only icon layers slide between scenes, using the same world-to-screen position.
   icon,ia=icons[i];x=490-icon.shape[1]//2+(1-enter)*300-exit*150
   icon_alpha=active*(ease((local-1.2)/.3) if i==0 else 1)
   blend(out,icon,ia,x,865-icon.shape[0]//2,icon_alpha)
   white,wa,word,ka,foot,fa,cutpos=text_data[i]
   appear=ease((local-(.45 if i==0 else .08))/.34)*text_active
   blend(out,white,wa,360-white.shape[1]//2,245,appear)
   key_start=1.0 if i==0 else .5
   stretch=ease((local-key_start)/.75);extra=round(max(0,610-word.shape[1])*stretch)
   image=np.concatenate((word[:,:cutpos],np.repeat(word[:,cutpos:cutpos+1],extra,axis=1),word[:,cutpos:]),axis=1)
   alpha=np.concatenate((ka[:,:cutpos],np.repeat(ka[:,cutpos:cutpos+1],extra,axis=1),ka[:,cutpos:]),axis=1)
   vis=round(image.shape[0]*ease((local-key_start)/.45))
   if vis:blend(out,image[-vis:],alpha[-vis:],360-image.shape[1]//2,515-vis,text_active)
   if foot is not None:
    f=ease((local-(1.65 if i==0 else 1.05))/.4)*text_active;blend(out,foot,fa,360-foot.shape[1]//2,565,f)
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('Encoding failed')
