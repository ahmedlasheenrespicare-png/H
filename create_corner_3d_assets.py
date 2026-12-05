"""Create transparent, flat illustrations and Arabic typography for the 3D set."""
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
import arabic_reshaper
from pathlib import Path
out=Path('assets/corner_3d');out.mkdir(exist_ok=True,parents=True)
def cut(path, name, rect, size):
 im=cv2.resize(cv2.imread(path),size);mask=np.zeros(im.shape[:2],np.uint8);cv2.grabCut(im,mask,rect,None,None,6,cv2.GC_INIT_WITH_RECT)
 a=np.uint8((mask==1)|(mask==3))*255;_,labels,stats,_=cv2.connectedComponentsWithStats(a,8);ids=np.argsort(stats[1:,cv2.CC_STAT_AREA])[::-1][:2 if name=='laugh.png' else 1]+1;a=np.uint8(np.isin(labels,ids))*255
 a=cv2.GaussianBlur(a,(3,3),0);x,y,w,h=cv2.boundingRect(cv2.findNonZero(a));cv2.imwrite(str(out/name),np.dstack((im[y:y+h,x:x+w],a[y:y+h,x:x+w])))
cut('character_poses/01_sound.png','person1.png',(8,8,496,624),(512,640))
cut('character_poses/02_laughter.png','person2.png',(8,8,496,624),(512,640))
cut('assets/ear_no_arcs.png','ear.png',(25,25,462,462),(512,512))
cut('icon_previews/ceramic_02_laughter.png','laugh.png',(20,20,472,472),(512,512))
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
f=ImageFont.truetype('fonts/Cairo-Variable.ttf',140);f.set_variation_by_name('Black')
for name,text,color in [('sound','الصوت',(250,250,246,255)),('difference','بيفــــــرق',(31,210,207,255)),('moment','في كل لحظة',(250,250,246,255)),('smile','من ضحكة',(250,250,246,255)),('love','بتحــــــبها',(31,210,207,255))]:
 text=get_display(r.reshape(text));box=f.getbbox(text);im=Image.new('RGBA',(box[2]-box[0]+24,box[3]-box[1]+24));ImageDraw.Draw(im).text((12-box[0],12-box[1]),text,font=f,fill=color);im.save(out/(name+'.png'))
