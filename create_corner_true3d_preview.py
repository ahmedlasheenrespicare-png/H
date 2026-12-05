"""Software-rendered 3D room: mesh walls, relief panels, floor, camera and flat image cutouts.
Run create_corner_3d_assets.py first. Camera projection is perspective, not a 2D transition.
"""
import math, subprocess
import cv2,numpy as np,imageio_ffmpeg
from pathlib import Path
W,H,FPS=360,640,15; ff=imageio_ffmpeg.get_ffmpeg_exe();root=Path('assets/corner_3d')
textures={name:cv2.imread(str(root/(name+'.png')),cv2.IMREAD_UNCHANGED) for name in ['person1','person2','ear','laugh','sound','difference','moment','smile','love']}
assert all(x is not None for x in textures.values())
objects=[]
def quad(name,verts,color=None,img=None,start=0,end=0):objects.append(dict(name=name,verts=np.array(verts,float),color=color,img=img,start=start,end=end))
def back(x1,x2,z1,z2,y,color=None,img=None,**kw):quad('back',[(x1,y,z2),(x2,y,z2),(x2,y,z1),(x1,y,z1)],color,img,**kw)
def left(y1,y2,z1,z2,x,color=None,img=None,**kw):quad('left',[(x,y1,z2),(x,y2,z2),(x,y2,z1),(x,y1,z1)],color,img,**kw)
quad('floor',[(-4,-4,0),(4,-4,0),(4,3,0),(-4,3,0)],(35,47,43))
back(-4,4,0,5,3,(28,41,39));left(-4,3,0,5,-4,(28,41,39))
for x in np.arange(-4,4,1.33):
 for z in np.arange(0,5,1.25):back(x+.025,x+1.30,z+.025,z+1.22,2.96,(70+int(z*2),56+int(z*2),30+int(z*2)))
for y in np.arange(-4,3,1.4):
 for z in np.arange(0,5,1.25):left(y+.025,y+1.37,z+.025,z+1.22,-3.96,(70+int(z*2),56+int(z*2),30+int(z*2)))
for x in [-3.98,-1.32,1.34,3.98]:back(x-.014,x+.014,.12,4.9,2.90,(140,220,55))
for y in [-3.98,-1.18,1.62]:left(y-.014,y+.014,.12,4.9,-3.90,(140,220,55))
def sprite(wall,name,h,z,width,depth,start=0,end=0):
 im=textures[name];height=width*im.shape[0]/im.shape[1]
 if wall=='back':back(h-width/2,h+width/2,z-height/2,z+height/2,3-depth,img=im,start=start,end=end)
 else:left(h-width/2,h+width/2,z-height/2,z+height/2,-4+depth,img=im,start=start,end=end)
sprite('back','sound',0,3.72,1.15,.24,.4,.8);sprite('back','difference',0,3.03,2.5,.24,1.0,1.5);sprite('back','moment',0,2.4,1.35,.24,1.5,1.9)
sprite('back','person1',-.9,1.15,.8,.60);sprite('back','ear',.85,1.45,.54,.5,1.2,1.6)
sprite('left','person2',-.15,1.12,.8,.6);sprite('left','laugh',-1.38,1.5,1.05,.5,2.6,3.25)
sprite('left','smile',-.75,3.75,1.85,.24,2.6,3.25);sprite('left','love',-.75,3.03,2.3,.24,3.2,3.8)
def ease(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def clipped(vertices,cam,forward,right):
 # Clip physical polygons to the near plane before perspective projection.
 points=[]
 for p,uv in vertices:
  d=p-cam;points.append((np.array([d@right,d@forward,d[2]],float),np.array(uv,float)))
 result=[]
 for i,(p,uv) in enumerate(points):
  q,v=points[(i+1)%len(points)]; a=p[1]>=.12;b=q[1]>=.12
  if a:result.append((p,uv))
  if a!=b:
   t=(.12-p[1])/(q[1]-p[1]);result.append((p+t*(q-p),uv+t*(v-uv)))
 return result
def render(t):
 turn=ease((t-2.6)/1.0);angle=math.pi/2*turn;forward=np.array([-math.sin(angle),math.cos(angle),0]);right=np.array([math.cos(angle),math.sin(angle),0]);cam=np.array([-.25*turn,-.8,2.3]);f=H/(2*math.tan(math.radians(38)))
 out=np.zeros((H,W,3),np.uint8);out[:]=(21,33,31);draw=[]
 zbuffer=np.full((H,W),1e9,np.float32)
 gx=(np.arange(W,dtype=np.float32)[None,:]-W/2)/f; gz=(H/2-np.arange(H,dtype=np.float32)[:,None])/f
 for ob in objects:
  factor=ease((t-ob['start'])/max(.001,ob['end']-ob['start'])) if ob['end'] else 1
  if factor<.01:continue
  verts=ob['verts'].copy()
  if ob['img'] is textures['person1'] or ob['img'] is textures['person2'] or ob['img'] is textures['laugh']:
   verts[:,2]+=.025*math.sin(t*2)
  if ob['img'] is not None and ob['end']:
   center=np.mean(verts,axis=0);verts=center+(verts-center)*(.8+.2*factor)
  pts=clipped(list(zip(verts,[(0,0),(1,0),(1,1),(0,1)])),cam,forward,right)
  if len(pts)<3:continue
  xy=np.array([[W/2+f*p[0]/p[1],H/2-f*p[2]/p[1]] for p,uv in pts],np.float32)
  if xy[:,0].max()<0 or xy[:,0].min()>W or xy[:,1].max()<0 or xy[:,1].min()>H:continue
  draw.append((float(np.mean([p[1] for p,uv in pts])),ob,pts,xy,factor))
 for _,ob,pts,xy,factor in sorted(draw,key=lambda x:-x[0]):
  poly=np.clip(xy,-5000,5000).astype(np.int32)
  mask=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(mask,poly,255,cv2.LINE_AA)
  p0,p1,p2=[item[0] for item in pts[:3]]; normal=np.cross(p1-p0,p2-p0);denom=normal[0]*gx+normal[1]+normal[2]*gz
  with np.errstate(divide='ignore',invalid='ignore'):depth=(normal@p0)/denom
  visible=(mask>0)&(depth>.11)&(depth<zbuffer)
  if ob['img'] is None:
   out[visible]=ob['color'];zbuffer[visible]=depth[visible];continue
  im=ob['img'];src=np.array([[uv[0]*(im.shape[1]-1),uv[1]*(im.shape[0]-1)] for p,uv in pts],np.float32)
  if len(pts)<4:continue
  matrix,_=cv2.findHomography(src,xy,0)
  if matrix is None:continue
  rect=cv2.warpPerspective(im,matrix,(W,H),flags=cv2.INTER_LINEAR)
  a=(rect[:,:,3].astype(np.float32)/255)*(mask/255)*factor*visible
  out[:]=np.clip(out*(1-a[:,:,None])+rect[:,:,:3]*a[:,:,None],0,255).astype('uint8')
  update=visible & (a>.1);zbuffer[update]=depth[update]
 return out
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:
  cv2.imwrite('/tmp/true3d_test.jpg',render(float(sys.argv[1])))
 else:
  filt='[1:a]atrim=duration=3,asetpts=PTS-STARTPTS[a];[2:a]atrim=start=3:duration=2.8,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]'
  p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i','scene1_timing_camera_sequence.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filt,'-map','0:v','-map','[out]','-t','5.8','-vf','scale=720:1280:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','corner_true3d_preview.mp4'],stdin=subprocess.PIPE)
  try:
   for n in range(round(5.8*FPS)):p.stdin.write(render(n/FPS).tobytes())
  finally:p.stdin.close()
  if p.wait():raise RuntimeError('encoder failed')
