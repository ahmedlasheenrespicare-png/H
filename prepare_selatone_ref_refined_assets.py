"""Two distinct hearing-service pictograms in the existing category tile style."""
from PIL import Image, ImageDraw
from pathlib import Path
out=Path('assets/selatone_ref_refined');out.mkdir(parents=True,exist_ok=True)
def base():
 im=Image.new('RGBA',(360,360));d=ImageDraw.Draw(im);d.rounded_rectangle((11,14,349,353),radius=83,fill=(225,231,231,155));d.rounded_rectangle((21,18,339,338),radius=73,fill=(246,249,248,255),outline=(231,237,235,255),width=4);return im
im=base();d=ImageDraw.Draw(im);d.rounded_rectangle((67,92,293,260),radius=22,fill=(0,145,139),outline=(0,112,109),width=4);d.rounded_rectangle((88,112,272,235),radius=12,fill=(222,244,240))
for x,y in [(122,157),(180,189),(238,143)]:
 d.rounded_rectangle((x-4,126,x+4,220),radius=4,fill=(0,136,130));d.rounded_rectangle((x-12,y-9,x+12,y+9),radius=8,fill=(0,136,130))
d.rounded_rectangle((136,264,224,276),radius=6,fill=(169,197,191));im.save(out/'program.png')
im=base();d=ImageDraw.Draw(im);d.rounded_rectangle((75,80,285,280),radius=22,fill=(255,255,255),outline=(0,145,139),width=7);d.rounded_rectangle((78,83,282,134),radius=17,fill=(0,145,139));d.line((114,69,114,104),fill=(0,111,106),width=10);d.line((245,69,245,104),fill=(0,111,106),width=10);d.line((125,201,158,232,231,160),fill=(0,145,139),width=13);im.save(out/'followup.png')
