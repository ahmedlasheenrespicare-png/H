"""Timed Arabic captions composited behind the speaker on the original landscape video.
Selfie segmentation is approximate. Audio is copied directly from the logo-only source.
Run with mediapipe 0.10.21, opencv-contrib-python-headless 4.11, Pillow and imageio-ffmpeg.
"""
import os,math,subprocess,tempfile
import cv2,numpy as np,mediapipe as mp,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
SOURCE='presenter_full_logo_only.mp4';OUTPUT='presenter_timed_behind_kashida.mp4';W,H=1280,720;ff=imageio_ffmpeg.get_ffmpeg_exe();cap=cv2.VideoCapture(SOURCE)
fps=cap.get(cv2.CAP_PROP_FPS);count=round(cap.get(cv2.CAP_PROP_FRAME_COUNT));assert fps and count and int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))==W and int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))==H
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def text(s,size,colour,maxwidth):
 f=ImageFont.truetype('fonts/Cairo-Variable.ttf',size);f.set_variation_by_name('Black');v=get_display(r.reshape(s));b=f.getbbox(v);im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(im).text((12-b[0],12-b[1]),v,font=f,fill=colour);a=np.asarray(im);im=cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2BGR);a=a[:,:,3].astype('float32')/255
 if im.shape[1]>maxwidth:
  k=maxwidth/im.shape[1];size=(maxwidth,round(im.shape[0]*k));im=cv2.resize(im,size);a=cv2.resize(a,size)
 return im,a
# Supplied timestamps are group-level. Inner splits are a visual approximation.
scenes=[
 (0.040,1.640,'الصوت','بيفــرق','في كل لحظة'),
 (1.640,2.830,'من ضحكة','بتحــبها',''),
 (2.830,4.020,'لكلمة','بتطمــنك',''),
 (4.020,4.970,'كل','تفصــيلة',''),
 (4.970,6.400,'في سيلا تون بنقدم','حلــول سمعية','متنوعة'),
 (6.400,8.200,'','وبــرمجة','للسماعات'),
 (8.200,10.000,'عشان تفضل قريب من','الأصــوات','اللي تهمك')]
data=[]
for start,end,top,key,bottom in scenes:
 hi,ha=text(top,70,(252,250,245,255),430) if top else (None,None)
 ki,ka=text(key,110,(40,215,207,255),750)
 bi,ba=text(bottom,57,(252,250,245,255),410) if bottom else (None,None)
 a8=np.uint8(ka*255);runs=[];left=0
 for x in range(1,a8.shape[1]):
  if not np.array_equal(a8[:,x],a8[:,x-1]):
   v=np.where(a8[:,x-1]>127)[0]
   if x-left>3 and 2<len(v)<30 and v[-1]-v[0]+1==len(v):runs.append((x-left,left,x-1))
   left=x
 if not runs:raise RuntimeError('No verified flat kashida: '+key)
 best=max(runs,key=lambda c:(c[0],-abs((c[1]+c[2])/2-ki.shape[1]/2)));stroke=(best[1]+best[2])//2
 data.append((hi,ha,ki,ka,bi,ba,stroke))
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def blend(dst,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;x0=max(0,x);y0=max(0,y);x1=min(W,x+w);y1=min(H,y+h)
 if x0>=x1 or y0>=y1:return
 k=a[y0-y:y1-y,x0-x:x1-x,None]*opacity;dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-k)+img[y0-y:y1-y,x0-x:x1-x]*k
def shadowtext(dst,img,a,x,y,opacity):
 blend(dst,np.zeros_like(img),cv2.GaussianBlur(a,(0,0),4),x+3,y+4,opacity*.55);blend(dst,img,a,x,y,opacity)
# Envelope for the decorative bars is computed from the original video's own audio.
raw=subprocess.run([ff,'-v','error','-i',SOURCE,'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],capture_output=True,check=True).stdout;audio=np.frombuffer(raw,dtype='<f4');levels=[]
for n in range(count):
 chunk=audio[int(n*16000/fps):int((n+1)*16000/fps)];levels.append(float(np.sqrt(np.mean(chunk*chunk))) if len(chunk) else 0.)
levels=np.convolve(levels,np.ones(5)/5,mode='same');levels=np.clip(levels/max(.001,np.percentile(levels,90)),0,1)
with tempfile.TemporaryDirectory(prefix='selatone_person_') as td:
 silent=os.path.join(td,'silent.mp4')
 enc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 lastmask=None
 try:
  with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as model:
   for n in range(count):
    ok,frame=cap.read()
    if not ok:raise RuntimeError(f'Missing frame {n}')
    t=n/fps;idx=next((j for j,(a,b,*_) in enumerate(scenes) if a<=t<b),None)
    if idx is None:enc.stdin.write(frame.tobytes());continue
    a,b,_,_,_=scenes[idx];local=t-a;duration=b-a;opacity=ease(local/.12)*ease((b-t)/.14)
    # Isolate the largest connected person; a few pixels of feather protect hair edges.
    small=cv2.resize(frame,(640,360));conf=model.process(cv2.cvtColor(small,cv2.COLOR_BGR2RGB)).segmentation_mask
    binary=(conf>.40).astype('uint8');num,labels,stats,_=cv2.connectedComponentsWithStats(binary,8)
    if num>1:
     person=1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);keep=(labels==person).astype('uint8')
     keep=cv2.dilate(keep,np.ones((5,5),np.uint8));conf=conf*keep
    if lastmask is not None:conf=.68*conf+.32*lastmask
    lastmask=conf
    matte=cv2.resize(conf,(W,H));matte=cv2.GaussianBlur(matte,(0,0),2.0);matte=np.clip((matte-.20)/.55,0,1)[:,:,None]
    layer=frame.astype(np.float32).copy();hi,ha,key,ka,foot,fa,cutpos=data[idx]
    if hi is not None:
     v=ease(local/.23)*opacity;topx=104;top_y=40
     # Similar twin sound bars to the earlier previews, restricted to the free upper left.
     bars=np.zeros((H,W,3),np.uint8);baseline=top_y+hi.shape[0]//2
     for side in (-1,1):
      origin=topx-14 if side<0 else topx+hi.shape[1]+14;space=origin-20 if side<0 else 1020-origin;span=max(0,min(80,space))
      for k in range(0,int(span),7):
       x=round(origin+side*k);env=math.sin(math.pi*(k+7)/(span+10))**.75;beat=.4+.6*(.5+.5*math.sin(t*8+k*.2));height=2+round(13*env*(.3+.7*levels[n])*beat)
       cv2.line(bars,(x,baseline-height),(x,baseline+height),(155,198,20),2,cv2.LINE_AA)
     layer+=bars.astype('float32')*v*.85
     shadowtext(layer,hi,ha,topx,top_y,v)
    progress=ease((local-.08)/min(.45,max(.2,duration*.42)));extra=round(max(0,1120-key.shape[1])*progress)
    word=np.concatenate((key[:,:cutpos],np.repeat(key[:,cutpos:cutpos+1],extra,axis=1),key[:,cutpos:]),axis=1)
    alpha=np.concatenate((ka[:,:cutpos],np.repeat(ka[:,cutpos:cutpos+1],extra,axis=1),ka[:,cutpos:]),axis=1)
    reveal=ease((local-.04)/.22)*opacity
    shadowtext(layer,word,alpha,(W-word.shape[1])//2,220,reveal)
    if foot is not None:
     # The user supplied 7.680s as the start of «للسماعات».
     offset=(7.680-a) if idx==5 else min(.55,duration*.40)
     v=ease((local-offset)/.20)*opacity;shadowtext(layer,foot,fa,75,395,v)
    # Do not alter any pixel in the original logo area.
    layer[:170,1120:]=frame[:170,1120:]
    out=layer*(1-matte)+frame.astype('float32')*matte
    enc.stdin.write(np.clip(out,0,255).astype('uint8').tobytes())
 finally:
  cap.release();enc.stdin.close()
 if enc.wait():raise RuntimeError('Video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i',SOURCE,'-map','0:v:0','-map','1:a?','-map_metadata','1','-c:v','copy','-c:a','copy','-movflags','+faststart',OUTPUT],check=True)
