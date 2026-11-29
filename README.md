# Hagar Mahmoud — CV

Four print-ready A4 designs plus a plain, ATS-friendly Word file. Same content in all of them.

| File | Design | Look |
|---|---|---|
| `Hagar_Mahmoud_CV_Design_A.pdf` | Sidebar | Deep-green left rail, circular photo, "Registration Focus" cards |
| `Hagar_Mahmoud_CV_Design_B.pdf` | Header band | Wide green header, profile + competencies in two columns |
| `Hagar_Mahmoud_CV_Design_C.pdf` | Editorial | Cream paper, serif display name, classic frame, bronze accents |
| `Hagar_Mahmoud_CV_Design_D.pdf` | Timeline | HM monogram, rounded-square photo, timeline rail with section nodes |
| `Hagar_Mahmoud_CV_Improved.docx` | Plain Word | Editable, ATS-safe, no photo |
| `CV_design_options.html` | Gallery | All four designs side by side for comparison |

Preview PNGs (`*_preview.png`) are rendered from the PDFs at 150 dpi.

## Rebuild
```bash
pip install reportlab pypdfium2 pillow python-docx
python3 build_pdf_cv.py         # Designs A + B
python3 build_pdf_cv_extra.py   # Designs C + D
python3 build_cv.py             # Word version
```
Content lives in the data blocks at the top of each build script — edit once there and re-run.
Fonts in `assets/fonts/` are Lato, Playfair Display and Cormorant Garamond (all SIL OFL).
`assets/portrait.png` is the circular crop of the supplied photo.
