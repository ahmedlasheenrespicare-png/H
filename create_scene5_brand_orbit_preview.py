"""Brand-and-hearing-solutions concept with a fixed room and independently animated 2D assets."""
import math,subprocess
import cv2,numpy as np,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
W,H,FPS=720,1280,30;ff=imageio_ffmpeg.get_ffmpeg_exe();bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype('float32')
yy,xx=np.ogrid[:H,:W]
def cut(path,size,rect):
 im=cv2.resize(cv2.imread(path),size);mask=np.zeros(im.shape[:2],np.uint8);cv2.grabCut(im,mask,rect,None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==1)|(mask==3),255,0).astype('uint8');_,lab,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(lab==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return im[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255
def rgba(path):
 im=cv2.imread(path,cv2.IMREAD_UNCHANGED);a=im[:,:,3];x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return im[y:y+h,x:x+w,:3],a[y:y+h,x:x+w].astype('float32')/255
def fit(im,a,w,h):
 z=min(w/im.shape[1],h/im.shape[0]);s=(max(1,round(im.shape[1]*z)),max(1,round(im.shape[0]*z)));return cv2.resize(im,s),cv2.resize(a,s)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 v=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-v)+img[y0-y:y1-y,x0-x:x1-x]*v
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
person,pa=cut('character_poses/05_hearing_solutions.png',(512,640),(8,8,496,624));person,pa=fit(person,pa,180,360)
lens,la=cut('icon_previews/ceramic_04_detail.png',(512,512),(20,20,472,472));lens,la=fit(lens,la,220,220)
logo,loga=rgba('deliverables/logo_clean_transparent.png');logo,loga=fit(logo,loga,190,230)
product1,a1=rgba('assets/reel_hearing_cutout.png');product1,a1=fit(product1,a1,130,170)
product2,a2=cut('icon_previews/05_hearing_aid.png',(512,512),(20,20,472,472));product2,a2=fit(product2,a2,130,170)
# Separate the light in-ear concept from its navy studio background.
tmp=cv2.resize(cv2.imread('assets/hearing_in_ear_concept.png'),(704,384));v=tmp.max(axis=2).astype('float32')
a=np.clip((v-65)/35,0,1);binary=(a>.5).astype('uint8');_,labels,stats,_=cv2.connectedComponentsWithStats(binary,8)
keep=labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);a*=cv2.GaussianBlur(keep.astype('float32'),(3,3),0)
x,y,w,h=cv2.boundingRect(cv2.findNonZero((a>.1).astype('uint8')));product3,a3=fit(tmp[y:y+h,x:x+w],a[y:y+h,x:x+w],130,150)
products=[(product1,a1),(product3,a3),(product2,a2)]
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,color):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(r.reshape(s));b=f.getbbox(v);img=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(img).text((10-b[0],10-b[1]),v,font=f,fill=color);q=np.asarray(img);return cv2.cvtColor(q[:,:,:3],cv2.COLOR_RGB2BGR),q[:,:,3].astype('float32')/255
intro,introa=text('في سيلا تون بنقدم',72,(250,250,246,255));key,ka=text('حلــول سمعية',90,(32,203,199,255));more,morea=text('متنوعة',85,(250,250,246,255))
a8=np.uint8(ka*255);runs=[];start=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  f=np.where(a8[:,x-1]>127)[0]
  if x-start>3 and 2<len(f)<30 and f[-1]-f[0]+1==len(f):runs.append((x-start,start,x-1))
  start=x
if not runs:raise RuntimeError('no flat kashida')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)));cutpos=(best[1]+best[2])//2;maxextra=max(0,min(130,625-key.shape[1]))
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-ss','9.14','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','4.5','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene5_brand_orbit_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(round(4.5*FPS)):
  t=n/FPS;out=bg.copy();end=ease((t-3.65)/.7)
  # The outgoing magnifier is a cutout that gives way to the logo circle; no full-screen wipe.
  if t<.62:
   v=ease(t/.62);x=490+(360-490)*v;y=865+(265-865)*v;scale=1-.45*v
   w,h=round(lens.shape[1]*scale),round(lens.shape[0]*scale)
   blend(out,cv2.resize(lens,(w,h)),cv2.resize(la,(w,h)),x-w//2,y-h//2,1-v)
  ring=ease((t-.15)/.45)*(1-end)
  if ring>0:
   layer=np.zeros((H,W,3),np.uint8);cv2.circle(layer,(360,265),int(70+45*ring),(165,190,0),3,cv2.LINE_AA)
   out+=layer.astype('float32')*.8*ring+cv2.GaussianBlur(layer,(0,0),10).astype('float32')*.7*ring
  l=ease((t-.37)/.38)*(1-end);lx=360-logo.shape[1]//2;ly=265-logo.shape[0]//2
  blend(out,logo,loga,lx,ly,l)
  # Light sweep is clipped to logo alpha.
  sweep=np.exp(-((np.arange(logo.shape[1])-(t-.5)*300)/22)**2)[None,:]*loga*l
  if lx>=0 and ly>=0 and lx+logo.shape[1]<W and ly+logo.shape[0]<H:out[ly:ly+logo.shape[0],lx:lx+logo.shape[1]]+=sweep[:,:,None]*np.array([30,44,45],np.float32)
  v=ease((t-.65)/.38)*(1-end);blend(out,intro,introa,360-intro.shape[1]//2,442+18*(1-v),v)
  v=ease((t-1.05)/.72);extra=round(maxextra*v);word=np.concatenate((key[:,:cutpos],np.repeat(key[:,cutpos:cutpos+1],extra,axis=1),key[:,cutpos:]),axis=1);a=np.concatenate((ka[:,:cutpos],np.repeat(ka[:,cutpos:cutpos+1],extra,axis=1),ka[:,cutpos:]),axis=1)
  shown=round(word.shape[0]*ease((t-1.0)/.45))
  if shown:blend(out,word[-shown:],a[-shown:],360-word.shape[1]//2,650-shown,1-end)
  v=ease((t-2.08)/.35)*(1-end);blend(out,more,morea,360-more.shape[1]//2,687+12*(1-v),v)
  # Character stays near the side, with only a restrained float.
  appear=ease((t-.35)/.35);blend(out,person,pa,70,1140-person.shape[0]+3*math.sin(t*1.7),appear)
  orbit=ease((t-1.18)/.8)*(1-end)
  if orbit>0:
   angles=np.linspace(math.pi*1.08,math.pi*1.94,max(2,int(100*orbit)));xs=455+205*np.cos(angles);ys=960+125*np.sin(angles)
   arc=np.zeros((H,W,3),np.uint8);cv2.polylines(arc,[np.stack((xs,ys),axis=1).astype('int32')],False,(175,195,0),2,cv2.LINE_AA)
   out+=arc.astype('float32')*.7+cv2.GaussianBlur(arc,(0,0),7).astype('float32')*.4
  positions=[(290,905),(445,825),(610,905)]
  for i,((im,a),(x,y)) in enumerate(zip(products,positions)):
   v=ease((t-(1.3+i*.30))/.3);opacity=v*(1-end if i!=1 else 1)
   if opacity<=0:continue
   targetx=x+(360-x)*end if i==1 else x;targety=y+(860-y)*end if i==1 else y
   scale=(.85+.15*v)*(1+1.0*end if i==1 else 1);w=max(1,round(im.shape[1]*scale));h=max(1,round(im.shape[0]*scale))
   glow=np.exp(-((xx-targetx)**2+(yy-targety)**2)/(2*75**2)).astype('float32')*opacity;out+=glow[:,:,None]*np.array([12,20,5],np.float32)
   blend(out,cv2.resize(im,(w,h)),cv2.resize(a,(w,h)),targetx-w//2,targety-h//2,opacity)
  p.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
