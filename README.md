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


## Ahmed Lashin — one-page CV

| File | Design |
|---|---|
| `Ahmed_Lashin_CV.pdf` | "Navy column" — full-height deep-navy identity column (feathered portrait, contact icons, languages, education, focus areas, platforms, interests) beside a white column with a three-role experience timeline, training timeline and a two-column skills grid |
| `Ahmed_Lashin_CV_preview.png` | 150 dpi preview |
| `Ahmed_Lashin_CV_B.pdf` | Editorial serif — cream paper, Playfair name, double rules, two columns |
| `Ahmed_Lashin_CV_C.pdf` | Header band — deep teal gradient band with the portrait on its edge, full-width text |
| `Ahmed_Lashin_CV_D.pdf` | Minimal — white, ink + rust accent, dates in a left gutter (most ATS/print friendly) |
| `Ahmed_Lashin_CV_E.pdf` | Modular soft-UI cards on a cool grey field |
| `Ahmed_Lashin_CV_options.html` | Gallery of all five, Arabic captions |
| `Ahmed_Lashin_CV_D_ATS.docx` | Design D as an editable Word file — no tables, no images, one flat column (ATS-safe) |
| `Ahmed_Lashin_CV_D_ATS.pdf` | Same layout exported to PDF, all text selectable |
| `Ahmed_Lashin_CV_D1..D5.pdf` | Five photo-forward takes on design D (header / dark rail / centred / band / ink header) |
| `Ahmed_Lashin_CV_D_options.html` | Arabic gallery of those five |

Rebuild:
```bash
python3 build_pdf_cv_ahmed.py            # design A
python3 build_pdf_cv_ahmed_variants.py   # designs B, C, D, E
python3 build_ahmed_gallery.py           # Arabic gallery
python3 build_docx_cv_ahmed.py           # design D as Word (.docx)
python3 build_pdf_cv_ahmed_D_ats.py      # design D as a clean ATS PDF
python3 build_pdf_cv_ahmed_D_series.py   # D1–D5, five photo-forward D variations
python3 build_ahmed_gallery_D.py         # Arabic gallery of D1–D5
```
Source content: `assets/ahmed/source_cv.pdf` (the original three-page CV) and
`assets/ahmed/source_photo.png` (the studio portrait supplied separately).
The portrait is cut out of that photo (edge-aware background removal, colour
decontamination so no grey fringe survives) and stored as
`assets/ahmed/portrait.png`; the build feathers it into the navy column with a
soft ellipse mask plus a dissolve over the jacket, so there is no visible edge.
The single page is A4 with selectable text (letter-spaced headings are drawn with
one text object per string, so copy/paste and ATS parsing keep real words).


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
python3 build_pdf_cv_ahmed.py    # Ahmed Lashin's one-page CV
python3 build_cv.py             # Word version
```
Content lives in the data blocks at the top of each build script — edit once there and re-run.
Fonts in `assets/fonts/` are Lato, Playfair Display and Cormorant Garamond (all SIL OFL).
`assets/portrait.png` is the circular crop of the supplied photo.
