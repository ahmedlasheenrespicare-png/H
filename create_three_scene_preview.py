"""Join opening, laughter, and reassurance previews with continuous narration."""
import subprocess,imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
filters='''[0:v]trim=duration=3,setpts=PTS-STARTPTS[v0];[1:v]trim=duration=2.45,setpts=PTS-STARTPTS[v1];[2:v]trim=duration=2.75,setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v];[0:a]atrim=duration=3,asetpts=PTS-STARTPTS[a0];[3:a]atrim=start=3:duration=5.2,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'''
subprocess.run([ff,'-y','-loglevel','error','-i','scene1_timing_camera_sequence.mp4','-i','scene2_laughter_motion_preview.mp4','-i','scene3_reassurance_motion_preview.mp4','-i','sound_journey_cartoon.mp4','-filter_complex',filters,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-threads','3','-c:a','aac','-b:a','160k','-movflags','+faststart','three_scene_preview.mp4'],check=True)
