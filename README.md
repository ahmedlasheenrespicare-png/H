# Hagar Mahmoud — CV

Two ready-to-send PDF designs built from the same CV content.

| File | Design |
|---|---|
| `Hagar_Mahmoud_CV_Design_A.pdf` | Deep-green left sidebar, circular photo, profile-led |
| `Hagar_Mahmoud_CV_Design_B.pdf` | Light layout with a green header band and two-column profile |

Also in the repo:
- `Hagar_Mahmoud_CV_Improved.docx` — plain, ATS-friendly editable Word version.
- `Hagar_Mahmoud_CV_preview.html` — browser preview of the Word version.

## Rebuild the PDFs
```bash
pip install reportlab pypdfium2 pillow
python3 build_pdf_cv.py        # writes both Design A and Design B PDFs
```
`assets/portrait.png` is the circular portrait, `assets/fonts/` holds Lato (SIL OFL).
Edit the content blocks at the top of `build_pdf_cv.py` (SUMMARY, COMPETENCIES,
EXPERIENCE, EDUCATION, LANGUAGES) and re-run.
