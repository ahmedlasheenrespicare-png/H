"""Portrait preview with speaker-matted headline, 2.5D orbit cards and contact strip.
Groups and timings for the lower text were supplied by the user. Card transitions inside
subtitle groups are approximate. Source audio is copied without re-encoding.
Requires mediapipe 0.10.21, opencv-contrib-python-headless, Pillow, imageio-ffmpeg,
arabic-reshaper and python-bidi. Set PRESENTER_VIDEO to the original upload to re-render.
"""
import os,math,subprocess,tempfile
import cv2,numpy as np,mediapipe as mp,imageio_ffmpeg,arabic_reshaper
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
src=os.environ.get('PRESENTER_VIDEO','/tmp/arena-coding-uploads/a_عايزه_يقول_النص_كله_.mov.txt');out='portrait_presenter_soundwave_concept.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();W,H=1440,2560;fps=24;N=round(4.24*fps)
fontfile='fonts/Cairo-Variable.ttf';reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def make_text(text,size,col,maxwidth):
 f=ImageFont.truetype(fontfile,size);f.set_variation_by_name('Black');s=get_display(reshaper.reshape(text));bb=f.getbbox(s,stroke_width=2);width=bb[2]-bb[0];height=bb[3]-bb[1];im=Image.new('RGBA',(width+28,height+28));ImageDraw.Draw(im).text((14-bb[0],14-bb[1]),s,font=f,fill=col,stroke_width=2,stroke_fill=(0,24,22,140));a=np.asarray(im);b=cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2BGR);alpha=a[:,:,3].astype('float32')/255
 if b.shape[1]>maxwidth:
  z=maxwidth/b.shape[1];sz=(maxwidth,round(b.shape[0]*z));b=cv2.resize(b,sz);alpha=cv2.resize(alpha,sz)
 return b,alpha
def blend(frame,img,a,x,y,opacity=1):
 x=int(x);y=int(y);h,w=a.shape;xa=max(0,x);xb=min(W,x+w);ya=max(0,y);yb=min(H,y+h)
 if xa>=xb or ya>=yb:return
 aa=a[ya-y:yb-y,xa-x:xb-x,None]*opacity;crop=frame[ya:yb,xa:xb];crop[:]=crop*(1-aa)+img[ya-y:yb-y,xa-x:xb-x]*aa
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def rgba_overlay(frame,img,x,y,opacity=1):
 blend(frame,img[:,:,:3],img[:,:,3].astype('float32')/255,x,y,opacity)
# Exact timestamp groups supplied by the user.
subs=[(.020,.640,'الصوت بيفرق في',True),(.640,1.680,'كل لحظة من ضحكة',False),(1.680,2.450,'بتحبها لكلمة',True),(2.450,2.910,'تطمنك',True),(2.910,3.820,'كل تفصيلة تستاهل',False),(3.820,4.180,'تسمعها',True)]
subimgs=[make_text(s,102,(32,217,209,255) if accent else (255,255,250,255),1270) for _,_,s,accent in subs]
# Kashida is inserted as actual Arabic joining characters, not by scaling glyphs.
headline_variants=[make_text('بيف'+'ـ'*n+'رق',205,(29,212,202,255),1320) for n in range(1,18)]
detail_variants=[make_text('تس'+'ـ'*n+'تاهل',190,(29,212,202,255),1320) for n in range(1,18)]
raw_audio=subprocess.run([ff,'-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],capture_output=True,check=True).stdout
samples=np.frombuffer(raw_audio,dtype='<f4');levels=[]
for n in range(N):
 piece=samples[int(n*16000/fps):int((n+1)*16000/fps)];levels.append(float(np.sqrt(np.mean(piece*piece))) if len(piece) else 0.)
levels=np.clip(np.convolve(levels,np.ones(5)/5,mode='same')/max(.001,np.percentile(levels,90)),0,1)

card0=cv2.imread('assets/glass_card_alternative_cutout.png',cv2.IMREAD_UNCHANGED);assert card0 is not None
# Labels intentionally follow the original card concept; timing transitions are approximate.
card_text=[('من ضحكة','بتحــبها'),('لكلمة','تطمــنك'),('كل تفصيلة','تستاهل تسمعها')];cards=[]
for a,b in card_text:
 base=cv2.resize(card0,(510,352),interpolation=cv2.INTER_AREA)
 for text,y,sz,col,maxw in [(a,58,56,(39,75,73,255),420),(b,128,61,(0,140,134,255),420)]:
  im,al=make_text(text,sz,col,maxw);x=(510-im.shape[1])//2;yy=y
  roi=base[yy:yy+im.shape[0],x:x+im.shape[1],:3];roi[:]=np.uint8(roi*(1-al[:,:,None])+im*al[:,:,None])
 cards.append(base)
logo=cv2.imread('deliverables/logo_clean_transparent.png',cv2.IMREAD_UNCHANGED);alpha=logo[:,:,3];yy,xx=np.where(alpha>0);logo=logo[yy.min():yy.max()+1,xx.min():xx.max()+1];logo=cv2.resize(logo,(round(logo.shape[1]*160/logo.shape[0]),160),interpolation=cv2.INTER_AREA)
# The previously approved reference-style contact graphic, scaled as one horizontal bar.
strip=cv2.imread('assets/contact_strip_foreground.png',cv2.IMREAD_UNCHANGED)[570:710,12:1267];mask=cv2.imread('assets/contact_strip_mask.png',cv2.IMREAD_GRAYSCALE)[570:710,12:1267];targetw=1410;targeth=round(strip.shape[0]*targetw/strip.shape[1]);strip=cv2.resize(strip,(targetw,targeth));mask=cv2.resize(mask,(targetw,targeth)).astype('float32')/255;strip_y=H-targeth-18;strip_x=(W-targetw)//2
raw=subprocess.Popen([ff,'-v','error','-i',src,'-map','0:v:0','-vf','fps=24','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=subprocess.PIPE)
with tempfile.TemporaryDirectory(prefix='portrait_orbit_') as td:
 silent=os.path.join(td,'silent.mp4');enc=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 last=None
 try:
  with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as model:
   for n in range(N):
    buf=raw.stdout.read(W*H*3)
    if len(buf)!=W*H*3:break
    frame=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy();t=n/fps
    seg=model.process(cv2.cvtColor(cv2.resize(frame,(360,640)),cv2.COLOR_BGR2RGB)).segmentation_mask;binary=(seg>.4).astype('uint8');num,ids,stats,_=cv2.connectedComponentsWithStats(binary,8)
    if num>1:
     keep=(ids==1+np.argmax(stats[1:,cv2.CC_STAT_AREA])).astype('uint8');keep=cv2.dilate(keep,np.ones((3,3),np.uint8));seg=seg*keep
    if last is not None:seg=.72*seg+.28*last
    last=seg;matte=cv2.GaussianBlur(cv2.resize(seg,(W,H)),(0,0),2);matte=np.clip((matte-.2)/.55,0,1)
    # Large joining strokes sit behind the speaker, never geometrically stretching letters.
    behind=None;z=0
    if .020<=t<.640:
     idx=min(16,int(ease((t-.02)/.38)*16));behind=headline_variants[idx];z=ease((t-.02)/.10)*ease((.64-t)/.09)
    elif 2.910<=t<3.820:
     idx=min(16,int(ease((t-2.91)/.48)*16));behind=detail_variants[idx];z=ease((t-2.91)/.12)*ease((3.82-t)/.12)
    if behind is not None:
     text,aa=behind;x=(W-text.shape[1])//2;y=1090
     x0=max(0,x);y0=max(0,y);x1=min(W,x+text.shape[1]);y1=min(H,y+text.shape[0]);m=aa[y0-y:y1-y,x0-x:x1-x]*(1-matte[y0:y1,x0:x1]);blend(frame,text[y0-y:y1-y,x0-x:x1-x],m,x0,y0,z)
    for idx,(start,end,_,_) in enumerate(subs):
     if start<=t<end:
      img,aa=subimgs[idx];u=ease((t-start)/.15);v=ease((t-start)/.07)*ease((end-t)/.07);scale=.92+.08*u;w=max(1,round(img.shape[1]*scale));h=max(1,round(img.shape[0]*scale));im=cv2.resize(img,(w,h));a=cv2.resize(aa,(w,h));x=(W-w)//2+round((1-u)*(36 if idx%2==0 else -36));y=290+round((1-u)*20)
      shadow=cv2.GaussianBlur(a,(0,0),8);blend(frame,np.zeros_like(im),shadow,x+4,y+7,v*.8);blend(frame,im,a,x,y,v)
      # A temporary, responding sound wave beneath the words fades with each phrase.
      overlay=np.zeros((150,1280,3),np.uint8);alpha=np.zeros((150,1280),np.uint8);cy=68
      for k in range(49):
       xx=245+k*16;env=math.sin(math.pi*(k+1)/50)**.7;bar=int(2+23*env*(.25+.75*levels[n])*(.65+.35*math.sin(t*9+k*.4)))
       cv2.line(overlay,(xx,cy-bar),(xx,cy+bar),(185,208,24),4,cv2.LINE_AA);cv2.line(alpha,(xx,cy-bar),(xx,cy+bar),215,4,cv2.LINE_AA)
      # Minimal heart, speech bubble, sparkle; each is temporary and linked to the phrase.
      if idx in (1,2):
       cx,cy2=1110,66;scale_icon=.85+.15*math.sin(t*9)**2
       pts=[]
       for k in range(90):
        q=2*math.pi*k/90;hx=16*math.sin(q)**3;hy=13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q);pts.append((int(cx+hx*2.7*scale_icon),int(cy2-hy*2.7*scale_icon)))
       cv2.fillPoly(overlay,[np.array(pts,np.int32)],(100,192,242),cv2.LINE_AA);cv2.fillPoly(alpha,[np.array(pts,np.int32)],220,cv2.LINE_AA)
      elif idx==3:
       cv2.ellipse(overlay,(1110,61),(42,28),0,0,360,(225,220,42),4,cv2.LINE_AA);cv2.ellipse(alpha,(1110,61),(42,28),0,0,360,220,4,cv2.LINE_AA);cv2.line(overlay,(1090,83),(1080,98),(225,220,42),4,cv2.LINE_AA);cv2.line(alpha,(1090,83),(1080,98),220,4,cv2.LINE_AA)
      elif idx==4:
       for pts in [[(1080,65),(1140,65)],[(1110,35),(1110,95)],[(1091,46),(1129,84)],[(1129,46),(1091,84)]]:
        cv2.line(overlay,*pts,(98,193,242),3,cv2.LINE_AA);cv2.line(alpha,*pts,220,3,cv2.LINE_AA)
      blend(frame,overlay,alpha.astype('float32')/255,80,405,v);break
    rgba_overlay(frame,logo,W-logo.shape[1]-65,70)
    # Live background blur under the fixed contact art; video remains visible through glass.
    band=frame[strip_y:strip_y+targeth,strip_x:strip_x+targetw].astype('float32');bl=cv2.GaussianBlur(band,(0,0),16);glass=bl*.75+np.array([122,125,42],dtype='float32')*.25;m=mask[:,:,None];band[:]=band*(1-m)+glass*m;ao=strip[:,:,3].astype('float32')[:,:,None]/255;band[:]=band*(1-ao)+strip[:,:,:3]*ao;frame[strip_y:strip_y+targeth,strip_x:strip_x+targetw]=np.uint8(np.clip(band,0,255))
    enc.stdin.write(frame.tobytes())
 finally:
  enc.stdin.close();raw.stdout.close();raw.wait()
 if enc.wait():raise RuntimeError('Video encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i',src,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
