"""Add only the approved logo to the full original video; preserve dimensions, timing and audio.
Provide the source as PRESENTER_VIDEO if re-rendering outside the original upload session.
"""
import os,subprocess,tempfile
from PIL import Image
import imageio_ffmpeg
source=os.environ.get('PRESENTER_VIDEO','/tmp/arena-coding-uploads/b_عايزك_تعمل_شخصيه_كرت.mp4.txt')
logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');box=logo.getchannel('A').getbbox();logo=logo.crop(box);logo.thumbnail((105,130),Image.Resampling.LANCZOS)
with tempfile.TemporaryDirectory(prefix='selatone_logo_') as td:
 asset=os.path.join(td,'logo.png');logo.save(asset)
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-i',source,'-i',asset,
  '-filter_complex','[0:v:0][1:v:0]overlay=x=W-w-24:y=20:eof_action=repeat:format=auto[v]',
  '-map','[v]','-map','0:a?','-map_metadata','0','-c:v','libx264','-preset','medium','-crf','18',
  '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','presenter_full_logo_only.mp4'],check=True)
