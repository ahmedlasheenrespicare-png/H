"""Add the approved reference-inspired contact strip to every frame.
Run create_contact_ready_scene2.py, create_contact_ready_services.py and
create_contact_reference_style_preview.py first to prepare temporary video and assets.
The glass uses a blur of the current frame; the original audio stream is copied.
"""
import os,tempfile,subprocess
import cv2,numpy as np,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe();source='/tmp/contact_services.mp4';original='presenter_full_logo_only.mp4';out='presenter_all_scenes_contact.mp4';cap=cv2.VideoCapture(source);W=int(cap.get(3));H=int(cap.get(4));fps=cap.get(cv2.CAP_PROP_FPS);count=int(cap.get(7));assert (W,H)==(1280,720) and count
mask=cv2.imread('assets/contact_strip_mask.png',cv2.IMREAD_GRAYSCALE);art=cv2.imread('assets/contact_strip_foreground.png',cv2.IMREAD_UNCHANGED);assert mask is not None and art is not None and art.shape[2]==4
# Confine filtering to a padded lower band, preserving the moving backdrop under the glass.
y0=510;alpha=(mask[y0:].astype('float32')/255)[:,:,None];overlay=art[y0:,:,:3].astype('float32');oa=art[y0:,:,3].astype('float32')[:,:,None]/255
with tempfile.TemporaryDirectory(prefix='contact_all_') as td:
 silent=os.path.join(td,'silent.mp4');p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
 try:
  for i in range(count):
   ok,frame=cap.read()
   if not ok:raise RuntimeError(f'Missing frame {i}')
   region=frame[y0:].astype('float32');blur=cv2.GaussianBlur(region,(0,0),22);glass=blur*.75+np.array([122,125,42],dtype='float32')*.25
   region=region*(1-alpha)+glass*alpha;region=region*(1-oa)+overlay*oa
   frame[y0:]=np.uint8(np.clip(region,0,255));p.stdin.write(frame.tobytes())
 finally:p.stdin.close();cap.release()
 if p.wait():raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',silent,'-i',original,'-map','0:v:0','-map','1:a?','-c:v','copy','-c:a','copy','-movflags','+faststart',out],check=True)
