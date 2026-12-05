"""Make a four-panel illustrative storyboard using existing artwork and a 3D background concept."""
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
import arabic_reshaper
from bidi.algorithm import get_display
W,H=720,1280
plate=ImageOps.fit(Image.open('assets/scene1_depth_empty.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
bg=np.array(plate)[:,:,::-1].copy();src=cv2.imread('scene1_existing.png')
def extract(rect):
 x0,y0,x1,y1=rect;crop=src[y0:y1,x0:x1];v=np.max(crop,axis=2).astype('float32');a=np.clip((v-45)/110,0,1);a[v<60]=0
 return x0,y0,crop,a
top=extract((355,445,558,516));dash=extract((125,457,220,493));key=extract((35,516,690,636));bottom=extract((120,644,410,711))
def cutout(path,size):
 img=cv2.resize(cv2.imread(path),size);h,w=img.shape[:2];m=np.zeros((h,w),np.uint8);cv2.grabCut(img,m,(8,8,w-16,h-16),None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((m==1)|(m==3),255,0).astype('uint8');n,lab,st,_=cv2.connectedComponentsWithStats(a,8);a=np.where(lab==1+np.argmax(st[1:,cv2.CC_STAT_AREA]),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));return img[y:y+h,x:x+w],a[y:y+h,x:x+w].astype('float32')/255
person,pa=cutout('character_poses/01_sound.png',(512,640));ear,ea=cutout('assets/ear_no_arcs.png',(512,512));person=cv2.resize(person,(160,340));pa=cv2.resize(pa,(160,340));ear=cv2.resize(ear,(100,145));ea=cv2.resize(ea,(100,145))
def put(dst,im,a,x,y):
 h,w=a.shape;alpha=a[:,:,None];dst[y:y+h,x:x+w]=dst[y:y+h,x:x+w]*(1-alpha)+im*alpha

def build(stage):
 pic=bg.astype('float32').copy();put(pic,person,pa,125,790);put(pic,ear,ea,427,711)
 if stage==0:
  grey=cv2.cvtColor(pic.astype('uint8'),cv2.COLOR_BGR2GRAY);pic=cv2.cvtColor(grey,cv2.COLOR_GRAY2BGR).astype('float32')*.72+45
  rng=np.random.default_rng(11);pic+=rng.normal(0,3,(H,W,1));pic[::5]*=.86
 if stage>=1:
  if stage==1:
   glow=np.zeros((H,W,3),np.uint8);cv2.circle(glow,(477,783),320,(220,230,15),5,cv2.LINE_AA);blur=cv2.GaussianBlur(glow,(0,0),12);pic=np.clip(pic+glow*.65+blur*.75,0,255)
  x,y,im,a=top;put(pic,im,a,x,y)
 if stage>=2:
  x,y,im,a=dash;put(pic,im,a,x,y)
  x,y,im,a=key
  if stage==2:
   remove=25;cut=225;im=np.concatenate((im[:,:cut],im[:,cut+remove:]),axis=1);a=np.concatenate((a[:,:cut],a[:,cut+remove:]),axis=1);x+=remove
  put(pic,im,a,x,y)
 if stage>=2:
  x,y,im,a=bottom
  # At two seconds the last word is still being revealed.
  if stage==2:
   im=im[:,120:];a=a[:,120:];x+=120
  put(pic,im,a,x,y)
  for n in range(3):cv2.ellipse(pic,(494,783),(55+18*n,68+14*n),0,-45,45,(220,220,0),3,cv2.LINE_AA)
 return Image.fromarray(cv2.cvtColor(np.clip(pic,0,255).astype('uint8'),cv2.COLOR_BGR2RGB))
# Separate panels are arranged into one image, not a generated multi-panel image.
sheet=Image.new('RGB',(1280,675),(240,244,244));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('fonts/Cairo-Variable.ttf',25);font.set_variation_by_name('Bold')
labels=['٠ ثانية','١ ثانية','٢ ثانية','٣ ثوانٍ']
resh=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
for i in range(4):
 x=20+i*315;panel=build(i).resize((295,525),Image.Resampling.LANCZOS);sheet.paste(panel,(x,35));label=get_display(resh.reshape(labels[i]));d.text((x+147,595),label,font=font,fill=(10,45,49),anchor='mm')
sheet.save('scene1_per_second_storyboard.png')
