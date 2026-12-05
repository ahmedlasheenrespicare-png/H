"""Measure reference background and central foreground bounds at each 30 fps frame.
This is pixel tracking of a flattened video, not recovery of original project keyframes.
"""
import os,json,subprocess
import numpy as np,cv2,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();p=subprocess.Popen([ff,'-v','error','-i','reference_exact_copy.mp4','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=subprocess.PIPE);tracks=[]
try:
 for n in range(549):
  buf=p.stdout.read(1024*576*3)
  if len(buf)!=1024*576*3:break
  im=np.frombuffer(buf,np.uint8).reshape(576,1024,3);roi=im[190:400,180:850];corners=np.concatenate((im[0:40,0:180].reshape(-1,3),im[0:40,844:1024].reshape(-1,3)));b,g,r=[corners[:,i].astype('int16') for i in range(3)];red=np.mean((r>150)&(r>g+65)&(r>b+45))>.50;dark=np.mean(np.max(corners,axis=1)<80)>.55
  b,g,r=[roi[:,:,i].astype('int16') for i in range(3)]
  if red:mask=(r>185)&(g>185)&(b>185)
  elif dark:mask=np.zeros(roi.shape[:2],bool)
  else:mask=((np.maximum(np.maximum(r,g),b)<155)|((r>155)&(r>g+65)&(r>b+45)&(g<150)))
  count,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype('uint8'),8);pieces=stats[1:];pieces=pieces[pieces[:,cv2.CC_STAT_AREA]>=10]
  if len(pieces):
   x=int(pieces[:,0].min()+180);y=int(pieces[:,1].min()+190);x2=int((pieces[:,0]+pieces[:,2]).max()+180);y2=int((pieces[:,1]+pieces[:,3]).max()+190);box=[x,y,x2,y2]
  else:box=None
  phone=None
  if 6.7<=n/30<9.15:
   sub=im[70:480,350:920];darkpix=(np.max(sub,axis=2)<115).astype('uint8');count,lab,st,_=cv2.connectedComponentsWithStats(darkpix,8)
   if count>1:
    row=st[1:][np.argmax(st[1:,4])]
    if row[4]>120:phone=[int(row[0]+350),int(row[1]+70),int(row[0]+row[2]+350),int(row[1]+row[3]+70)]
  tracks.append({'red':bool(red),'dark':bool(dark),'box':box,'phone':phone})
finally:p.stdout.close();p.wait()
os.makedirs('assets/reference_rebuild',exist_ok=True)
with open('assets/reference_rebuild/frame_motion.json','w') as f:json.dump({'fps':30,'source':'reference_exact_copy.mp4','frames':tracks},f,separators=(',',':'))
print('tracked',len(tracks),'frames')
