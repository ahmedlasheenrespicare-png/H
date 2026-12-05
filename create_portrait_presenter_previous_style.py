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
src=os.environ.get('PRESENTER_VIDEO','/tmp/arena-coding-uploads/a_عايزه_يقول_النص_كله_.mov.txt');out='portrait_presenter_previous_style.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();W,H=1440,2560;fps=24;N=round(4.24*fps)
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
headline=make_text('بيفــــــــــــــــرق',192,(29,212,202,255),1320)
heading=make_text('الصوت',160,(255,255,250,255),650)
continuation=make_text('في كل لحظة',115,(255,255,250,255),670)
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
    if .020<=t<.640:
     text,aa=headline;visibility=ease((t-.02)/.10)*ease((.64-t)/.09);x=(W-text.shape[1])//2;y=1015
     # Apply only to background pixels; text is partially hidden by the speaker.
     x0=max(0,x);y0=max(0,y);x1=min(W,x+text.shape[1]);y1=min(H,y+text.shape[0]);m=aa[y0-y:y1-y,x0-x:x1-x]*(1-matte[y0:y1,x0:x1]);blend(frame,text[y0-y:y1-y,x0-x:x1-x],m,x0,y0,visibility)
    if .640<=t<4.180:
     phase=ease((t-1.95)/.22)+ease((t-2.91)/.22);vis=ease((t-.64)/.16)*ease((4.18-t)/.12);front=[];back=[]
     for j in range(3):
      theta=(j-phase)*2*math.pi/3;depth=math.cos(theta);cx=720+600*math.sin(theta);cy=1300+400*depth;scale=.63+.22*(depth+1)/2;w=round(510*scale);h=round(352*scale);img=cv2.resize(cards[j],(w,h),interpolation=cv2.INTER_AREA);x=round(cx-w/2);y=round(cy-h/2);(front if depth>0 else back).append((depth,img,x,y))
     for _,img,x,y in sorted(back,key=lambda q:q[0]):
      h,w=img.shape[:2];x0=max(0,x);x1=min(W,x+w);y0=max(0,y);y1=min(H,y+h)
      if x0<x1 and y0<y1:
       b=img[y0-y:y1-y,x0-x:x1-x];a=b[:,:,3].astype('float32')/255*(1-matte[y0:y1,x0:x1]);blend(frame,b[:,:,:3],a,x0,y0,vis*.84)
     for _,img,x,y in sorted(front,key=lambda q:q[0]):rgba_overlay(frame,img,x,y,vis)
    # Use the previous treatment rather than a lower subtitle strip.
    if .020<=t<.640:
     img,aa=heading;v=ease((t-.02)/.09)*ease((.64-t)/.10);x=130;y=265
     shadow=cv2.GaussianBlur(aa,(0,0),7);blend(frame,np.zeros_like(img),shadow,x+4,y+5,v*.7);blend(frame,img,aa,x,y,v)
     # Twin audio-style bars, kept near the heading, not over the face.
     band=np.zeros((60,1080,3),np.uint8);mid=30
     for k in range(16):
      for side in [0,1]:
       xx=22+k*8 if side==0 else min(1070,650+k*8);height=round(2+14*(1-abs(k-7.5)/8)*(.55+.45*math.sin(t*10+k*.55)))
       cv2.line(band,(xx,mid-height),(xx,mid+height),(182,211,28),3,cv2.LINE_AA)
     smallalpha=np.max(band,axis=2).astype('float32')/255;blend(frame,band,smallalpha,45,440,v)
    elif .640<=t<1.680:
     img,aa=continuation;v=ease((t-.64)/.10)*ease((1.68-t)/.14);x=100;y=270
     shadow=cv2.GaussianBlur(aa,(0,0),7);blend(frame,np.zeros_like(img),shadow,x+4,y+5,v*.65);blend(frame,img,aa,x,y,v)
    rgba_overlay(frame,logo,W-logo.shape[1]-65,70)
    # Live background blur under the fixed contact art; video remains visible through glass.
    band=frame[strip_y:strip_y+targeth,strip_x:strip_x+targetw].astype('float32');bl=cv2.GaussianBlur(band,(0,0),16);glass=bl*.75+np.array([122,125,42],dtype='float32')*.25;m=mask[:,:,None];band[:]=band*(1-m)+glass*m;ao=strip[:,:,3].astype('float32')[:,:,None]/255;band[:]=band*(1-ao)+strip[:,:,:3]*ao;frame[strip_y:strip_y+targeth,strip_x:strip_x+targetw]=np.uint8(np.clip(band,0,255))
    enc.stdin.write(frame.tobytes())
 finally:
  enc.stdin.close();raw.stdout.close();raw.wait()
 if enc.wait():raise RuntimeError('Video encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i',src,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
