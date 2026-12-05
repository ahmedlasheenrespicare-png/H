"""Join approved six-scene previews without moving the room or restarting the narration."""
import os,subprocess,tempfile
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
sources=['four_scene_opening_restored.mp4','scene5_brand_clean_preview.mp4','scene6_service_preview.mp4']
with tempfile.TemporaryDirectory(prefix='selatone_six_') as td:
 paths=[]
 for i,src in enumerate(sources):
  path=os.path.join(td,f'scene{i}.mp4');paths.append(path)
  subprocess.run([ff,'-y','-loglevel','error','-threads','2','-i',src,'-an','-vf','scale=720:1280:flags=lanczos,fps=30,setsar=1','-c:v','libx264','-preset','ultrafast','-crf','16','-pix_fmt','yuv420p',path],check=True)
 # Crossfades happen over the fixed background; no camera motion or decorative borders.
 filters=(' [0:v]settb=AVTB,setpts=PTS-STARTPTS[v0];'
          '[1:v]settb=AVTB,setpts=PTS-STARTPTS[v1];'
          '[2:v]settb=AVTB,setpts=PTS-STARTPTS[v2];'
          '[v0][v1]xfade=transition=fade:duration=0.4:offset=10.0[v01];'
          '[v01][v2]xfade=transition=fade:duration=0.35:offset=14.15,scale=1080:1920:flags=lanczos,format=yuv420p[v];'
          '[3:a]atrim=duration=10.4,asetpts=PTS-STARTPTS[a0];'
          '[4:a]atrim=start=10.4,asetpts=PTS-STARTPTS[a1];'
          '[a0][a1]concat=n=2:v=0:a=1,apad[a]')
 subprocess.run([ff,'-y','-loglevel','error','-filter_complex_threads','2',
  '-i',paths[0],'-i',paths[1],'-i',paths[2],'-i',sources[0],'-i','sound_journey_cartoon.mp4',
  '-filter_complex',filters,'-map','[v]','-map','[a]','-t','17.65',
  '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','six_scene_opening_restored_short.mp4'],check=True)
