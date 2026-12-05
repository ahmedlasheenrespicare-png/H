import cv2,numpy as np
cap=cv2.VideoCapture('scene1_refined_opening.mp4');cap.set(cv2.CAP_PROP_POS_MSEC,2300);ok,frame=cap.read();assert ok
frame=cv2.resize(frame,(720,1280),interpolation=cv2.INTER_AREA);H,W=frame.shape[:2]
# Confine each mask to the lettering, preserving the existing exact Arabic glyphs.
def mask_for(rect,cyan=False):
 x0,y0,x1,y1=rect; b,g,r=cv2.split(frame[y0:y1,x0:x1]); v=np.maximum(np.maximum(b,g),r).astype(np.float32)
 if cyan: alpha=np.clip((v-55)/110,0,1)*((g.astype(int)>r.astype(int)*1.35)&(b.astype(int)>r.astype(int)*1.25))
 else: alpha=np.clip((v-65)/130,0,1)*((np.minimum(np.minimum(b,g),r)>65))
 result=np.zeros((H,W),np.float32);result[y0:y1,x0:x1]=alpha;return result
white=mask_for((350,440,565,515))+mask_for((115,640,415,715))
cyan=mask_for((30,515,690,635),True)
mask=np.clip(white+cyan,0,1)
bg=cv2.inpaint(frame,(cv2.dilate((mask>.06).astype('uint8'),np.ones((3,3),np.uint8))*255),5,cv2.INPAINT_TELEA).astype('float32')
def shift(a,dx,dy):return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
def blend(color,a):
 global bg
 a=np.clip(a,0,1)[:,:,None];bg=bg*(1-a)+np.asarray(color,dtype=np.float32)*a
# Diffused contact shadow, then shallow extruded layers. BGR colours.
shadow=cv2.GaussianBlur(shift(mask,6,9),(0,0),5)*.50;blend((0,0,0),shadow)
for dx,dy in [(6,9),(5,8),(4,7),(3,6),(2,5)]:
 blend((82,91,91),shift(white,dx,dy)*.9);blend((68,107,4),shift(cyan,dx,dy)*.98)
# Restore pixel-perfect original lettering over the depth.
a=mask[:,:,None];bg=bg*(1-a)+frame.astype('float32')*a
cv2.imwrite('scene1_typography_depth_preview.png',np.clip(bg,0,255).astype('uint8'))
