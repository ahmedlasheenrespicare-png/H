"""Create a vertical motion-graphics reel with the supplied audio."""
import os, re, subprocess
import cv2, numpy as np
import imageio_ffmpeg
files=['ceramic_01_sound.png','ceramic_02_laughter.png','ceramic_03_reassurance.png','ceramic_04_detail.png','ceramic_hearing_preview.png','ceramic_06_service.png','ceramic_07_connection.png']
os.makedirs('/tmp/reel_icons',exist_ok=True)
for i,f in enumerate(files):
 img=cv2.resize(cv2.imread('icon_previews/'+f),(512,512)); mask=np.zeros((512,512),np.uint8)
 cv2.grabCut(img,mask,(24,24,464,464),None,None,5,cv2.GC_INIT_WITH_RECT)
 a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8');a=cv2.GaussianBlur(a,(3,3),0)
 rgba=cv2.cvtColor(img,cv2.COLOR_BGR2BGRA);rgba[:,:,3]=a
 x,y,w,h=cv2.boundingRect(cv2.findNonZero(a)); crop=rgba[y:y+h,x:x+w];scale=300/max(w,h)
 cv2.imwrite(f'/tmp/reel_icons/{i}.png',cv2.resize(crop,(int(w*scale),int(h*scale)),interpolation=cv2.INTER_AREA))
# Retain the existing approximate word timing, scaled to the new recording.
def time(s):
 h,m,sec=s.split(':'); n=(int(h)*3600+int(m)*60+float(sec))*1.828
 return f'{int(n//3600)}:{int(n%3600//60):02d}:{n%60:05.2f}'
s=open('speaker_user_script.ass').read();s=re.sub(r'(?<=,)(\d+:\d\d:\d\d\.\d\d)(?=,)',lambda m:time(m.group()),s)
s=s.replace('PlayResX: 1920','PlayResX: 1080').replace('PlayResY: 1080','PlayResY: 1920')
s=s.replace('Style: Small,Amiri,145','Style: Small,Amiri,150').replace('Style: Key,Amiri,220','Style: Key,Amiri,260').replace('Style: End,Amiri,128','Style: End,Amiri,145')
for y in (350,370):s=s.replace(f'\\pos(1450,{y})',r'\move(660,710,540,710,0,300)')
for y in (500,510):s=s.replace(f'\\pos(1450,{y})',r'\move(650,900,540,900,0,300)\fscx85\fscy85\t(0,300,\fscx100\fscy100)')
for y in (650,660):s=s.replace(f'\\pos(1450,{y})',r'\move(650,1080,540,1080,0,300)')
open('/tmp/reel_captions.ass','w').write(s)
ff=imageio_ffmpeg.get_ffmpeg_exe(); audio='/tmp/arena-coding-uploads/mDDVycR652OlYc0djh5qkf-TZx9PVMw_forhQdkKogI.mp3.txt'
cmd=[ff,'-y','-loglevel','error','-loop','1','-framerate','24','-i','reel_background.png','-i',audio,'-loop','1','-i','deliverables/logo_clean_transparent.png']
for i in range(7):cmd+=['-loop','1','-i',f'/tmp/reel_icons/{i}.png']
filters=["[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='1+0.04*on/438':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=24,setsar=1[bg]",'[2:v]scale=190:-1[logo]','[bg][logo]overlay=445:120:shortest=1[v0]']
for i,(start,end) in enumerate([(0,2),(2,2.98),(2.98,4),(4,5),(5,6.12),(6.12,8),(8,10)]):
 start*=1.828;end*=1.828
 x=f"(W-w)/2+400*max(0,1-(t-{start:.3f})/0.4)+400*max(0,1-({end:.3f}-t)/0.3)"
 filters.append(f"[v{i}][{i+3}:v]overlay=x='{x}':y=1320+6*sin(t*2):enable='between(t,{start:.3f},{end:.3f})':shortest=1[v{i+1}]")
filters.append('[v7]ass=filename=/tmp/reel_captions.ass:fontsdir=fonts,format=yuv420p[v]')
cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map','1:a','-t','18.28','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','160k','-movflags','+faststart','selatone_motion_reel.mp4']
subprocess.run(cmd,check=True)
