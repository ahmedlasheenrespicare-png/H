"""Timed text preview on the user-supplied portrait video; original audio is copied.
The six groups and boundaries come directly from the user's transcript.
Set PRESENTER_VIDEO if the upload path is different.
"""
import os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
src=os.environ.get('PRESENTER_VIDEO','/tmp/arena-coding-uploads/a_عايزه_يقول_النص_كله_.mov.txt');out='portrait_presenter_timed_text.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe();fontfile='fonts/Cairo-Variable.ttf'
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
# Keep each subtitle group intact: the timing inside a group was not supplied.
items=[(.020,.640,'الصوت بيفرق في',(252,250,244,255)),(.640,1.680,'كل لحظة من ضحكة',(250,250,247,255)),(1.680,2.450,'بتحبها لكلمة',(39,213,204,255)),(2.450,2.910,'تطمنك',(39,213,204,255)),(2.910,3.820,'كل تفصيلة تستاهل',(250,250,247,255)),(3.820,4.180,'تسمعها',(39,213,204,255))]
with tempfile.TemporaryDirectory(prefix='timed_portrait_') as td:
 paths=[]
 for i,(_,_,text,colour) in enumerate(items):
  visual=get_display(r.reshape(text));size=118
  while True:
   font=ImageFont.truetype(fontfile,size);font.set_variation_by_name('Black');bounds=font.getbbox(visual,stroke_width=2)
   if bounds[2]-bounds[0]<=1240 or size<=50:break
   size-=3
  width=bounds[2]-bounds[0];height=bounds[3]-bounds[1];layer=Image.new('RGBA',(1360,250));shadow=Image.new('RGBA',layer.size);d=ImageDraw.Draw(shadow);pos=((1360-width)//2-bounds[0],(250-height)//2-bounds[1]);d.text((pos[0]+4,pos[1]+7),visual,font=font,fill=(0,0,0,210),stroke_width=5,stroke_fill=(0,0,0,170));shadow=shadow.filter(ImageFilter.GaussianBlur(9));layer=Image.alpha_composite(layer,shadow);ImageDraw.Draw(layer).text(pos,visual,font=font,fill=colour,stroke_width=2,stroke_fill=(8,25,23,175));p=os.path.join(td,f'text{i}.png');layer.save(p);paths.append(p)
 logo=Image.open('deliverables/logo_clean_transparent.png').convert('RGBA');logo=logo.crop(logo.getchannel('A').getbbox());logo.thumbnail((160,175),Image.Resampling.LANCZOS);lp=os.path.join(td,'logo.png');logo.save(lp)
 command=[ff,'-y','-loglevel','error','-i',src]
 for p in paths+[lp]:command+=['-loop','1','-framerate','24','-i',p]
 chains=[];base='0:v'
 for i,(start,end,_,_) in enumerate(items):
  length=end-start;fade=min(.07,length/4);chains.append(f'[{i+1}:v]format=rgba,fade=t=in:st={start}:d={fade}:alpha=1,fade=t=out:st={end-fade}:d={fade}:alpha=1[t{i}]')
  # Pop upward as the words fade in, without distorting the letter shapes.
  y=f'2110+28*max(0,1-(t-{start})/0.14)';chains.append(f'[{base}][t{i}]overlay=x=(W-w)/2:y=\'{y}\':enable=\'between(t,{start},{end})\':eof_action=repeat[v{i}]');base=f'v{i}'
 chains.append(f'[{base}][7:v]overlay=x=W-w-65:y=75:eof_action=repeat[vout]')
 command+=['-filter_complex',';'.join(chains),'-map','[vout]','-map','0:a?','-map_metadata','0','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-fps_mode','passthrough','-c:a','copy','-movflags','+faststart','-shortest',out]
 subprocess.run(command,check=True)
