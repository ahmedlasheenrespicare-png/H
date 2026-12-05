"""A single-row frosted contact badge, rendered on an actual video frame."""
import tempfile,subprocess
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageDraw,ImageFont,ImageFilter
with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-ss','5.8','-i','presenter_services_sequence.mp4','-frames:v','1',tmp.name],check=True);im=Image.open(tmp.name).convert('RGBA')
W,H=im.size;S=3;rect=(239,653,1255,702);mask=Image.new('L',(W,H));ImageDraw.Draw(mask).rounded_rectangle(rect,radius=24,fill=255);blur=im.filter(ImageFilter.GaussianBlur(22));glass=Image.blend(blur,Image.new('RGBA',im.size,(255,255,255,255)),.16);im=Image.composite(glass,im,mask)
layer=Image.new('RGBA',(W*S,H*S));d=ImageDraw.Draw(layer)
def box(x):return tuple(round(v*S) for v in x)
d.rounded_rectangle(box(rect),radius=24*S,outline=(255,255,255,125),width=2*S)
fontpath='fonts/Cairo-Variable.ttf';r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});txt=get_display(r.reshape('القاهرة  •  الإسماعيلية  •  السويس  •  العريش  •  الشرقية'))
f=ImageFont.truetype(fontpath,22*S);f.set_variation_by_name('Bold');bb=d.textbbox((0,0),txt,font=f,stroke_width=S)
# center branch labels in the left section
y=int(677.5*S-(bb[1]+bb[3])/2);x=int((250+625/2)*S-(bb[0]+bb[2])/2);d.text((x,y),txt,font=f,fill='white',stroke_width=S,stroke_fill=(20,44,40,160))
d.line([(885*S,661*S),(885*S,694*S)],fill=(255,255,255,120),width=S)
d.ellipse(box((894,657,935,698)),fill=(23,152,145,245),outline=(221,241,230,210),width=S)
points=[(905,665),(908,663),(912,664),(915,671),(914,674),(912,675),(915,679),(918,681),(920,679),(922,679),(927,683),(927,686),(923,688),(919,688),(914,686),(909,682),(906,678),(903,671)]
d.polygon([(x*S,y*S) for x,y in points],fill='white')
f=ImageFont.truetype(fontpath,28*S);f.set_variation_by_name('Bold');txt='+20 10 04960009';bb=d.textbbox((0,0),txt,font=f,stroke_width=S);y=int(677.5*S-(bb[1]+bb[3])/2);d.text((943*S,y),txt,font=f,fill='white',stroke_width=S,stroke_fill=(20,44,40,120))
layer=layer.resize((W,H),Image.Resampling.LANCZOS);Image.alpha_composite(im,layer).convert('RGB').save('phone_branches_inline_preview.png')
