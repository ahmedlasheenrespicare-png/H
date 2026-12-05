"""Extract the moving case from the user's attached clip with approximate GrabCut masks.
Use CASE_VIDEO to point to the original MP4 when re-running.
"""
import os,cv2,numpy as np
from PIL import Image
source=os.environ.get('CASE_VIDEO','/tmp/arena-coding-uploads/a_عايزك_تعمل_شخصيه_كرت.mp4.txt');cap=cv2.VideoCapture(source);assert cap.isOpened();cap.set(cv2.CAP_PROP_POS_FRAMES,36);frames=[]
# The reference is a roughly stationary case in this 1.5–2.8-second shot.
for n in range(32):
 ok,im=cap.read()
 if not ok:raise RuntimeError('Reference ended early')
 m=np.zeros(im.shape[:2],np.uint8);pts=np.array([(66,337),(71,296),(91,266),(121,251),(177,247),(335,247),(374,255),(397,280),(410,332),(410,380),(429,388),(446,405),(446,450),(435,477),(402,493),(147,499),(110,487),(97,460),(95,413),(84,391),(72,378)],np.int32)
 cv2.fillPoly(m,[pts],cv2.GC_PR_FGD);cv2.ellipse(m,(230,325),(110,60),0,0,360,cv2.GC_FGD,-1);cv2.rectangle(m,(135,414),(398,465),cv2.GC_FGD,-1)
 bg=np.zeros((1,65),np.float64);fg=bg.copy();cv2.grabCut(im,m,None,bg,fg,2,cv2.GC_INIT_WITH_MASK)
 alpha=np.where((m==1)|(m==3),255,0).astype('uint8');alpha=cv2.GaussianBlur(alpha,(3,3),.65)
 rgba=cv2.cvtColor(im,cv2.COLOR_BGR2RGBA);rgba[:,:,3]=alpha;frames.append(Image.fromarray(rgba[238:505,60:455]))
cap.release();frames[0].save('assets/user_hearing_case_animation.webp',save_all=True,append_images=frames[1:],duration=42,loop=0,lossless=True,method=4)
