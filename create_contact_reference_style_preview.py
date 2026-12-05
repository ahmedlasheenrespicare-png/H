"""Still preview inspired by the user's reference; does not alter the video."""
import tempfile,subprocess,math
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageDraw,ImageFont,ImageFilter
with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-ss','5.8','-i','presenter_services_sequence.mp4','-frames:v','1',tmp.name],check=True);frame=Image.open(tmp.name).convert('RGBA')
S=3;W,H=frame.size
def B(vals):return tuple(round(v*S) for v in vals)
def P(pts):return [(round(x*S),round(y*S)) for x,y in pts]
# A single continuous, cut-corner silhouette, kept translucent and blurred.
poly=[(94,629),(430,629),(463,621),(492,600),(511,594),(1242,594),(1258,605),(1258,686),(1248,697),(480,697),(445,705),(94,705)]
mask=Image.new('L',(W*S,H*S));ImageDraw.Draw(mask).polygon(P(poly),fill=255);mask=mask.resize((W,H),Image.Resampling.LANCZOS);mask.save('assets/contact_strip_mask.png')
blur=frame.filter(ImageFilter.GaussianBlur(22));tint=Image.new('RGBA',(W,H),(42,125,122,255));glass=Image.blend(blur,tint,.25);frame=Image.composite(glass,frame,mask)
layer=Image.new('RGBA',(W*S,H*S));d=ImageDraw.Draw(layer)
# Slim, glowing aqua borders around the main angular form.
d.line(P(poly+[poly[0]]),fill=(168,247,234,190),width=2*S,joint='curve')
d.line(P([(95,635),(429,635),(464,627),(496,604),(513,600),(1240,600)]),fill=(83,233,224,165),width=2*S,joint='curve')
d.line(P([(98,699),(431,699),(457,692),(486,665),(503,655)]),fill=(85,232,222,190),width=2*S,joint='curve')
# Headline tab and right-side location pin, echoing the reference without copied content.
d.polygon(P([(895,594),(916,577),(1228,577),(1240,583),(1240,594)]),fill=(75,174,171,85))
d.line(P([(895,594),(916,577),(1228,577),(1240,583),(1240,594)]),fill=(156,241,232,170),width=2*S,joint='curve')
# Telephone medallion.
d.ellipse(B((22,619,109,706)),fill=(66,181,178,175),outline=(207,255,248,165),width=2*S)
d.ellipse(B((31,628,100,697)),fill=(8,71,73,170),outline=(85,243,231,255),width=3*S)
pts=[(47,645),(51,641),(55,642),(61,651),(59,654),(57,657),(61,664),(67,669),(70,666),(73,665),(80,672),(80,676),(76,679),(71,679),(63,675),(56,669),(51,662),(47,653)]
d.line(P(pts+[pts[0]]),fill=(119,255,244,255),width=2*S,joint='curve')
d.arc(B((63,638,82,657)),260,345,fill=(117,250,240,230),width=2*S);d.arc(B((62,632,89,661)),270,345,fill=(117,250,240,180),width=2*S)
# Map pin.
d.ellipse(B((1210,620,1240,650)),outline=(134,253,243,255),width=2*S)
d.line(P([(1211,642),(1225,663),(1239,642)]),fill=(134,253,243,255),width=2*S,joint='curve');d.ellipse(B((1221,629,1229,637)),outline=(134,253,243,255),width=2*S)
# Typeset exact user-supplied details with proper Arabic shaping.
fp='fonts/Cairo-Variable.ttf';phone=ImageFont.truetype(fp,32*S);phone.set_variation_by_name('Bold');s='+20 10 04960009';bb=d.textbbox((0,0),s,font=phone,stroke_width=S);y=round(666*S-(bb[1]+bb[3])/2);d.text((119*S,y),s,font=phone,fill='white',stroke_width=S,stroke_fill=(0,35,34,150))
r=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});s=get_display(r.reshape('فروعنا: القاهرة - الإسماعيلية - السويس - العريش - الشرقية'))
f=ImageFont.truetype(fp,24*S);f.set_variation_by_name('Bold');bb=d.textbbox((0,0),s,font=f,stroke_width=S);width=bb[2]-bb[0];x=round((500+700/2)*S-(bb[0]+bb[2])/2);y=round(647*S-(bb[1]+bb[3])/2);d.text((x,y),s,font=f,fill='white',stroke_width=S,stroke_fill=(0,40,36,170))
layer=layer.resize((W,H),Image.Resampling.LANCZOS);layer.save('assets/contact_strip_foreground.png');Image.alpha_composite(frame,layer).convert('RGB').save('contact_reference_style_preview.png')
