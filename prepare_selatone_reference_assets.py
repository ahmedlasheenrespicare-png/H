"""Prepare cutout image layers from existing user-approved artwork for motion design."""
import os,cv2,numpy as np
from PIL import Image
os.makedirs('assets/selatone_reference',exist_ok=True)
def cut(src,dst,rect):
 im=cv2.imread(src);assert im is not None;h,w=im.shape[:2];mask=np.zeros((h,w),np.uint8);x,y,rw,rh=rect;mask[y:y+rh,x:x+rw]=cv2.GC_PR_FGD
 bg=np.zeros((1,65),np.float64);fg=bg.copy();cv2.grabCut(im,mask,None,bg,fg,4,cv2.GC_INIT_WITH_MASK);a=np.where((mask==1)|(mask==3),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),.7)
 num,labels,stats,_=cv2.connectedComponentsWithStats((a>20).astype('uint8'),8)
 if num>1:
  main=1+np.argmax(stats[1:,cv2.CC_STAT_AREA]);keep=(labels==main).astype('uint8');keep=cv2.dilate(keep,np.ones((3,3),np.uint8));a*=keep
 rgba=cv2.cvtColor(im,cv2.COLOR_BGR2RGBA);rgba[:,:,3]=a;yy,xx=np.where(a>0)
 if not len(xx):raise ValueError(src)
 Image.fromarray(rgba[max(0,yy.min()-4):min(h,yy.max()+5),max(0,xx.min()-4):min(w,xx.max()+5)]).save('assets/selatone_reference/'+dst)
cut('assets/ear_no_arcs.png','ear.png',(280,160,480,690))
cut('icon_previews/ceramic_06_service.png','service.png',(170,150,680,720))
cut('assets/hearing_in_ear_concept.png','in_ear.png',(430,100,570,540))
# Suppress the navy background that remains inside the earbud's top notch.
im=Image.open('assets/selatone_reference/in_ear.png').convert('RGBA');a=np.array(im);r=a[:,:,0].astype('int16');g=a[:,:,1].astype('int16');b=a[:,:,2].astype('int16');bg=(r<100)&(b>r+10)&(b>g+5);a[:,:,3][bg]=0;Image.fromarray(a).save('assets/selatone_reference/in_ear.png')
logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo=logo.crop(logo.getchannel('A').getbbox());teal=Image.new('RGBA',logo.size,(0,137,132,0));teal.putalpha(logo.getchannel('A'));teal.save('assets/selatone_reference/logo_teal.png')
