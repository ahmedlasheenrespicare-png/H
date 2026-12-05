"""Detail scene: precise focus pull, undistorted kashida and a delicate sound wave."""
import cv2,numpy as np,math,subprocess
from PIL import Image,ImageDraw,ImageFont
import arabic_reshaper,imageio_ffmpeg
from bidi.algorithm import get_display
W,H,FPS=720,1280,60;ff=imageio_ffmpeg.get_ffmpeg_exe()
bg=cv2.resize(cv2.imread('assets/scene1_depth_empty.png'),(W,H)).astype('float32')
yy,xx=np.ogrid[:H,:W]
def cut(path,size,rect):
 im=cv2.resize(cv2.imread(path),size);mask=np.zeros(im.shape[:2],np.uint8)
 cv2.grabCut(im,mask,rect,None,None,6,cv2.GC_INIT_WITH_RECT);a=np.where((mask==1)|(mask==3),255,0).astype('uint8')
 _,labels,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return im[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255
person,pa=cut('character_poses/04_detail.png',(512,640),(8,8,496,624))
scale=min(200/person.shape[1],440/person.shape[0]);person=cv2.resize(person,None,fx=scale,fy=scale);pa=cv2.resize(pa,(person.shape[1],person.shape[0]))
icon,ia=cut('icon_previews/ceramic_04_detail.png',(512,512),(20,20,472,472))
# Discard the source photo's dark floor shadow, which is not part of the icon.
yidx=np.arange(ia.shape[0])[:,None];low=(yidx>ia.shape[0]*.78);brightness=icon.max(axis=2)
ia*=np.where(low,np.clip((brightness.astype(np.float32)-30)/55,0,1),1)
scale=min(260/icon.shape[1],270/icon.shape[0]);icon=cv2.resize(icon,None,fx=scale,fy=scale);ia=cv2.resize(ia,(icon.shape[1],icon.shape[0]))
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
f=ImageFont.truetype('fonts/Cairo-Variable.ttf',106);f.set_variation_by_name('Black')
def text(s,color,font=f):
 visual=get_display(r.reshape(s));b=font.getbbox(visual);im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),visual,font=font,fill=color)
 x=np.array(im);return cv2.cvtColor(x[:,:,:3],cv2.COLOR_RGB2BGR),x[:,:,3].astype('float32')/255
kol,kol_a=text('كل',(250,250,246,255));detail,detail_a=text('تفصيلة',(250,250,246,255));key,ka=text('تســتاهل',(32,203,199,255));small=ImageFont.truetype('fonts/Cairo-Variable.ttf',76);small.set_variation_by_name('Black');bottom,ba=text('تسمعها',(250,250,246,255),small)
# Only a constant, flat column belonging to the actual kashida is extended.
a8=(ka*255).astype('uint8');runs=[];start=0
for x in range(1,a8.shape[1]):
 if not np.array_equal(a8[:,x],a8[:,x-1]):
  filled=np.where(a8[:,x-1]>127)[0]
  if x-start>3 and 2<len(filled)<30 and filled[-1]-filled[0]+1==len(filled):runs.append((x-start,start,x-1))
  start=x
if not runs:raise RuntimeError('No clean joining stroke in تستاهل')
best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-key.shape[1]/2)));cut=(best[1]+best[2])//2;extra_max=max(0,610-key.shape[1])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 a=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-a)+img[y0-y:y1-y,x0-x:x1-x]*a
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','pipe:0','-ss','7.312','-i','sound_journey_cartoon.mp4','-map','0:v','-map','1:a','-t','3','-vf','scale=2160:3840:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','scene4_detail_focus_preview.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for n in range(FPS*3):
  t=n/FPS;out=bg.copy()
  # Illustration remains a cutout: gentle floating, not body or lip animation.
  blend(out,person,pa,465,750+3*math.sin(t*2),ease((t-.10)/.32))
  entry=ease((t-.3)/.38);k=.88+.12*entry+.035*math.exp(-max(t-.68,0)*7)*math.sin(max(t-.68,0)*19)
  iw,ih=round(icon.shape[1]*k),round(icon.shape[0]*k)
  glow=np.exp(-((xx-210)**2+(yy-880)**2)/(2*110**2)).astype('float32')*entry
  out+=glow[:,:,None]*np.array([12,18,6],np.float32)
  blend(out,cv2.resize(icon,(iw,ih)),cv2.resize(ia,(iw,ih)),215-iw//2,870-ih//2+4*math.sin(t*1.7),entry)
  for i in range(4):
   q=(t*.32+i*.22)%1;x=215+int(75*math.cos(i*1.8));y=int(760-85*q);cv2.circle(out,(x,y),2,(35,155,210),-1,cv2.LINE_AA)
  # Separate whole words, not individual Arabic glyphs, to keep shaping intact.
  gap=3;fullwidth=detail.shape[1]+gap+kol.shape[1];left=360-fullwidth//2
  k=ease((t-.10)/.16);blend(out,kol,kol_a,left+detail.shape[1]+gap,245,k)
  focus=ease((t-.28)/.48);z=.68+.32*focus
  dw,dh=max(1,round(detail.shape[1]*z)),max(1,round(detail.shape[0]*z))
  sharpen=cv2.resize(detail_a,(dw,dh));sigma=(1-focus)*12
  if sigma>.1:sharpen=cv2.GaussianBlur(sharpen,(0,0),sigma)
  blend(out,cv2.resize(detail,(dw,dh)),sharpen,left+(detail.shape[1]-dw)//2,245+(detail.shape[0]-dh)//2,focus)
  progress=ease((t-.60)/.95);extra=round(extra_max*progress)
  word=np.concatenate((key[:,:cut],np.repeat(key[:,cut:cut+1],extra,axis=1),key[:,cut:]),axis=1)
  alpha=np.concatenate((ka[:,:cut],np.repeat(ka[:,cut:cut+1],extra,axis=1),ka[:,cut:]),axis=1)
  v=ease((t-.56)/.55);vis=round(word.shape[0]*v)
  if vis>0:blend(out,word[-vis:],alpha[-vis:],360-word.shape[1]//2,515-vis,v)
  a=ease((t-1.10)/.45);blend(out,bottom,ba,360-bottom.shape[1]//2,565+18*(1-a),a)
  # Delicate high-frequency waveform settles into a short line, then disappears.
  alpha=ease((t-1.15)/.22)*(1-ease((t-2.25)/.40))
  if alpha>0:
   u=np.linspace(0,1,200);xs=260+200*u
   amp=5*(1-ease((t-1.32)/.72));ys=665+amp*np.sin(u*math.pi*28)*np.sin(math.pi*u)
   pts=np.stack((xs,ys),axis=1).astype('int32');layer=np.zeros((H,W,3),np.uint8)
   cv2.polylines(layer,[pts],False,(190,200,8),2,cv2.LINE_AA)
   out+=layer.astype('float32')*alpha*.75
  # Slow camera push as the details come into focus.
  z=1+.016*ease(t/3);cw=int(W/z);ch=int(H/z);x0=int((W-cw)*.5);y0=int((H-ch)*.6)
  frame=cv2.resize(np.clip(out,0,255).astype('uint8')[y0:y0+ch,x0:x0+cw],(W,H));p.stdin.write(frame.tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('FFmpeg failed')
