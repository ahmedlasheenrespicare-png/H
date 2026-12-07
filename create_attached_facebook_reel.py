"""Convert the supplied landscape video into a 9:16 Facebook reel without cropping its content."""
import subprocess,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff,'-y','-v','error','-i','assets/user_video/selatone_facebook_source.mp4','-filter_complex','[0:v]split=2[back][main];[back]scale=540:960:force_original_aspect_ratio=increase:flags=lanczos,crop=540:960,boxblur=24:3,eq=brightness=-0.06:saturation=0.75,scale=1080:1920:flags=bilinear[bg];[main]scale=1080:608:flags=lanczos,setsar=1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p[out]','-map','[out]','-map','0:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-r','30','-c:a','copy','-movflags','+faststart','selatone_attached_facebook_reel.mp4'],check=True)
