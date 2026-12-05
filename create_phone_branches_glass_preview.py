"""Still preview of branch names and phone badge, not a video modification."""
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open('phone_number_glass_preview.png').convert('RGBA');W,H=im.size;S=3
# Separate glass row immediately above the contact number to keep all names readable.
rect=(480,583,1255,634);mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask);d.rounded_rectangle(rect,radius=25,fill=255)
blur=im.filter(ImageFilter.GaussianBlur(radius=22));glass=Image.blend(blur,Image.new('RGBA',(W,H),(255,255,255,255)),.18);im=Image.composite(glass,im,mask)
layer=Image.new('RGBA',(W*S,H*S));d=ImageDraw.Draw(layer)
def box(coords):return tuple(int(v*S) for v in coords)
d.rounded_rectangle(box(rect),radius=25*S,outline=(255,255,255,125),width=2*S)
f=ImageFont.truetype('fonts/Cairo-Variable.ttf',25*S);f.set_variation_by_name('Bold');reshape=arabic_reshaper.ArabicReshaper(configuration={'use_unshaped_instead_of_isolated':True});s=get_display(reshape.reshape('القاهرة  •  الإسماعيلية  •  السويس  •  العريش  •  الشرقية'))
bb=d.textbbox((0,0),s,font=f,stroke_width=S);x=int((480+775/2)*S-(bb[0]+bb[2])/2);y=int((583+51/2)*S-(bb[1]+bb[3])/2)
d.text((x,y),s,font=f,fill=(255,255,255,255),stroke_width=S,stroke_fill=(26,53,47,150))
layer=layer.resize((W,H),Image.Resampling.LANCZOS);Image.alpha_composite(im,layer).convert('RGB').save('phone_branches_glass_preview.png')
