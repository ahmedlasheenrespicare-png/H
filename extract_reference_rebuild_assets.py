"""Extract still image elements from the user-provided, flattened reference.
Only used as source assets in the independently reanimated reconstruction.
"""
import os,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw
src='reference_exact_copy.mp4';out='assets/reference_rebuild';os.makedirs(out,exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
def shot(t):
 with tempfile.NamedTemporaryFile(suffix='.png') as p:
  subprocess.run([ff,'-y','-loglevel','error','-ss',str(t),'-i',src,'-frames:v','1',p.name],check=True);return Image.open(p.name).convert('RGBA')
# The exact reference logo is isolated by saturation from its white background.
logo=np.array(shot(4.4).crop((450,195,580,375)));mx=logo[:,:,:3].max(2).astype('int16');mn=logo[:,:,:3].min(2).astype('int16');logo[:,:,3]=np.uint8(np.clip((mx-mn-15)*4,0,255));Image.fromarray(logo).save(out+'/logo.png')
shot(9.6).crop((427,202,598,376)).save(out+'/app_icon.png')
scene=shot(10.4)
for name,coords in {'food':(454,28,577,153),'pharmacy':(285,109,412,235),'vegetables':(625,110,753,237),'cards':(287,306,418,432),'restaurants':(614,306,746,432),'stores':(453,401,585,526)}.items():
 im=scene.crop(coords);mask=Image.new('L',im.size);ImageDraw.Draw(mask).rounded_rectangle((2,2,im.width-3,im.height-3),radius=24,fill=255);im.putalpha(mask);im.save(out+'/'+name+'.png')
# Preserve the phone screen image, with the red reference background cut away.
frame=np.array(shot(8.8));h,w=frame.shape[:2];mask=np.zeros((h,w),np.uint8);poly=np.array([(665,97),(795,96),(811,113),(813,139),(770,460),(755,484),(620,482),(600,469),(603,440),(651,119)],np.int32);cv2.fillPoly(mask,[poly],255,lineType=cv2.LINE_AA);red=((frame[:,:,0]>190)&(frame[:,:,1]<65)&(frame[:,:,2]<65));mask[red]=0;frame[:,:,3]=mask;Image.fromarray(frame[90:490,590:820]).save(out+'/phone.png')
# Extract the stylized white phrase from the supplied reference, preserving its calligraphic shape.
a=np.array(shot(8.8).crop((96,211,587,369)));v=a[:,:,:3].min(2).astype('float32');a[:,:,3]=np.uint8(np.clip((v-125)*2.0,0,255));a[:,:,:3]=255;Image.fromarray(a).save(out+'/phrase_white.png')
# The reference's public-facing avatar is shown only as part of its own recreated outro.
im=shot(17.0).crop((462,62,563,164));m=Image.new('L',im.size);ImageDraw.Draw(m).ellipse((0,0,im.width-1,im.height-1),fill=255);im.putalpha(m);im.save(out+'/outro_avatar.png')
