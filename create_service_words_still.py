"""Static layout preview only: service icons and exact Arabic words on the video frame."""
import math,subprocess,tempfile
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageDraw,ImageFont,ImageFilter
with tempfile.NamedTemporaryFile(suffix='.png') as f:
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-ss','5.8','-i','presenter_full_logo_only.mp4','-frames:v','1',f.name],check=True)
 frame=Image.open(f.name).convert('RGBA')
S=3;layer=Image.new('RGBA',(1280*S,720*S));d=ImageDraw.Draw(layer)
def R(box):return tuple(round(x*S) for x in box)
def ellipse(box,fill,outline=None,width=1):d.ellipse(R(box),fill,outline,width*S)
def line(points,fill,width):d.line([(int(x*S),int(y*S)) for x,y in points],fill=fill,width=width*S,joint='curve')
# icon 1: a dimensional gear (maintenance), surrounded by a quiet shadow
cx,cy=56,561
ellipse((24,529,88,593),(0,0,0,55))
pts=[]
for i in range(32):
 a=2*math.pi*i/32;rad=28 if i%4 in (0,1) else 23;pts.append((int((cx+rad*math.cos(a))*S),int((cy+rad*math.sin(a))*S)))
d.polygon(pts,fill=(234,242,237,255));ellipse((38,543,74,579),(22,149,146,255));ellipse((45,550,67,572),(231,242,237,255));ellipse((51,556,61,566),(23,148,144,255));ellipse((72,535,78,541),(222,189,106,255))
# icon 2: laptop with acoustic programming sliders
ellipse((24,625,88,689),(0,0,0,55));d.rounded_rectangle(R((30,630,82,668)),radius=6*S,fill=(228,240,236,255),outline=(250,250,244,255),width=2*S);d.rounded_rectangle(R((35,635,77,663)),radius=3*S,fill=(31,143,141,255));line([(30,672),(82,672)],(241,243,236,255),5)
for x,yy in [(44,643),(55,652),(66,640)]:
 line([(x,639),(x,659)],(212,239,229,255),2);ellipse((x-3,yy-3,x+3,yy+3),(246,241,215,255))
font=ImageFont.truetype('fonts/Cairo-Variable.ttf',43*S);font.set_variation_by_name('Black');r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True})
for text,x,y in [('صيانة',103,534),('برمجة',103,630)]:
 visual=get_display(r.reshape(text));d.text((x*S,y*S),visual,font=font,fill=(250,252,247,255),stroke_width=2*S,stroke_fill=(22,55,50,180))
layer=layer.resize((1280,720),Image.Resampling.LANCZOS);layer.crop((15,520,230,605)).save('assets/service_maintenance_label.png');layer.crop((15,615,230,707)).save('assets/service_programming_label.png');Image.alpha_composite(frame,layer).convert('RGB').save('maintenance_programming_text_preview.png')
