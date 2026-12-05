"""Swap the reference's food/app imagery for Sela Tone hearing imagery.
Tiles preserve the reference's soft square silhouette; source objects are existing assets.
"""
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
out=Path('assets/selatone_reference_edit');out.mkdir(exist_ok=True,parents=True)
R=Image.Resampling.LANCZOS

def crop(im):
 im=im.convert('RGBA');return im.crop(im.getchannel('A').getbbox())
def fit(im, w,h):
 im=im.copy();im.thumbnail((w,h),R);return im
logo=crop(Image.open('assets/selatone_reference/logo_teal.png'))
white=crop(Image.open('deliverables/logo_clean_transparent.png'))
ear=crop(Image.open('assets/selatone_reference/ear.png'))
aid=crop(Image.open('assets/selatone_reference/in_ear.png'))
service=crop(Image.open('assets/selatone_reference/service.png'))
case=Image.open('assets/user_hearing_case_animation.webp');case.seek(min(12,case.n_frames-1));case=crop(case)
logo.save(out/'logo.png');case.save(out/'case.png')
# Pale translucent rounded tiles echo the original six category illustrations.
def tile(obj,name,mark=False):
 s=360;im=Image.new('RGBA',(s,s));d=ImageDraw.Draw(im)
 d.rounded_rectangle((11,14,349,353),radius=83,fill=(225,231,231,155));d.rounded_rectangle((21,18,339,338),radius=73,fill=(246,249,248,255),outline=(231,237,235,255),width=4)
 obj=fit(obj,260,258);im.alpha_composite(obj,((s-obj.width)//2,(s-obj.height)//2-3))
 if mark:
  d=ImageDraw.Draw(im);d.ellipse((250,246,314,310),fill=(0,148,141,255),outline=(255,255,255,255),width=5);d.line((266,278,278,290,299,265),fill='white',width=7)
 im.save(out/(name+'.png'))
for ob,name,mark in [(aid,'food',False),(ear,'vegetables',False),(service,'restaurants',False),(ear,'stores',True),(case,'cards',False),(service,'pharmacy',False)]:tile(ob,name,mark)
# Reference app-icon composition, now bearing the Sela Tone logo.
im=Image.new('RGBA',(360,360));d=ImageDraw.Draw(im);d.rounded_rectangle((9,12,350,353),radius=76,fill=(7,120,115,255));d.rounded_rectangle((18,18,342,340),radius=68,fill=(0,151,144,255));w=fit(white,250,280);im.alpha_composite(w,((360-w.width)//2,(360-w.height)//2));im.save(out/'app_icon.png')
