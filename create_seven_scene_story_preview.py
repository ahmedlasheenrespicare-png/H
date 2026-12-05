"""Seven-scene fixed-room assembly; continuous original narration and unobtrusive transitions."""
import os,subprocess,tempfile,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
sources=['four_scene_pulse_lighting.mp4','scene5_brand_clean_preview.mp4','scene6_service_brisk_preview.mp4','scene7_closing_preview.mp4']
with tempfile.TemporaryDirectory(prefix='selatone_story_') as td:
 files=[]
 for i,source in enumerate(sources):
  path=os.path.join(td,f'scene{i}.mp4');files.append(path)
  subprocess.run([ff,'-y','-loglevel','error','-threads','2','-i',source,'-an','-vf','scale=720:1280:flags=lanczos,fps=30,setsar=1','-c:v','libx264','-preset','ultrafast','-crf','16','-pix_fmt','yuv420p',path],check=True)
 # A slight service-scene speed adjustment leaves time for the closing line.
 graph=('[0:v]settb=AVTB,setpts=PTS-STARTPTS[v0];'
        '[1:v]settb=AVTB,setpts=PTS-STARTPTS[v1];'
        '[2:v]settb=AVTB,setpts=0.8*(PTS-STARTPTS),fps=30,settb=AVTB[v2];'
        '[3:v]settb=AVTB,setpts=PTS-STARTPTS[v3];'
        '[v0][v1]xfade=transition=fade:duration=0.4:offset=10.0[v01];'
        '[v01][v2]xfade=transition=fade:duration=0.35:offset=14.15[v02];'
        '[v02][v3]xfade=transition=fade:duration=0.4:offset=15.85,scale=1080:1920:flags=lanczos,format=yuv420p[v]')
 subprocess.run([ff,'-y','-loglevel','error','-filter_complex_threads','2','-i',files[0],'-i',files[1],'-i',files[2],'-i',files[3],'-i','six_scene_opening_restored.mp4',
 '-filter_complex',graph,'-map','[v]','-map','4:a:0','-t','18.292','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','seven_scene_story_preview.mp4'],check=True)
