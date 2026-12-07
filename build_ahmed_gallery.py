"""Build a single RTL Arabic-captioned HTML gallery of Ahmed Lashin's CV designs."""
import base64
import io
import os
import pypdfium2 as pdfium
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))

DESIGNS = [
    ('Ahmed_Lashin_CV.pdf', 'A — العمود الكحلي',
     'عمود كحلي غامق على الشمال فيه الصورة والبيانات، وعمود أبيض للخبرة والمهارات. أكثر تصميم «مؤسسي» وهادئ.'),
    ('Ahmed_Lashin_CV_B.pdf', 'B — تحريري (سيريف)',
     'ورق كريمي وخطوط سيريف، اسم كبير، وقواعد خط رفيعة. إحساس مجلة/صحافة — أنيق ومختلف تمامًا عن A.'),
    ('Ahmed_Lashin_CV_C.pdf', 'C — شريط علوي',
     'شريط كحلي متدرّج في الأعلى والصورة على حده، والنص كله بعرض الصفحة. أوضح قراءة وأقل تعقيدًا.'),
    ('Ahmed_Lashin_CV_D.pdf', 'D — بسيط بخط زمني',
     'أبيض وأسود مع لمسة نحاسية، التواريخ في هامش على الشمال. أنسب نسخة لأنظمة ATS وللطباعة العادية.'),
    ('Ahmed_Lashin_CV_E.pdf', 'E — كروت (Soft UI)',
     'كروت بيضاء بظلال ناعمة على خلفية رمادية فاتحة. الأكثر عصرية و«ديجيتال»، لكنه أقل صداقة لـ ATS.'),
]


def thumb(pdf_path, width=760):
    doc = pdfium.PdfDocument(pdf_path)
    page = doc[0]
    scale = width / page.get_width()
    img = page.render(scale=scale).to_pil().convert('RGB')
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=82, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


cards = []
for fname, title, desc in DESIGNS:
    b64 = thumb(os.path.join(BASE, fname))
    cards.append(f"""
    <figure class="card">
      <a class="shot" href="{fname}" target="_blank"><img src="data:image/jpeg;base64,{b64}" alt="{title}"></a>
      <figcaption>
        <h2>{title}</h2>
        <p>{desc}</p>
        <a class="dl" href="{fname}" download>تحميل PDF</a>
      </figcaption>
    </figure>""")

html = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>تصميمات سيرة أحمد لاشين</title>
<style>
  :root {{ --ink:#12232e; --body:#42525d; --teal:#16766b; --line:#e2e8ea; --bg:#f4f6f6; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--body);
         font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif; }}
  header {{ padding:38px 24px 26px; background:linear-gradient(160deg,#0d2f42,#17516a); color:#fff; }}
  header h1 {{ margin:0 0 8px; font-size:26px; letter-spacing:.4px; }}
  header p {{ margin:0; color:#b9d3dd; font-size:14px; line-height:1.7; max-width:760px; }}
  main {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr));
          gap:22px; padding:26px; max-width:1720px; margin:0 auto; }}
  .card {{ margin:0; background:#fff; border-radius:12px; overflow:hidden;
           box-shadow:0 2px 4px rgba(18,35,46,.06),0 10px 26px rgba(18,35,46,.07);
           display:flex; flex-direction:column; }}
  .shot {{ display:block; background:#e9edee; }}
  .shot img {{ display:block; width:100%; height:auto; }}
  figcaption {{ padding:14px 16px 18px; }}
  figcaption h2 {{ margin:0 0 6px; font-size:16px; color:var(--ink); }}
  figcaption p {{ margin:0 0 12px; font-size:13px; line-height:1.75; color:var(--body); }}
  .dl {{ display:inline-block; font-size:13px; text-decoration:none; color:var(--teal);
         border:1px solid var(--teal); border-radius:20px; padding:5px 16px; }}
  .dl:hover {{ background:var(--teal); color:#fff; }}
  footer {{ padding:10px 24px 34px; text-align:center; font-size:12px; color:#8795a0; }}
</style>
</head>
<body>
<header>
  <h1>تصميمات سيرة أحمد لاشين — صفحة واحدة A4</h1>
  <p>خمس وجهات مختلفة لنفس المحتوى، كلها بالصورة الجديدة وصفحة واحدة. اضغط على الصورة لفتح الـ PDF بالحجم الكامل.</p>
</header>
<main>{''.join(cards)}</main>
<footer>أحمد لاشين · Technical Support Biomedical Engineer · الرياض، السعودية</footer>
</body>
</html>"""

out = os.path.join(BASE, 'Ahmed_Lashin_CV_options.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print(out, round(os.path.getsize(out) / 1024), 'KB')
