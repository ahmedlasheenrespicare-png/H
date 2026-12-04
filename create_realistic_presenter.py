import os,re,subprocess
import cv2, numpy as np
from PIL import Image
import imageio_ffmpeg

files=['ceramic_01_sound.png','ceramic_02_laughter.png','ceramic_03_reassurance.png','ceramic_04_detail.png','ceramic_hearing_preview.png','ceramic_06_service.png','ceramic_07_connection.png']
os.makedirs('/tmp/presenter_icons',exist_ok=True)
for i,f in enumerate(files):
 img=cv2.imread('icon_previews/'+f); h,w=img.shape[:2]
 img=cv2.resize(img,(512,512)); mask=np.zeros((512,512),np.uint8)
 cv2.grabCut(img,mask,(24,24,464,464),None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8')
 a=cv2.GaussianBlur(a,(3,3),0); rgba=cv2.cvtColor(img,cv2.COLOR_BGR2BGRA);rgba[:,:,3]=a
 pts=cv2.findNonZero(a); x,y,w,h=cv2.boundingRect(pts); crop=rgba[y:y+h,x:x+w]; scale=190/max(w,h); crop=cv2.resize(crop,(int(w*scale),int(h*scale)),interpolation=cv2.INTER_AREA)
 cv2.imwrite(f'/tmp/presenter_icons/{i}.png',crop)

def times(s):
 h,m,sec=s.split(':'); n=(int(h)*3600+int(m)*60+float(sec))*1.828
 return f'{int(n//3600)}:{int(n%3600//60):02d}:{n%60:05.2f}'
s=open('speaker_user_script.ass').read()
s=re.sub(r'(?<=,)(\d+:\d\d:\d\d\.\d\d)(?=,)',lambda m:times(m.group()),s)
open('/tmp/presenter_captions.ass','w').write(s)
ff=imageio_ffmpeg.get_ffmpeg_exe();audio='/tmp/arena-coding-uploads/mDDVycR652OlYc0djh5qkf-TZx9PVMw_forhQdkKogI.mp3.txt'
cmd=[ff,'-y','-loglevel','error','-loop','1','-framerate','24','-i','realistic_presenter_preview.png','-i',audio,'-loop','1','-i','deliverables/logo_clean_transparent.png']
for i in range(7):cmd+=['-loop','1','-i',f'/tmp/presenter_icons/{i}.png']
filters=['[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,zoompan=z=\'1+0.025*on/438\':x=\'iw/2-iw/zoom/2\':y=\'ih/2-ih/zoom/2\':d=1:s=1920x1080:fps=24,setsar=1[bg]', '[2:v]scale=230:-1[logo]', '[bg][logo]overlay=1640:50:shortest=1[v0]']
scenes=[(0,2),(2,2.98),(2.98,4),(4,5),(5,6.12),(6.12,8),(8,10)]
for i,(start,end) in enumerate(scenes):
 start*=1.828;end*=1.828
 # Float in from the right into a clear space below the captions.
 x=f"1700+220*max(0,1-(t-{start:.3f})/0.35)+220*max(0,1-({end:.3f}-t)/0.25)"
 filters.append(f"[v{i}][{i+3}:v]overlay=x='{x}':y=790:enable='between(t,{start:.3f},{end:.3f})':shortest=1[v{i+1}]")
filters.append("[v7]ass=filename=/tmp/presenter_captions.ass:fontsdir=fonts,format=yuv420p[v]")
cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map','1:a','-t','18.28','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','160k','-movflags','+faststart','realistic_presenter_video.mp4']
subprocess.run(cmd,check=True)
