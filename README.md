# Hagar Mahmoud — CV

Eight print-ready A4 designs plus a plain, ATS-friendly Word file. Identical content in all of them.

| File | Design | Look |
|---|---|---|
| `Hagar_Mahmoud_CV_Design_A.pdf` | Sidebar | شريط جانبي غامق، صورة دايرة، كروت Registration Focus |
| `Hagar_Mahmoud_CV_Design_B.pdf` | Header band | هيدر أخضر عريض، Profile + Competencies في عمودين |
| `Hagar_Mahmoud_CV_Design_C.pdf` | Editorial | كريمي، سيريف، إطار كلاسيكي، برونزي |
| `Hagar_Mahmoud_CV_Design_D.pdf` | Timeline | مونوجرام HM، صورة مربعة بحواف دايرة، خط زمني |
| `Hagar_Mahmoud_CV_Design_E.pdf` | Wave header | موجة في الهيدر، بطاقة صورة، أزرار تواصل، شريط مهارات |
| `Hagar_Mahmoud_CV_Design_F.pdf` | Bold typographic | اسم ضخم، كريمي/أوليف، أبسط تصميم وأكترها أمانًا للـ ATS |
| `Hagar_Mahmoud_CV_Design_G.pdf` | Navy monogram | كحلي/ذهبي، هيدر مقسوم، بانل مهارات رمادي |
| `Hagar_Mahmoud_CV_Design_H.pdf` | Name rail | اسم رأسي على الحافة اليسرى، بنفسجي، بانل تركيز أسفل |
| `Hagar_Mahmoud_CV_Improved.docx` | Plain Word | Editable, ATS-safe, no photo |
| `Hagar_Mahmoud_CV_3D.pdf` | 3D / layered cards | Floating white cards with blurred shadows on a soft gradient |
| `Hagar_Mahmoud_CV_3D_I.pdf` | 3D extruded slab | Cards with real thickness + tilted backdrop sheet |
| `Hagar_Mahmoud_CV_3D_J.pdf` | 3D glassmorphism | Frosted translucent panels over blurred colour blobs |
| `Hagar_Mahmoud_CV_3D_K.pdf` | 3D neumorphism | Soft-UI cards embossed out of the background |
| `CV_design_options_3d.html` | 3D gallery | The four 3D directions side by side |
| `CV_design_options.html` | Gallery | All eight designs side by side |

Preview PNGs (`*_preview.png`) are rendered from the PDFs at 150 dpi.


## Arabic versions (RTL)

The same eight designs and the Word file exist in Arabic, right-to-left, with the
same content and no LinkedIn line:

| File | Design |
|---|---|
| `Hagar_Mahmoud_CV_AR_A.pdf` … `Hagar_Mahmoud_CV_AR_H.pdf` | A–H mirror layouts |
| `Hagar_Mahmoud_CV_AR.docx` | Plain Arabic Word file (editable, ATS-safe) |
| `CV_design_options_ar.html` | Gallery of the eight Arabic designs |

Rebuild:
```bash
pip install arabic-reshaper python-bidi
python3 build_pdf_cv_ar.py
```
Arabic text is shaped with `arabic-reshaper` + `python-bidi` and drawn with
Noto Sans Arabic (body) and Lato (Latin words such as the email and "Excel").
`assets/fonts_ar/` holds those fonts.

## Rebuild
```bash
pip install reportlab pypdfium2 pillow python-docx
python3 build_pdf_cv.py         # Designs A + B
python3 build_pdf_cv_extra.py   # Designs C + D
python3 build_pdf_cv_more.py    # Designs E + F + G + H
python3 build_pdf_cv_3d.py       # 3D layered cards
python3 build_pdf_cv_3d_more.py  # 3D: extruded / glass / soft-UI
python3 build_cv.py             # Word version
```
Content lives in the data blocks at the top of each build script — edit once there and re-run.
Fonts in `assets/fonts/` are Lato, Playfair Display and Cormorant Garamond (all SIL OFL).
`assets/portrait.png` is the circular crop of the supplied photo.
