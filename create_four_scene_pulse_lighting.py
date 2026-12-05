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
kol,kola=text('كل',(250,250,246,255));detail,detaila=text('تفصيلة',(250,250,246,255))
opening_parts=[text(w,(250,250,246,255),small) for w in ['في','كل','لحظة']]
starts=[0,2.65,4.95,7.15];duration=.8
yy,xx=np.ogrid[:H,:W]
filter_audio='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[2:a]atrim=start=3:duration=7.4,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filter_audio,'-map','0:v','-map','[a]','-t','10.4','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','four_scene_pulse_lighting.mp4'],stdin=subprocess.PIPE)
try:
 for n in range(round(10.4*FPS)):
  t=n/FPS;out=bg.copy()
  # Fixed room, with only a very soft warm wash for laughter and reassurance.
  warm=ease((t-2.75)/.55)*(1-ease((t-7.0)/.7))
  wash=np.exp(-((xx-500)**2/(2*350**2)+(yy-780)**2/(2*480**2))).astype(np.float32)*warm
  out+=wash[:,:,None]*np.array([1,8,18],np.float32)
  # A travelling light pulse connects the icons; no persistent line or track.
  for transition in starts[1:]:
   q=(t-transition)/duration
   if 0<q<1:
    v=ease(q);cx=490+175*math.sin(math.pi*v);cy=865-45*math.sin(math.pi*v)
    glow=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*20**2)).astype(np.float32)*math.sin(math.pi*q)
    out+=glow[:,:,None]*np.array([75,110,8],np.float32)
    cv2.circle(out,(round(cx),round(cy)),4,(210,235,20),-1,cv2.LINE_AA)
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
   person_enter=ease((local/duration-.50)/.12) if i else 1
   person_exit=ease(((t-starts[i+1])/duration-.38)/.12) if i<3 else 0
   person,pa=people[i];breath=round(2*math.sin(local*2)) if i else 0
   if i==0:
    # Virtual camera approaches the character and tracks gently, without moving the room.
    camzoom=1+.055*ease(local/.75);pw,ph=round(person.shape[1]*camzoom),round(person.shape[0]*camzoom)
    person=cv2.resize(person,(pw,ph));pa=cv2.resize(pa,(pw,ph))
   person_x=140-round(12*ease((local-1.0)/.6)) if i==0 else 140
   blend(out,person,pa,person_x,1120-person.shape[0]+breath,person_enter*(1-person_exit))
   # Only icon layers slide between scenes, using the same world-to-screen position.
   icon,ia=icons[i]
   # Scene-specific icon motion is independent from the fixed environment.
   pulse=1
   if i==0:pulse=(1+.065*ease((local-2.05)/.4))*(1+.14*math.exp(-max(0,local-1.35)*8)*math.sin(max(0,local-1.35)*18))
   if i==1:pulse=1+.035*math.sin(local*4.4)
   if i==2:pulse=1+.015*math.sin(local*3)
   if i==3:pulse=.88+.12*ease((local-.25)/.4)
   # Icons shrink away and grow in, without sliding the backdrop or typography.
   pulse*= (.72+.28*enter)*(1-.28*exit)
   iw,ih=max(1,round(icon.shape[1]*pulse)),max(1,round(icon.shape[0]*pulse))
   x=490-iw//2+(1-enter)*300-exit*150
   icon_alpha=active*(ease((local-1.2)/.3) if i==0 else 1)
   blend(out,cv2.resize(icon,(iw,ih)),cv2.resize(ia,(iw,ih)),x,865-ih//2+2*math.sin(local*1.8),icon_alpha)
   if i==0 and local>1.4:
    arcs=np.zeros((H,W,3),np.uint8)
    for k in range(3):
     cv2.ellipse(arcs,(515,865),(55+18*k,68+14*k),0,-48,48,(155,175,0),2,cv2.LINE_AA)
    out+=arcs.astype(np.float32)*icon_alpha*.8
   if i==1:
    # A warm pulse around the small golden heart on the smile icon.
    hx=x+iw*.8;hy=865-ih*.46;beat=.5+.5*math.sin(local*4.4)
    glow=np.exp(-((xx-hx)**2+(yy-hy)**2)/(2*37**2)).astype(np.float32)*icon_alpha*beat
    out+=glow[:,:,None]*np.array([2,18,34],np.float32)
   if i==3:
    # Small gold glint on the magnifying lens, never a frame or path.
    flash=math.exp(-((local-1.25)/.22)**2)*icon_alpha
    cv2.circle(out,(int(x+iw*.38),int(865-ih*.2)),3,(40*flash,180*flash,245*flash),-1,cv2.LINE_AA)
   if i in (1,3):
    for j in range(3):
     phase=(local*.35+j*.29)%1;px=560+[-20,9,30][j];py=int(740-65*phase)
     cv2.circle(out,(px,py),2,(25,150,215),-1,cv2.LINE_AA)
   white,wa,word,ka,foot,fa,cutpos=text_data[i]
   appear=ease((local-(.45 if i==0 else .08))/.34)*text_active
   if i==0:
    # The word starts centred, bounces lightly, then tracks right as the next word arrives.
    title_center=360+round(72*ease((local-1.0)/.5))
    dt=max(0,local-.52);pulse=1+.065*math.exp(-dt*7)*math.sin(dt*22) if local>=.52 else 1
    tw,th=round(white.shape[1]*pulse),round(white.shape[0]*pulse)
    if local>.45:
     bars=np.zeros((H,W,3),np.uint8);left_edge=title_center-tw//2;right_edge=title_center+tw//2
     for lo,hi in ((max(5,left_edge-140),max(5,left_edge-10)),(min(W-5,right_edge+10),min(W-5,right_edge+140))):
      for j,x in enumerate(range(lo,hi,8)):
       env=math.sin(math.pi*(x-lo)/max(1,hi-lo));height=int(2+18*env*(.55+.45*math.sin(local*8+j)))
       cv2.line(bars,(x,290-height),(x,290+height),(145,170,0),2,cv2.LINE_AA)
     out+=bars.astype(np.float32)*appear
    blend(out,cv2.resize(white,(tw,th)),cv2.resize(wa,(tw,th)),title_center-tw//2,245-10*(1-appear),appear)
   if i==1:
    # Quick pop followed by three modest whole-word hops; Arabic stays connected.
    hop=0
    for j in range(3):
     q=(local-.58-j*.15)/.15
     if 0<q<1:hop+=math.sin(math.pi*q)*(15-3*j)
    dt=max(0,local-.58);scale=1+.065*math.exp(-dt*8)*math.sin(dt*23) if local>.58 else .86+.14*ease(local/.58)
    tw,th=max(1,round(white.shape[1]*scale)),max(1,round(white.shape[0]*scale))
    blend(out,cv2.resize(white,(tw,th)),cv2.resize(wa,(tw,th)),360-tw//2,245-hop,appear)
   elif i==3:
    # A whole-word focus pull avoids distortion or disconnected Arabic glyphs.
    gap=3;full=detail.shape[1]+gap+kol.shape[1];left=360-full//2
    blend(out,kol,kola,left+detail.shape[1]+gap,245,ease((local-.1)/.16)*text_active)
    focus=ease((local-.28)/.48);zoom=.68+.32*focus
    dw,dh=max(1,round(detail.shape[1]*zoom)),max(1,round(detail.shape[0]*zoom))
    da=cv2.resize(detaila,(dw,dh));sigma=(1-focus)*12
    if sigma>.1:da=cv2.GaussianBlur(da,(0,0),sigma)
    blend(out,cv2.resize(detail,(dw,dh)),da,left+(detail.shape[1]-dw)//2,245+(detail.shape[0]-dh)//2,focus*text_active)
   elif i!=0:blend(out,white,wa,360-white.shape[1]//2,245,appear)
   key_start=1.0 if i==0 else .5
   stretch=ease((local-key_start)/.75);extra=round(max(0,610-word.shape[1])*stretch)
   image=np.concatenate((word[:,:cutpos],np.repeat(word[:,cutpos:cutpos+1],extra,axis=1),word[:,cutpos:]),axis=1)
   alpha=np.concatenate((ka[:,:cutpos],np.repeat(ka[:,cutpos:cutpos+1],extra,axis=1),ka[:,cutpos:]),axis=1)
   vis=round(image.shape[0]*ease((local-key_start)/.45))
   if i==2:
    # Calm word settles from blur and a single warm pulse behind it.
    reveal=ease((local-.64)/.95);sigma=(1-reveal)*9
    soft=cv2.GaussianBlur(alpha,(0,0),sigma) if sigma>.1 else alpha
    xword=360-image.shape[1]//2;yword=515-image.shape[0]
    pulse=math.sin(math.pi*np.clip((local-1.7)/1.2,0,1))**2 if 1.7<local<2.9 else 0
    if pulse:
     mask=np.zeros((H,W),np.float32);mask[yword:yword+alpha.shape[0],xword:xword+alpha.shape[1]]=alpha
     out+=cv2.GaussianBlur(mask,(0,0),22)[:,:,None]*pulse*text_active*np.array([5,58,95],np.float32)
    blend(out,image,soft,xword,yword,reveal*text_active)
    wav=ease((local-.38)/.25)*(1-ease((local-1.25)/.62))*text_active
    if wav>0:
     u=np.linspace(0,1,120);x=xword+cutpos+extra/2-100+200*u
     stroke_y=int(np.mean(np.where(ka[:,cutpos]>.5)[0]));y=yword+stroke_y+24*(1-ease((local-.55)/1.15))*np.sin(u*math.pi*10)*np.sin(math.pi*u)
     line=np.zeros((H,W,3),np.uint8);cv2.polylines(line,[np.stack((x,y),axis=1).astype('int32')],False,(180,210,0),2,cv2.LINE_AA);out+=line.astype(np.float32)*wav
   elif vis:
    track_shift=round(18*ease((local-1.0)/.6)) if i==0 else 0
    blend(out,image[-vis:],alpha[-vis:],360-image.shape[1]//2-track_shift,515-vis,text_active)
   if foot is not None:
    if i==0:
     widths=[pair[0].shape[1] for pair in opening_parts];gap=0;total=sum(widths)+gap*2;right=360+total//2
     # Arabic reading order: في, كل, لحظة, each revealed separately.
     for j,(im,al) in enumerate(opening_parts):
      right-=widths[j];fade=ease((local-1.68-j*.18)/.25)*text_active
      blend(out,im,al,right,565+14*(1-fade),fade);right-=gap
    else:
     f=ease((local-1.05)/.4)*text_active;blend(out,foot,fa,360-foot.shape[1]//2,565,f)
    if i==3:
     opacity=ease((local-1.15)/.22)*(1-ease((local-2.25)/.4))*text_active
     if opacity>0:
      u=np.linspace(0,1,180);x=260+200*u;y=665+5*(1-ease((local-1.32)/.72))*np.sin(u*math.pi*28)*np.sin(math.pi*u)
      line=np.zeros((H,W,3),np.uint8);cv2.polylines(line,[np.stack((x,y),axis=1).astype('int32')],False,(190,200,8),2,cv2.LINE_AA);out+=line.astype(np.float32)*opacity
   if i==1:
    for j,dx in enumerate((-100,70,160)):
     q=(local-(1.48+j*.09))/.85
     if 0<q<1:
      x=360+dx;y=450-round(60*ease(q));sz=5;pts=np.array([(x,y+sz),(x-sz,y),(x-sz,y-2),(x-2,y-sz),(x,y-2),(x+2,y-sz),(x+sz,y-2),(x+sz,y)],np.int32)
      overlay=np.zeros((H,W,3),np.uint8);cv2.fillPoly(overlay,[pts],(18,170,240),cv2.LINE_AA);out+=overlay.astype(np.float32)*text_active*min(1,q*8,(1-q)*4)
  # Original opening's monochrome-to-colour sound pulse, with the room held still.
  if t<2.2:
   gray=cv2.cvtColor(np.clip(out,0,255).astype('uint8'),cv2.COLOR_BGR2GRAY)
   gray=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR).astype(np.float32)
   if t<1.7:
    out=gray
    if t<.55:
     rng=np.random.default_rng(n+42);out+=rng.normal(0,2.5*(1-t/.55),(H,W,1)).astype(np.float32)
   else:
    radius=ease((t-1.7)/.5)*1500;dist=np.sqrt((xx-490)**2+(yy-865)**2)
    reveal=np.clip((radius-dist)/24+.5,0,1)[:,:,None];out=gray*(1-reveal)+out*reveal
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('Encoding failed')
