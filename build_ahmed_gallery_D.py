"""Build a single RTL Arabic-captioned HTML gallery of the five design-D variations."""
import base64
import io
import os
import pypdfium2 as pdfium

BASE = os.path.dirname(os.path.abspath(__file__))

DESIGNS = [
    ('Ahmed_Lashin_CV_D1.pdf', 'D1 — صورة بجانب الاسم',
     'أهدى نسخة: الصورة كاملة (بالبذلة والخلفية الرمادية) بشكل مربع على الشمال، والاسم والبيانات جنبها. '
     'كل النص في عمود واحد بعرض الصفحة، فمقروء جدًا وطباعته نضيفة.'),
    ('Ahmed_Lashin_CV_D2.pdf', 'D2 — عمود جانبي غامق',
     'الصورة كاملة وبكبر حجم على شريط كحلي غامق فيه الاتصال والمهارات واللغات، والجانب الأبيض للخبرة والتدريب والتعليم. '
     'أكثر تصميم «مصمّم» من الخمسة، ولسه صفحة واحدة.'),
    ('Ahmed_Lashin_CV_D3.pdf', 'D3 — صورة في النص',
     'الصورة كاملة ومستطيلة في منتصف أعلى الصفحة والاسم تحتها مباشرة. إحساس هادي ومتوازن، مناسب للطباعة والتقديم المباشر.'),
    ('Ahmed_Lashin_CV_D4.pdf', 'D4 — شريط رمادي فاتح',
     'شريط كريمي فاتح في الأعلى فيه الصورة كاملة بحواف مدورة والاسم والاتصال على اليمين، وخط نحاسي رفيع يفصله عن باقي الصفحة.'),
    ('Ahmed_Lashin_CV_D5.pdf', 'D5 — هيدر كحلي + عمود تواريخ',
     'هيدر كحلي غامق بالصورة كاملة والاسم والاتصال، والتواريخ في عمود على الشمال بخط رفيع. '
     'الأكثر «سيرة تنفيذية» من الخمسة.'),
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
<title>تصميم D — خمس نسخ بالصورة</title>
<style>
  :root {{ --ink:#12232e; --body:#42525d; --teal:#16766b; --line:#e2e8ea; --bg:#f4f6f6; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--body);
         font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif; }}
  header {{ padding:38px 24px 26px; background:linear-gradient(160deg,#15202b,#3b4a56); color:#fff; }}
  header h1 {{ margin:0 0 8px; font-size:26px; letter-spacing:.4px; }}
  header p {{ margin:0; color:#c7d2d9; font-size:14px; line-height:1.8; max-width:820px; }}
  header .tag {{ display:inline-block; margin-top:14px; padding:5px 14px; border-radius:20px;
                 background:rgba(255,255,255,.12); color:#f0d7cb; font-size:12.5px; }}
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
  footer {{ padding:10px 24px 38px; text-align:center; font-size:12.5px; color:#8795a0; line-height:1.9; }}
  footer a {{ color:var(--teal); }}
</style>
</head>
<body>
<header>
  <h1>تصميم D — خمس نسخ بالصورة</h1>
  <p>نفس تصميم D (الخطوط النحاسية والخطوط الرفيعة) لكن كل نسخة بمعالجة مختلفة للصورة. كلها صفحة واحدة A4،
     و<b>الصورة كاملة</b> في كل نسخة — من غير أي قص (بالبذلة والخلفية الرمادية).
     اضغط على أي صورة لفتح الـ PDF بالحجم الكامل.</p>
  <span class="tag">النسخة اللي من غير صورة (لـ ATS) لسه موجودة زي ما هي: Ahmed_Lashin_CV_D_ATS.docx</span>
</header>
<main>{''.join(cards)}</main>
<footer>
  أحمد لاشين · Technical Support Biomedical Engineer · الرياض، السعودية<br>
  نسخة ATS بدون صورة: <a href="Ahmed_Lashin_CV_D_ATS.docx">Word</a> ·
  <a href="Ahmed_Lashin_CV_D_ATS.pdf">PDF</a>
</footer>
</body>
</html>"""

out = os.path.join(BASE, 'Ahmed_Lashin_CV_D_options.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print(out, round(os.path.getsize(out) / 1024), 'KB')
