"""Extract the card silhouette from the selected generated mockup (transparent PNG)."""
import cv2,numpy as np
im=cv2.imread('glass_card_alternative.png'); assert im is not None and im.shape[:2]==(720,1280)
# Hand-traced cubic boundary on the inside of the golden outline.
segments=[((298,211),(308,145),(365,119),(435,125)),((435,125),(510,126),(573,140),(641,139)),((641,139),(742,139),(811,102),(878,98)),((878,98),(954,94),(1003,152),(1000,218)),((1000,218),(998,278),(974,319),(989,377)),((989,377),(1000,416),(1001,451),(993,481)),((993,481),(977,550),(915,581),(852,583)),((852,583),(775,585),(711,554),(640,548)),((640,548),(563,544),(507,580),(441,584)),((441,584),(366,585),(306,561),(293,509)),((293,509),(278,460),(302,405),(303,358)),((303,358),(304,306),(292,258),(298,211))]
pts=[]
for p0,p1,p2,p3 in segments:
 for t in np.linspace(0,1,50):
  p=(1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3);pts.append(p)
mask=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(mask,[np.int32(pts)],255,lineType=cv2.LINE_AA);mask=cv2.GaussianBlur(mask,(3,3),.6)
rgba=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);rgba[:,:,3]=mask;cv2.imwrite('assets/glass_card_alternative_cutout.png',rgba[92:590,286:1007])
