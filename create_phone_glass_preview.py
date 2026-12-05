"""Static preview of a phone-number overlay; does not modify the video."""
import tempfile,subprocess
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageFilter
with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-ss','5.8','-i','presenter_services_sequence.mp4','-frames:v','1',tmp.name],check=True)
 frame=Image.open(tmp.name).convert('RGBA')
S=3;lay=Image.new('RGBA',(1280*S,720*S));d=ImageDraw.Draw(lay)
def box(vals):return tuple(round(x*S) for x in vals)
# Frosted glass is created from a blurred copy of the actual frame, clipped to the badge.
mask=Image.new('L',(1280,720));md=ImageDraw.Draw(mask);md.rounded_rectangle((897,645,1255,700),radius=27,fill=255)
blur=frame.filter(ImageFilter.GaussianBlur(radius=22))
glass=Image.blend(blur,Image.new('RGBA',frame.size,(255,255,255,255)),.18)
frame=Image.composite(glass,frame,mask)
d.rounded_rectangle(box((897,645,1255,700)),radius=27*S,fill=(0,0,0,0),outline=(255,255,255,125),width=2*S)
d.ellipse(box((905,650,950,695)),fill=(23,152,145,245),outline=(221,241,230,200),width=1*S)
# Handset is an independent vector shape rather than a font glyph.
points=[(917,659),(921,656),(925,657),(929,665),(927,668),(925,670),(928,675),(932,678),(934,676),(937,675),(942,680),(942,683),(938,686),(934,686),(928,683),(922,678),(919,673),(916,666)]
d.polygon([(int(x*S),int(y*S)) for x,y in points],fill=(255,255,250,255))
font=ImageFont.truetype('fonts/Cairo-Variable.ttf',31*S);font.set_variation_by_name('Bold');text='+20 10 04960009';bbox=d.textbbox((0,0),text,font=font);height=bbox[3]-bbox[1];y=int(672.5*S-(bbox[1]+bbox[3])/2);d.text((961*S,y),text,font=font,fill=(255,255,255,255))
lay=lay.resize((1280,720),Image.Resampling.LANCZOS);Image.alpha_composite(frame,lay).convert('RGB').save('phone_number_glass_preview.png')
