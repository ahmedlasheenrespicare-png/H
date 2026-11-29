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
| `CV_design_options.html` | Gallery | All eight designs side by side |

Preview PNGs (`*_preview.png`) are rendered from the PDFs at 150 dpi.

## Rebuild
```bash
pip install reportlab pypdfium2 pillow python-docx
python3 build_pdf_cv.py         # Designs A + B
python3 build_pdf_cv_extra.py   # Designs C + D
python3 build_pdf_cv_more.py    # Designs E + F + G + H
python3 build_cv.py             # Word version
```
Content lives in the data blocks at the top of each build script — edit once there and re-run.
Fonts in `assets/fonts/` are Lato, Playfair Display and Cormorant Garamond (all SIL OFL).
`assets/portrait.png` is the circular crop of the supplied photo.
