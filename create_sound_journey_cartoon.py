"""Render one continuous illustrated canvas through a moving vertical camera."""
import math,subprocess,os,glob
import cv2, numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
W,H=3400,8500
# A single, vertically continuous dark teal canvas.
y=np.linspace(0,1,H,dtype=np.float32)[:,None]; x=np.linspace(0,1,W,dtype=np.float32)[None,:]
bg=np.empty((H,W,3),np.uint8)
bg[:,:,0]=np.clip(5+6*np.sin(y*18)+3*x,0,255);bg[:,:,1]=np.clip(19+10*(1-x)+5*np.sin(y*12),0,255);bg[:,:,2]=np.clip(32+9*x+5*np.sin(y*14),0,255)
# Soft local colour fields differentiate sections while retaining one shared canvas.
for bx,by,r,color in [(2600,2800,1450,(7,28,29)),(2600,4500,1400,(7,30,31)),(700,7200,1350,(8,22,28))]:
 x0=max(0,bx-r);x1=min(W,bx+r);y0=max(0,by-r);y1=min(H,by+r)
 yy=(np.arange(y0,y1,dtype=np.float32)-by)[:,None]/r;xx=(np.arange(x0,x1,dtype=np.float32)-bx)[None,:]/r
 opacity=np.maximum(0,1-np.sqrt(xx*xx+yy*yy))**1.5
 for channel,amount in enumerate(color):
  bg[y0:y1,x0:x1,channel]=np.clip(bg[y0:y1,x0:x1,channel].astype(np.float32)+opacity*amount,0,255).astype(np.uint8)
canvas=Image.fromarray(bg,'RGB').convert('RGBA');d=ImageDraw.Draw(canvas)
centers=[(650,1100),(2600,1100),(2600,2800),(700,2800),(700,4500),(2600,4500),(2600,6200),(700,7200)]
reshaper=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
def ar(t):return get_display(reshaper.reshape(t))
f1=ImageFont.truetype('fonts/Cairo-Variable.ttf',88);f1.set_variation_by_name('Bold');f2=ImageFont.truetype('fonts/Cairo-Variable.ttf',150);f2.set_variation_by_name('Black');f3=ImageFont.truetype('fonts/Cairo-Variable.ttf',68);f3.set_variation_by_name('Bold')
scenes=[('الصوت','بيفرق','في كل لحظة'),('من ضحكة','بتحبها',''),('لكلمة','بتطمنك',''),('كل تفصيلة','تستاهل','تسمعها'),('في','سيلا تون','بنقدم'),('حلول سمعية متنوعة','وصيانة','وبرمجة للسماعات'),('عشان تفضل قريب من','الأصوات','اللي تهمك')]
# Derive transparent character cutouts from the seven approved pose images.
os.makedirs('/tmp/reel_character_cuts',exist_ok=True)
for i,path in enumerate(sorted(glob.glob('character_poses/*.png'))):
 img=cv2.resize(cv2.imread(path),(512,640));mask=np.zeros((640,512),np.uint8)
 cv2.grabCut(img,mask,(8,8,496,624),None,None,5,cv2.GC_INIT_WITH_RECT)
 alpha=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8');alpha=cv2.GaussianBlur(alpha,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(alpha));rgba=cv2.cvtColor(img,cv2.COLOR_BGR2BGRA);rgba[:,:,3]=alpha
 cv2.imwrite(f'/tmp/reel_character_cuts/{i}.png',rgba[y:y+h,x:x+w])
# Each typographic group and icon is a distinct animated layer.
layers=[]
stretch_specs=[]
for i,((cx,cy),(top,key,bottom)) in enumerate(zip(centers,scenes)):
 text=Image.new('RGBA',(900,800));d=ImageDraw.Draw(text)
 # The reference uses asymmetric captions and different arrangements per beat.
 top_x=[590,310,600,450,580,450,450][i]; bottom_x=[300,450,450,610,300,450,450][i]
 if len(top)>17: top_x=450
 d.text((top_x,165),ar(top),font=f3 if len(top)>17 else f1,fill=(245,248,244,255),anchor='mm')
 if bottom:d.text((bottom_x,450),ar(bottom),font=f3,fill=(241,245,241,255),anchor='mm')
 # Sparse brand-colour accents, never a frame around the text.
 if i%3==0 and i!=6:
  d.rounded_rectangle((115,152,220,162),radius=5,fill=(32,187,184,200))
 elif i%3==1:
  for k in range(3):d.ellipse((755+k*30,135,769+k*30,149),fill=(222,187,103,210))
 elif i%3==2 and i!=5:
  d.polygon([(98,160),(175,110),(185,128),(108,178)],fill=(24,167,170,180))
 # Extend a joining stroke with Arabic kashida; do not distort the glyphs.
 positions={'بيفرق':3,'بتحبها':3,'بتطمنك':4,'تستاهل':2,'سيلا تون':2,'وصيانة':3,'الأصوات':4}
 cut=positions[key];visual=ar(key[:cut]+'ـ'*3+key[cut:])
 bounds=f2.getbbox(visual);tw=bounds[2]-bounds[0];th=bounds[3]-bounds[1]
 word=Image.new('RGBA',(tw+12,th+12));ImageDraw.Draw(word).text((6-bounds[0],6-bounds[1]),visual,font=f2,fill=(45,210,205,255))
 # Find a genuinely flat vertical slice within the repeated kashida glyphs.
 # Exclude letter strokes: only an identical run of single-segment columns qualifies.
 alpha=np.asarray(word.getchannel('A'));candidates=[];start=0
 for x in range(1,word.width):
  if not np.array_equal(alpha[:,x],alpha[:,x-1]):
   column=alpha[:,x-1];filled=np.where(column>127)[0]
   if x-start>3 and 2<len(filled)<30 and filled[-1]-filled[0]+1==len(filled):
    candidates.append((x-start,start,x-1))
   start=x
 if not candidates:raise RuntimeError('Could not find a clean joining stroke for '+key)
 longest=max(x[0] for x in candidates)
 good=[c for c in candidates if c[0]>=longest-1]
 chosen=min(good,key=lambda c:abs((c[1]+c[2])/2-word.width/2))
 stroke=(chosen[1]+chosen[2])//2
 stretch_specs.append((word,stroke,max(0,950-word.width)))
 keyword=Image.new('RGBA',(1050,800));keyword.alpha_composite(word,((1050-word.width)//2,305-word.height//2))
 icon_layer=Image.new('RGBA',(900,800))
 if i==4:
  # An AI-generated product visual, replacing the small ceramic icon.
  icon=Image.open('assets/reel_hearing_cutout.png').convert('RGBA');icon.thumbnail((395,345),Image.Resampling.LANCZOS)
 else:
  icon=Image.open('/tmp/reel_icons/%d.png'%i).convert('RGBA');icon_size=[235,285,245,275,260,280,250][i];icon.thumbnail((icon_size,icon_size),Image.Resampling.LANCZOS)
 ix=[620,255,610,245,625,270,600][i];iy=[510,495,535,505,440,495,520][i]
 glow=Image.new('RGBA',(350,350));gd=ImageDraw.Draw(glow);gd.ellipse((80,80,270,270),fill=(31,180,176,100));glow=glow.filter(ImageFilter.GaussianBlur(40))
 icon_layer.alpha_composite(glow,(ix-175,iy-35));icon_layer.alpha_composite(icon,(ix-icon.width//2,iy))
 if i==5:
  # Three service-related icons enter independently from the sides and gather.
  group=[]
  for n,src in enumerate((4,5,6)):
   part=Image.new('RGBA',(900,800));im=Image.open('/tmp/reel_icons/%d.png'%src).convert('RGBA');im.thumbnail((175,175),Image.Resampling.LANCZOS)
   part.alpha_composite(im,([195,450,705][n]-im.width//2,530))
   group.append(np.array(part))
  layers.append([np.array(keyword),np.array(text)]+group)
 else:layers.append([np.array(keyword),np.array(text),np.array(icon_layer)])
 # Pose is a separate image layer; its entrance is independent of text and icon.
 person=Image.open(f'/tmp/reel_character_cuts/{i}.png').convert('RGBA')
 person.thumbnail((380 if i==6 else 300,460 if i==5 else 510),Image.Resampling.LANCZOS)
 character=Image.new('RGBA',(900,1600))
 char_x=[220,675,235,675,230,450,230][i]
 char_y=1130 if i==5 else 1030
 character.alpha_composite(person,(char_x-person.width//2,char_y))
 layers[-1].append(np.array(character))
logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo.thumbnail((430,430),Image.Resampling.LANCZOS)
closing=Image.new('RGBA',(900,800));closing.alpha_composite(logo,((900-logo.width)//2,(800-logo.height)//2))
# The logo is revealed by three pieces that gently assemble in the final beat.
whole=np.array(closing);pieces=[];edge=[0,300,600,900]
for n in range(3):
 part=np.zeros_like(whole);part[:,edge[n]:edge[n+1]]=whole[:,edge[n]:edge[n+1]];pieces.append(part)
layers.append(pieces)
blurred=[[cv2.GaussianBlur(c,(0,0),9) for c in group] for group in layers]
canvas=canvas.convert('RGB');arr=np.asarray(canvas)
# Hold at each stop, then smoothly travel, with no cuts or resets.
times=[0,3.656,5.447,7.312,9.14,11.187,14.624,17.4]
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def camera(t):
 for i in range(len(times)-1):
  if t<times[i+1]:
   dur=min(.75,(times[i+1]-times[i])*.38);p=ease((t-(times[i+1]-dur))/dur)
   return tuple(centers[i][k]*(1-p)+centers[i+1][k]*p for k in range(2))
 return centers[-1]
ff=imageio_ffmpeg.get_ffmpeg_exe();cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','pipe:0','-i','/tmp/arena-coding-uploads/mDDVycR652OlYc0djh5qkf-TZx9PVMw_forhQdkKogI.mp3.txt','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t','18.28','-movflags','+faststart','sound_journey_cartoon.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for i in range(439):
  t=i/24;cx,cy=camera(t); zoom=(1.0+.045*math.sin(t*.5))*(1-.12*ease((t-16.9)/.8)); vw=1080/zoom; vh=1920/zoom
  x0=max(0,min(W-vw,cx-vw/2));y0=max(0,min(H-vh,cy-vh/2))
  frame=cv2.resize(arr[int(y0):int(y0+vh),int(x0):int(x0+vw)],(720,1280),interpolation=cv2.INTER_AREA).astype(np.float32)
  # Focus follows the same smooth travel as the camera.
  weights=[0.0]*len(centers)
  idx=max(j for j,v in enumerate(times) if v<=t)
  if idx<len(times)-1:
   dur=min(.75,(times[idx+1]-times[idx])*.38); progress=ease((t-(times[idx+1]-dur))/dur)
   weights[idx]=1-progress; weights[idx+1]=progress
  else: weights[-1]=1
  # First active panel enters rather than appearing at full scale on frame one.
  if t<.4:weights[0]*=ease(t/.4)
  # Fine wave rings sit behind the final logo and settle as the camera pulls out.
  if t>16.8:
   center=(int((centers[-1][0]-x0)*720/vw),int((centers[-1][1]-y0)*1280/vh))
   temp=frame.copy()
   for n in range(3):
    r=int(80+(t-16.8)*125+n*65)
    cv2.ellipse(temp,center,(r,int(r*.30)),0,0,360,(35,155,155),2,cv2.LINE_AA)
   frame=cv2.addWeighted(temp,.18*min(1,(t-16.8)*2),frame,1-.18*min(1,(t-16.8)*2),0)
  for j,((px,py),weight) in enumerate(zip(centers,weights)):
   if abs(px-cx)>1750 or abs(py-cy)>1700:continue
   for k,source_sharp in enumerate(layers[j]):
    # The keyword arrives first, supporting text follows, then the icon.
    entry=ease((t-(times[j]-.45+k*.15))/.35) if weight>0 else 0
    emphasis=weight*entry; scale=.66+.34*weight
    if j<len(scenes) and k==0:
     word,cut,max_extra=stretch_specs[j]
     # Start with the arriving phrase and finish well before the next transition.
     duration=min(.8,(times[j+1]-times[j])*.45)
     extra=round(max_extra*ease((t-max(0,times[j]-.42))/duration))
     stretched=Image.new('RGBA',(word.width+extra,word.height))
     stretched.alpha_composite(word.crop((0,0,cut,word.height)),(0,0))
     if extra:stretched.alpha_composite(word.crop((cut,0,cut+1,word.height)).resize((extra+1,word.height)),(cut,0))
     stretched.alpha_composite(word.crop((cut+1,0,word.width,word.height)),(cut+extra+1,0))
     keylayer=Image.new('RGBA',(1050,800));keylayer.alpha_composite(stretched,((1050-stretched.width)//2,305-stretched.height//2))
     source_sharp=np.asarray(keylayer)
     source_blur=cv2.GaussianBlur(source_sharp,(0,0),9) if weight<.98 else source_sharp
    else: source_blur=blurred[j][k]
    source=cv2.addWeighted(source_sharp,weight,source_blur,1-weight,0)
    iw=max(1,int(source.shape[1]*scale*720/vw));ih=max(1,int(source.shape[0]*scale*1280/vh))
    layer=cv2.resize(source,(iw,ih),interpolation=cv2.INTER_AREA)
    drift=math.sin(t*.7+j)*4*(k+1);vertical=0
    if j==5 and 2<=k<=4:drift += [-95,0,95][k-2]*(1-entry)
    # A departing keyword leads gently toward the next camera destination.
    if k==0 and j<7 and t>=times[j] and weight<1:
     dx=centers[j+1][0]-px;dy=centers[j+1][1]-py;length=max(1,math.hypot(dx,dy))
     drift += 125*(1-weight)*dx/length;vertical += 100*(1-weight)*dy/length
    if j==7:
     drift += [-90,0,90][k]*(1-entry);vertical += [15,-55,15][k]*(1-entry)
    lx=int((px-x0)*720/vw-iw/2+drift);ly=int((py-y0)*1280/vh-ih/2+(1-weight)*20+(1-entry)*35+vertical)
    left=max(0,lx);top=max(0,ly);right=min(720,lx+iw);bottom=min(1280,ly+ih)
    if left>=right or top>=bottom:continue
    cut=layer[top-ly:bottom-ly,left-lx:right-lx].astype(np.float32)
    alpha=cut[:,:,3:4]/255*(.35*(1-weight)+emphasis)
    alpha=np.clip(alpha,0,1)
    frame[top:bottom,left:right]=cut[:,:,:3]*alpha+frame[top:bottom,left:right]*(1-alpha)
  # A single set of diagonal brand-colour bars crosses the frame during travel.
  if 8.45<t<9.18:
   u=(t-8.45)/.73; offset=int(-1600+3000*ease(u))
   overlay=frame.copy()
   for n,color in enumerate(((25,196,190),(12,116,118),(216,178,91))):
    x=offset+n*170
    cv2.line(overlay,(x,-150),(x+650,1430),color,90,cv2.LINE_AA)
   frame=cv2.addWeighted(overlay,.86,frame,.14,0)
  p.stdin.write(np.clip(frame,0,255).astype(np.uint8).tobytes())
finally:p.stdin.close()
if p.wait():raise RuntimeError('render failed')
