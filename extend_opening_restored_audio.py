"""Hold the last service frame until the existing recording finishes."""
import subprocess,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
filters=('[0:v]tpad=stop_mode=clone:stop_duration=1,format=yuv420p[v];'
         '[0:a]atrim=duration=10.4,asetpts=PTS-STARTPTS[a0];'
         '[1:a]atrim=start=10.4,asetpts=PTS-STARTPTS[a1];'
         '[a0][a1]concat=n=2:v=0:a=1[a]')
subprocess.run([ff,'-y','-loglevel','error','-i','six_scene_opening_restored_short.mp4','-i','sound_journey_cartoon.mp4',
 '-filter_complex',filters,'-map','[v]','-map','[a]','-t','18.292','-c:v','libx264','-preset','veryfast','-crf','19',
 '-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','six_scene_opening_restored.mp4'],check=True)
