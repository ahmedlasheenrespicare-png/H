"""
Arabic (RTL) CV designs — mirrors the eight English layouts (A–H).

Text is shaped with arabic-reshaper + bidi and drawn right-to-left.
Arabic words use Noto Sans Arabic / Noto Naskh Arabic; Latin words (email,
phone, "Excel") use Lato so mixed lines stay readable.

Run:  python3 build_pdf_cv_ar.py
"""
import os
import re
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw
from arabic_reshaper import ArabicReshaper
from bidi.algorithm import get_display

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')
FA = os.path.join(BASE, 'assets', 'fonts_ar')

# ---- fonts ----
for name, path in [
    ('AR',     os.path.join(FA, 'ANSans-400.ttf')),
    ('ARB',    os.path.join(FA, 'ANSans-700.ttf')),
    ('ARN',    os.path.join(FA, 'ANaskh-400.ttf')),
    ('ARNB',   os.path.join(FA, 'ANaskh-700.ttf')),
    ('Lato',   os.path.join(F, 'Lato-300.ttf')),
    ('LatoR',  os.path.join(F, 'Lato-400.ttf')),
    ('LatoBd', os.path.join(F, 'Lato-700.ttf')),
    ('PF',     os.path.join(F, 'PF-400.ttf')),
    ('PF7',    os.path.join(F, 'PF-700.ttf')),
    ('CGi',    os.path.join(F, 'CG-400i.ttf')),
]:
    pdfmetrics.registerFont(TTFont(name, path))

W, H = A4
RES = ArabicReshaper(configuration={'delete_harakat': True, 'support_ligatures': True})
AR_RE = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')

# ---------------- content ----------------
NAME = 'هاجر محمود'
TITLE = 'أخصائي الشؤون التنظيمية والتسجيل'
FIELD = 'المبيدات والأسمدة الزراعية'
CONTACT_AR = 'الجيزة، مصر'
PHONE = '01019931627'
EMAIL = 'eng.hagar4444@gmail.com'
CONTACT_LINE = f'{CONTACT_AR}   ·   {PHONE}   ·   {EMAIL}'

SUMMARY = ('خريجة كلية الزراعة بخبرة عملية في الشؤون التنظيمية وتسجيل المبيدات والأسمدة الزراعية. '
           'سجل مثبت في تمثيل عدة شركات أمام لجنة المبيدات الزراعية، وإعداد ومراجعة ملفات التسجيل '
           'المتكاملة، وإدارة الالتزام التنظيمي للمنتجات الزراعية المستوردة والمصنعة محليًا.')
ROLE = 'أخصائي الشؤون التنظيمية والتسجيل'
ORG = 'مكتب السعد لتسجيل الأسمدة والمبيدات'
DATE = 'من 2023 حتى الآن'
BULLETS = [
    'تمثيل عدة شركات زراعية في إجراءات الشؤون التنظيمية وتسجيل المبيدات والأسمدة الزراعية.',
    'التمثيل الرسمي للعملاء أمام لجنة المبيدات الزراعية، بما يضمن سلاسة التواصل والتوافق التنظيمي.',
    'إعداد ومراجعة وتقديم ملفات التسجيل الفنية والإدارية المتكاملة وفقًا للاشتراطات التنظيمية الوطنية.',
    'إدارة إجراءات التسجيل من البداية إلى النهاية للمبيدات المستوردة والمصنعة محليًا.',
    'التنسيق مع الجهات التنظيمية والموردين الدوليين والمحليين والعملاء لاستيفاء متطلبات التقديم وحل الاستفسارات.',
    'متابعة مواقف التسجيل الجارية والحفاظ على سجلات تنظيمية دقيقة ومحدثة وسجلات ضبط المستندات.',
]
DEGREE = 'بكالوريوس الزراعة'
SCHOOL = 'كلية الزراعة، جامعة عين شمس'
GRAD = '2023'
LANGS = [('العربية', 'اللغة الأم'), ('الإنجليزية', 'متوسط')]
EXPERTISE = [
    'تسجيل المبيدات', 'تسجيل الأسمدة', 'ملفات التسجيل', 'الالتزام التنظيمي',
    'التسجيل المستورد والمحلي', 'ضبط المستندات', 'تمثيل لجنة المبيدات', 'Excel و Word',
]
FOCUS = [('النطاق', 'المبيدات والأسمدة'), ('المنتجات', 'مستوردة ومصنعة محليًا'),
         ('الجهة', 'لجنة المبيدات الزراعية')]
H_SECTIONS = dict(profile='نبذة', exp='الخبرة العملية', edu='التعليم', skills='المهارات',
                  lang='اللغات', focus='محاور التسجيل', contact='للتواصل')


# ---------------- text engine ----------------
# python-bidi returns the final *visual* order, so strings are drawn left-to-right;
# each run picks the Arabic or the Latin face depending on its script.
AR_CHARS = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')


def vis(text):
    return get_display(RES.reshape(text))


def runs(visual):
    """Split a visual string into (script, text) runs."""
    out = []
    for ch in visual:
        kind = 'ar' if AR_CHARS.match(ch) else 'lat'
        if out and out[-1][0] == kind:
            out[-1][1] += ch
        else:
            out.append([kind, ch])
    return [(k, t) for k, t in out]


def txt_w(text, ar='AR', size=10, lat='LatoR', lat_size=None):
    lat_size = lat_size or size
    w = 0.0
    for kind, run in runs(vis(text)):
        w += pdfmetrics.stringWidth(run, ar if kind == 'ar' else lat,
                                    size if kind == 'ar' else lat_size)
    return w


def drawR(c, x_right, y, text, ar='AR', size=10, color=None, lat='LatoR', lat_size=None):
    """Right-aligned draw of one visual line. Returns width."""
    lat_size = lat_size or size
    w = txt_w(text, ar, size, lat, lat_size)
    x = x_right - w
    if color is not None:
        c.setFillColor(color)
    for kind, run in runs(vis(text)):
        if kind == 'ar':
            c.setFont(ar, size)
        else:
            c.setFont(lat, lat_size)
        c.drawString(x, y, run)
        x += pdfmetrics.stringWidth(run, ar if kind == 'ar' else lat,
                                    size if kind == 'ar' else lat_size)
    return w


def rline(c, x_right, y, text, ar='AR', size=10, color=None, lat='LatoR', lat_size=None):
    return drawR(c, x_right, y, text, ar, size, color, lat, lat_size)


def rc(c, cx, y, text, ar='AR', size=10, color=None, lat='LatoR', lat_size=None):
    w = txt_w(text, ar, size, lat, lat_size)
    return drawR(c, cx + w / 2, y, text, ar, size, color, lat, lat_size)


def rwrap(text, maxw, ar='AR', size=10, lat='LatoR', lat_size=None):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w) if cur else w
        if cur and txt_w(trial, ar, size, lat, lat_size) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def rpara(c, x_right, y, maxw, text, ar='AR', size=10, leading=14, color=None, lat='LatoR'):
    lines = rwrap(text, maxw, ar, size, lat)
    for i, ln in enumerate(lines):
        drawR(c, x_right, y - i * leading, ln, ar, size, color, lat)
    return y - len(lines) * leading


def rbullets(c, x_right, y, maxw, items, ar='AR', size=9.6, leading=14.2, gap=2.6 * mm,
             dot=None, color=None, lat='LatoR'):
    for b in items:
        c.setFillColor(dot)
        c.circle(x_right - 1.2, y + 2.6, 1.15, stroke=0, fill=1)
        lines = rwrap(b, maxw - 5.6, ar, size, lat)
        for i, ln in enumerate(lines):
            drawR(c, x_right - 5.6, y - i * leading, ln, ar, size, color, lat)
        y -= leading * len(lines) + gap
    return y


def hair(c, x1, y, x2, color=HexColor('#DDDDDD'), lw=0.6):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def photo_circle(c, cx, cy, r, path=None):
    path = path or os.path.join(AS, 'portrait.png')
    size = int(r * 6)
    im = PILImage.open(path).convert('RGBA').resize((size, size), PILImage.LANCZOS)
    tmp = f'/tmp/apc_{os.getpid()}_{int(cx)}_{int(cy)}_{int(r)}.png'
    im.save(tmp)
    c.drawImage(tmp, cx - r, cy - r, width=r * 2, height=r * 2, mask='auto')


def photo_rounded(c, x, y, w, h, radius, path=None):
    path = path or os.path.join(AS, 'portrait.png')
    S = 3
    iw, ih = int(w * S), int(h * S)
    im = PILImage.open(path).convert('RGB')
    tw, th = im.size
    target = w / h
    cw, ch = (th * target, th) if tw / th > target else (tw, tw / target)
    left, top = (tw - cw) / 2, (th - ch) * 0.30
    im = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((iw, ih), PILImage.LANCZOS).convert('RGBA')
    mask = PILImage.new('L', (iw, ih), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw - 1, ih - 1], radius=radius * S, fill=255)
    out = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    out.paste(im, (0, 0))
    out.putalpha(mask)
    tmp = f'/tmp/apr_{os.getpid()}_{int(x)}_{int(y)}_{int(w)}.png'
    out.save(tmp)
    c.drawImage(tmp, x, y, width=w, height=h, mask='auto')


def pill(c, x_right, y, text, ar='AR', size=8.4, fg=None, bg=None, padx=2.6, pady=1.6, lat='LatoR'):
    """Right-aligned pill; returns its width."""
    tw = txt_w(text, ar, size, lat)
    wpt = tw + padx * 2 * mm
    hpt = size + pady * 2 * mm + 1.6
    c.setFillColor(bg)
    c.roundRect(x_right - wpt, y - pady * mm - 1.4, wpt, hpt, hpt / 2, stroke=0, fill=1)
    drawR(c, x_right - padx * mm, y, text, ar, size, fg, lat)
    return wpt


def head_ar(c, x_right, y, text, color, rule=None, size=9.6, rule_to=None):
    """Arabic section heading: bold text with a rule running to the left."""
    w = rline(c, x_right, y, text, 'ARB', size, color)
    if rule and rule_to is not None:
        hair(c, rule_to, y + 2.6, x_right - w - 4.5, rule, 0.7)
    return y


# =====================================================================
#  A (AR) — sidebar on the right
# =====================================================================
def build_A(path):
    GREEN = HexColor('#1E4237')
    GREEN_DK = HexColor('#152F28')
    SAND = HexColor('#C9B79C')
    SAND_LT = HexColor('#E8DFD3')
    GREEN_LT = HexColor('#7FA695')
    INK = HexColor('#1B1B1B')
    BODY = HexColor('#333333')
    MUTE = HexColor('#6B6B6B')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')

    SB = 62 * mm
    PAD = 8.5 * mm
    M = 10 * mm

    c.setFillColor(GREEN)
    c.rect(W - SB, 0, SB, H, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.rect(W - SB - 1.1 * mm, 0, 1.1 * mm, H, stroke=0, fill=1)

    pr = 21.5 * mm
    pcx, pcy = W - SB / 2.0, H - 32 * mm
    c.setFillColor(HexColor('#FFFFFF'))
    c.circle(pcx, pcy, pr + 2.4, stroke=0, fill=1)
    c.setStrokeColor(HexColor('#8FA79B'))
    c.setLineWidth(0.7)
    c.circle(pcx, pcy, pr + 4.6, stroke=1, fill=0)
    photo_circle(c, pcx, pcy, pr)

    y = pcy - pr - 14 * mm
    c.setFillColor(HexColor('#FFFFFF'))
    rc(c, pcx, y, NAME, 'ARB', 21, HexColor('#FFFFFF'))
    c.setFillColor(SAND)
    c.rect(pcx - 9 * mm, y - 6.0 * mm, 18 * mm, 0.9, stroke=0, fill=1)

    ty = y - 13.5 * mm
    rc(c, pcx, ty, TITLE, 'AR', 9.6, SAND_LT)
    rc(c, pcx, ty - 7.4 * mm, FIELD, 'ARB', 8.2, GREEN_LT)

    # contact
    cy = ty - 18.0 * mm
    rline(c, W - PAD, cy, H_SECTIONS['contact'], 'ARB', 8.6, SAND)
    c.setStrokeColor(HexColor('#3F6357'))
    c.setLineWidth(0.6)
    c.line(W - SB + PAD, cy - 3.0 * mm, W - PAD, cy - 3.0 * mm)
    cy -= 8.4 * mm
    for txt in [CONTACT_AR, PHONE, EMAIL]:
        c.setFillColor(SAND)
        c.circle(W - PAD - 0.6, cy + 2.6, 1.15, stroke=0, fill=1)
        rline(c, W - PAD - 4.8, cy, txt, 'AR', 8.0, SAND_LT, lat='LatoR', lat_size=7.8)
        cy -= 10.4

    # expertise
    ky = cy - 8.5 * mm
    rline(c, W - PAD, ky, 'المهارات', 'ARB', 8.6, SAND)
    c.setStrokeColor(HexColor('#3F6357'))
    c.line(W - SB + PAD, ky - 3.0 * mm, W - PAD, ky - 3.0 * mm)
    ky -= 8.4 * mm
    for e in EXPERTISE:
        c.setFillColor(HexColor('#C7D6CF'))
        c.circle(W - PAD - 0.6, ky + 2.6, 1.05, stroke=0, fill=1)
        rline(c, W - PAD - 4.6, ky, e, 'AR', 8.0, HexColor('#DCE7E2'), lat='LatoR', lat_size=7.8)
        ky -= 9.6

    # languages
    ly = 30 * mm
    rline(c, W - PAD, ly, H_SECTIONS['lang'], 'ARB', 8.6, SAND)
    c.setStrokeColor(HexColor('#3F6357'))
    c.line(W - SB + PAD, ly - 3.0 * mm, W - PAD, ly - 3.0 * mm)
    ly -= 8.6 * mm
    for lang, lvl in LANGS:
        rline(c, W - PAD, ly, lang, 'ARB', 8.4, SAND_LT)
        rline(c, W - SB + PAD + 26 * mm, ly, lvl, 'AR', 8.2, GREEN_LT)
        ly -= 11.0

    # ================= main column (left of the sidebar) =================
    MXr = W - SB - 1.1 * mm - M       # right edge of the main text
    MXl = M
    MW = MXr - MXl
    top = H - 17 * mm

    rline(c, MXl + 30 * mm, top, 'السيرة الذاتية', 'ARB', 8.0, SAND)
    hair(c, MXl, top - 4 * mm, MXr, SAND_LT, 0.9)

    y = top - 13 * mm
    head_ar(c, MXr, y, H_SECTIONS['profile'], GREEN, SAND_LT, 10.8, MXl)
    y -= 7.2 * mm
    y = rpara(c, MXr, y, MW, SUMMARY, 'AR', 10.1, 15.2, BODY)
    y -= 10.0 * mm

    head_ar(c, MXr, y, H_SECTIONS['exp'], GREEN, SAND_LT, 10.8, MXl)
    y -= 8.0 * mm
    rline(c, MXr, y, ROLE, 'ARB', 12.0, INK)
    rline(c, MXl + 40 * mm, y, DATE, 'AR', 8.8, MUTE)
    y -= 5.6 * mm
    rline(c, MXr, y, ORG, 'AR', 10.0, GREEN)
    y -= 4.6 * mm
    hair(c, MXl, y, MXr, HexColor('#E2E2DE'), 0.6)
    y -= 6.0 * mm
    y = rbullets(c, MXr, y, MW, BULLETS, 'AR', 9.9, 14.8, 4.0 * mm, SAND, BODY)

    y -= 8.0 * mm
    head_ar(c, MXr, y, H_SECTIONS['edu'], GREEN, SAND_LT, 10.8, MXl)
    y -= 7.8 * mm
    rline(c, MXr, y, DEGREE, 'ARB', 11.4, INK)
    rline(c, MXl + 22 * mm, y, GRAD, 'AR', 8.8, MUTE)
    y -= 5.8 * mm
    rline(c, MXr, y, SCHOOL, 'AR', 10.0, GREEN)

    y -= 17 * mm
    head_ar(c, MXr, y, H_SECTIONS['focus'], GREEN, SAND_LT, 10.8, MXl)
    y -= 8.0 * mm
    gapc = 5 * mm
    cw = (MW - 2 * gapc) / 3
    chh = 24 * mm
    for i, (tag, txt) in enumerate(FOCUS):
        cxr = MXr - i * (cw + gapc)
        c.setFillColor(HexColor('#F5F2EC'))
        c.roundRect(cxr - cw, y - chh, cw, chh, 3.0 * mm, stroke=0, fill=1)
        c.setFillColor(SAND)
        c.rect(cxr - 4 * mm - 7 * mm, y - 6.0 * mm, 7 * mm, 0.9, stroke=0, fill=1)
        rline(c, cxr - 4 * mm, y - 10.0 * mm, tag, 'ARB', 7.4, GREEN)
        ty2 = y - 15.6 * mm
        for ln in rwrap(txt, cw - 8 * mm, 'AR', 8.6):
            drawR(c, cxr - 4 * mm, ty2, ln, 'AR', 8.6, BODY)
            ty2 -= 9.6

    rc(c, (MXl + MXr) / 2, 12 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.6, HexColor('#9A9A94'))

    c.showPage()
    c.save()


# =====================================================================
#  B (AR) — header band
# =====================================================================
def build_B(path):
    GREEN = HexColor('#1E4237')
    SAND = HexColor('#C9B79C')
    SAND_LT = HexColor('#E8DFD3')
    GREEN_LT = HexColor('#7FA695')
    INK = HexColor('#1B1B1B')
    BODY = HexColor('#333333')
    MUTE = HexColor('#6B6B6B')
    SAND_CARD = HexColor('#F5F2EC')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')

    BAND = 56 * mm
    c.setFillColor(GREEN)
    c.rect(0, H - BAND, W, BAND, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.rect(0, H - BAND - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)
    c.setFillColor(HexColor('#25503F'))
    p = c.beginPath()
    p.moveTo(0, H)
    p.lineTo(W * 0.30, H)
    p.lineTo(W * 0.22, H - BAND)
    p.lineTo(0, H - BAND)
    p.close()
    c.drawPath(p, stroke=0, fill=1)

    pr = 19 * mm
    pcx = W - 18 * mm - pr
    pcy = H - BAND / 2
    c.setFillColor(HexColor('#FFFFFF'))
    c.circle(pcx, pcy, pr + 2.2, stroke=0, fill=1)
    photo_circle(c, pcx, pcy, pr)

    tx = pcx - pr - 10 * mm     # right edge of the name block
    ny = pcy + 11.5 * mm
    rline(c, tx, ny, NAME, 'ARB', 22, HexColor('#FFFFFF'))
    c.setFillColor(SAND)
    c.rect(tx - 24 * mm, ny - 5.8 * mm, 24 * mm, 0.9, stroke=0, fill=1)
    rline(c, tx, ny - 13.0 * mm, TITLE, 'AR', 10.4, SAND_LT)
    rline(c, tx, ny - 19.4 * mm, FIELD, 'ARB', 9.2, GREEN_LT)

    # contact row
    cy = H - BAND - 9.5 * mm
    rc(c, W / 2, cy, CONTACT_LINE, 'AR', 8.8, BODY, lat='LatoR', lat_size=8.4)

    MXl, MXr = 17 * mm, W - 17 * mm
    MW = MXr - MXl
    y = cy - 13 * mm

    LEFT_W = MW * 0.545          # profile column width (right side)
    RXr = MXr                    # profile text right edge
    SXr = MXl + MW - LEFT_W - 10 * mm   # skills column right edge
    SW = SXr - MXl

    head_ar(c, RXr, y, H_SECTIONS['profile'], GREEN, SAND_LT, 10.6, RXr - LEFT_W)
    head_ar(c, SXr, y, 'المهارات الأساسية', GREEN, SAND_LT, 10.6, MXl)

    y1 = y - 6.8 * mm
    y1 = rpara(c, RXr, y1, LEFT_W, SUMMARY, 'AR', 9.9, 15.0, BODY)

    y2 = y - 6.8 * mm
    for e in EXPERTISE:
        c.setFillColor(SAND)
        c.circle(SXr - 0.6, y2 + 2.6, 1.05, stroke=0, fill=1)
        rline(c, SXr - 4.8, y2, e, 'AR', 9.2, BODY, lat='LatoR')
        y2 -= 11.6

    y = min(y1, y2) - 7.5 * mm

    head_ar(c, MXr, y, H_SECTIONS['exp'], GREEN, SAND_LT, 10.6, MXl)
    y -= 8.6 * mm
    rline(c, MXr, y, ROLE, 'ARB', 12.2, INK)
    rline(c, MXl + 42 * mm, y, DATE, 'AR', 9.0, MUTE)
    y -= 5.8 * mm
    rline(c, MXr, y, ORG, 'AR', 10.2, GREEN)
    y -= 7.0 * mm
    y = rbullets(c, MXr, y, MW, BULLETS, 'AR', 9.9, 14.8, 4.2 * mm, SAND, BODY)

    y -= 9.0 * mm
    head_ar(c, MXr, y, H_SECTIONS['edu'], GREEN, SAND_LT, 10.6, MXl)
    y -= 8.4 * mm
    rline(c, MXr, y, DEGREE, 'ARB', 11.2, INK)
    rline(c, MXl + 22 * mm, y, GRAD, 'AR', 9.0, MUTE)
    y -= 5.8 * mm
    rline(c, MXr, y, SCHOOL, 'AR', 10.2, GREEN)

    y -= 10.0 * mm
    head_ar(c, MXr, y, H_SECTIONS['lang'], GREEN, SAND_LT, 10.6, MXl)
    y -= 8.4 * mm
    lxr = MXr
    for lang, lvl in LANGS:
        w = rline(c, lxr, y, lang, 'ARB', 9.6, INK)
        rline(c, lxr - w - 4, y, '- ' + lvl, 'AR', 9.2, MUTE)
        lxr = lxr - w - 4 - txt_w('- ' + lvl, 'AR', 9.2) - 14 * mm

    rc(c, W / 2, 9 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.6, HexColor('#9A9A94'))

    c.showPage()
    c.save()


# =====================================================================
#  C (AR) — editorial, cream & bronze, narrow rules
# =====================================================================
def build_C(path):
    CREAM = HexColor('#FBF8F3')
    INKG = HexColor('#22372E')
    GREEN = HexColor('#2E4A3E')
    BRONZE = HexColor('#A9834F')
    BRONZE_L = HexColor('#CDB392')
    BODY = HexColor('#3A3A36')
    MUTE = HexColor('#7A756C')
    HAIR = HexColor('#DED5C6')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')
    c.setFillColor(CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 17 * mm
    hair(c, M, H - 11 * mm, W - M, BRONZE_L, 0.9)
    hair(c, M, H - 12.2 * mm, W - M, BRONZE_L, 0.4)
    hair(c, M, 11 * mm, W - M, BRONZE_L, 0.9)
    hair(c, M, 9.8 * mm, W - M, BRONZE_L, 0.4)

    rc(c, W / 2, H - 19 * mm, 'السيرة الذاتية', 'ARB', 8.2, BRONZE)

    pr = 17.5 * mm
    pcy = H - 43 * mm
    c.setFillColor(HexColor('#FFFFFF'))
    c.circle(W / 2, pcy, pr + 1.9 * mm, stroke=0, fill=1)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.8)
    c.circle(W / 2, pcy, pr + 2.9 * mm, stroke=1, fill=0)
    photo_circle(c, W / 2, pcy, pr)

    ny = pcy - pr - 15 * mm
    rc(c, W / 2, ny, NAME, 'ARB', 27, INKG)

    dy = ny - 9.5 * mm
    hair(c, W / 2 - 34 * mm, dy, W / 2 - 3.4 * mm, BRONZE_L, 0.6)
    hair(c, W / 2 + 3.4 * mm, dy, W / 2 + 34 * mm, BRONZE_L, 0.6)
    c.setFillColor(BRONZE)
    p = c.beginPath()
    p.moveTo(W / 2, dy + 1.5)
    p.lineTo(W / 2 + 1.5, dy)
    p.lineTo(W / 2, dy - 1.5)
    p.lineTo(W / 2 - 1.5, dy)
    p.close()
    c.drawPath(p, stroke=0, fill=1)

    rc(c, W / 2, dy - 9.0 * mm, TITLE, 'ARB', 10.2, GREEN)
    rc(c, W / 2, dy - 15.2 * mm, FIELD, 'AR', 11.0, MUTE)
    rc(c, W / 2, dy - 22.2 * mm, f'{CONTACT_AR}      ·      {PHONE}      ·      {EMAIL}',
       'AR', 9.0, BODY, lat='LatoR', lat_size=8.6)

    top = dy - 30 * mm
    MW = W - 2 * M
    RW = MW * 0.605                 # main (right) column width
    MR = W - M                      # main column right edge
    ML = MR - RW                    # main column left edge
    LXR = ML - 10 * mm              # left column right edge
    LX = M                          # left column left edge

    c.setStrokeColor(HAIR)
    c.setLineWidth(0.5)
    c.line(LXR + 5 * mm, 15 * mm, LXR + 5 * mm, top)

    def label(x_right, y, text, left_edge):
        w = rline(c, x_right, y, text, 'ARB', 9.0, BRONZE)
        hair(c, left_edge, y + 2.6, x_right - w - 5, BRONZE_L, 0.5)
        return y

    y = label(MR, top, H_SECTIONS['profile'], ML)
    y -= 6.8 * mm
    y = rpara(c, MR, y, RW, SUMMARY, 'AR', 9.9, 14.8, BODY)
    y -= 12.0 * mm

    label(MR, y, H_SECTIONS['exp'], ML)
    y -= 8.2 * mm
    rline(c, MR, y, ROLE, 'ARB', 13.2, INKG)
    y -= 5.4 * mm
    rline(c, MR, y, ORG, 'AR', 11.4, GREEN)
    y -= 4.6 * mm
    rline(c, MR, y, DATE, 'ARB', 8.4, BRONZE)
    y -= 4.8 * mm
    hair(c, ML, y, MR, HAIR, 0.5)
    y -= 5.6 * mm
    y = rbullets(c, MR, y, RW, BULLETS, 'AR', 9.7, 14.6, 3.4 * mm, BRONZE, BODY)

    # left column
    ry = label(LXR, top, 'المهارات', LX)
    ry -= 6.8 * mm
    for e in EXPERTISE:
        c.setFillColor(BRONZE)
        c.circle(LXR - 0.8, ry + 2.6, 1.05, stroke=0, fill=1)
        rline(c, LXR - 4.8, ry, e, 'AR', 9.3, BODY, lat='LatoR')
        ry -= 12.4

    ry -= 7.0 * mm
    ry = label(LXR, ry, H_SECTIONS['edu'], LX)
    ry -= 7.6 * mm
    rline(c, LXR, ry, DEGREE, 'ARB', 11.4, INKG)
    ry -= 6.0 * mm
    rline(c, LXR, ry, SCHOOL, 'AR', 10.4, GREEN)
    ry -= 5.0 * mm
    rline(c, LXR, ry, GRAD, 'AR', 8.8, BRONZE)

    ry -= 10.0 * mm
    ry = label(LXR, ry, H_SECTIONS['lang'], LX)
    ry -= 7.6 * mm
    for lang, lvl in LANGS:
        rline(c, LXR, ry, lang, 'ARB', 9.8, INKG)
        rline(c, LX, ry, lvl, 'AR', 9.2, MUTE)
        ry -= 12.6

    c.showPage()
    c.save()


# =====================================================================
#  D (AR) — monogram + timeline rail on the right
# =====================================================================
def build_D(path):
    NAVY = HexColor('#1B2A3A')
    WHITE = HexColor('#FFFFFF')
    GREEN = HexColor('#2E4A3E')
    BRONZE = HexColor('#A9834F')
    BRONZE_L = HexColor('#CDB392')
    INKG = HexColor('#1F2A24')
    BODY = HexColor('#333333')
    MUTE = HexColor('#6E6A61')
    LINE = HexColor('#E3DED4')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 16 * mm
    c.setFillColor(GREEN)
    c.rect(0, H - 4.2 * mm, W, 4.2 * mm, stroke=0, fill=1)
    c.setFillColor(BRONZE)
    c.rect(0, H - 5.1 * mm, W, 0.9, stroke=0, fill=1)

    box = 24 * mm
    bx, by = W - M - box, H - 8 * mm - box
    c.setFillColor(GREEN)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.7)
    c.rect(bx + 2.0 * mm, by + 2.0 * mm, box - 4.0 * mm, box - 4.0 * mm, stroke=1, fill=0)
    c.setFont('PF7', 21)
    c.setFillColor(HexColor('#F6F1E8'))
    tw = pdfmetrics.stringWidth('HM', 'PF7', 21)
    c.drawString(bx + box / 2 - tw / 2, by + box / 2 - 7.4, 'HM')

    nxr = bx - 8 * mm
    rline(c, nxr, by + box - 9.0 * mm, NAME, 'ARB', 22, INKG)
    rline(c, nxr, by + box - 16.4 * mm, TITLE, 'ARB', 9.4, GREEN)
    rline(c, nxr, by + box - 22.6 * mm, FIELD, 'AR', 10.6, MUTE)

    ly = by - 5.0 * mm
    rline(c, W - M, ly, f'{CONTACT_AR}   ·   {PHONE}   ·   {EMAIL}', 'AR', 8.8, BODY)

    pw, ph = 27 * mm, 33 * mm
    photo_rounded(c, M, H - 8 * mm - ph, pw, ph, 4.5 * mm)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.8)
    c.roundRect(M - 1.4 * mm, H - 8 * mm - ph - 1.4 * mm, pw + 2.8 * mm, ph + 2.8 * mm, 5.0 * mm,
                stroke=1, fill=0)

    RAIL = W - M - 3.0 * mm
    CXr = W - M - 11.0 * mm
    CW = CXr - M
    top = H - 58 * mm
    c.setStrokeColor(LINE)
    c.setLineWidth(1.0)
    c.line(RAIL, 25 * mm, RAIL, top + 3 * mm)

    def section(y, text):
        c.setFillColor(GREEN)
        c.circle(RAIL, y + 2.0, 2.35, stroke=0, fill=1)
        c.setFillColor(BRONZE)
        c.circle(RAIL, y + 2.0, 0.9, stroke=0, fill=1)
        w = rline(c, CXr, y, text, 'ARB', 9.6, GREEN)
        hair(c, M, y + 2.6, CXr - w - 6, LINE, 0.6)
        return y

    y = section(top, H_SECTIONS['profile'])
    y -= 7.0 * mm
    y = rpara(c, CXr, y, CW, SUMMARY, 'AR', 9.9, 15.0, BODY)

    y -= 12.5 * mm
    y = section(y, H_SECTIONS['exp'])
    y -= 8.0 * mm
    rline(c, CXr, y, ROLE, 'ARB', 12.6, INKG)
    rline(c, M + txt_w(DATE, 'ARB', 8.6), y, DATE, 'ARB', 8.6, BRONZE)
    y -= 5.4 * mm
    rline(c, CXr, y, ORG, 'AR', 11.0, GREEN)
    y -= 6.6 * mm
    for b in BULLETS:
        c.setStrokeColor(BRONZE_L)
        c.setLineWidth(1.1)
        c.rect(CXr - 2.4, y + 1.5, 2.2, 2.2, stroke=1, fill=0)
        lines = rwrap(b, CW - 6.4, 'AR', 9.8)
        for i, ln in enumerate(lines):
            drawR(c, CXr - 6.4, y - i * 14.7, ln, 'AR', 9.8, BODY)
        y -= 14.7 * len(lines) + 4.6 * mm

    y -= 9.0 * mm
    y = section(y, H_SECTIONS['edu'])
    y -= 7.8 * mm
    rline(c, CXr, y, DEGREE, 'ARB', 11.6, INKG)
    rline(c, M + txt_w(GRAD, 'ARB', 8.6), y, GRAD, 'ARB', 8.6, BRONZE)
    y -= 5.4 * mm
    rline(c, CXr, y, SCHOOL, 'AR', 11.0, GREEN)

    y -= 12.5 * mm
    y = section(y, 'المهارات واللغات')
    y -= 7.4 * mm
    ex_top = y
    SHORT = ['تسجيل المبيدات', 'تسجيل الأسمدة', 'ملفات التسجيل', 'الالتزام التنظيمي',
             'التسجيل المستورد والمحلي', 'ضبط المستندات', 'تمثيل لجنة المبيدات']
    half = (len(SHORT) + 1) // 2
    colgap = 7 * mm
    colw = max(txt_w(e, 'AR', 9.7) for e in SHORT) + 7.0
    for i, e in enumerate(SHORT):
        col, row = i // half, i % half
        exr = CXr - col * (colw + colgap)
        ey = ex_top - row * 6.4 * mm
        c.setFillColor(BRONZE_L)
        c.rect(exr - 2.2, ey + 1.5, 1.9, 1.9, stroke=0, fill=1)
        rline(c, exr - 5.0, ey, e, 'AR', 9.7, BODY)

    lxr = CXr - 2 * colw - colgap - 5 * mm
    lyy = ex_top
    for lang, lvl in LANGS:
        w = rline(c, lxr, lyy, lang, 'ARB', 9.9, INKG)
        rline(c, lxr - w - 4, lyy, '- ' + lvl, 'AR', 9.0, MUTE)
        lyy -= 7.6 * mm
    lyy -= 4.6 * mm
    rline(c, lxr, lyy, 'الأدوات', 'ARB', 8.0, BRONZE)
    lyy -= 5.8 * mm
    rline(c, lxr, lyy, 'Excel و Word', 'AR', 9.7, BODY)

    rc(c, W / 2, 11 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.6, HexColor('#A9A296'))
    c.showPage()
    c.save()


# =====================================================================
#  E (AR) — wave header, sand & teal
# =====================================================================
def build_E(path):
    TEAL = HexColor('#14483F')
    TEAL2 = HexColor('#1D5F53')
    TEAL3 = HexColor('#26695C')
    SANDY = HexColor('#C79A63')
    SAND2 = HexColor('#E7D2B4')
    PAPER = HexColor('#FFFDF9')
    MUTED = HexColor('#6E6A61')
    LINE = HexColor('#E4DCCD')
    BODY = HexColor('#333333')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    hh = 62 * mm
    c.setFillColor(TEAL)
    c.rect(0, H - hh, W, hh, stroke=0, fill=1)

    def wave(base_y, amp, phase, color):
        c.setFillColor(color)
        p = c.beginPath()
        p.moveTo(0, base_y + amp * math.sin(phase))
        x = 0
        while x <= W:
            p.lineTo(x, base_y + amp * math.sin((x / W) * math.pi * 2.1 + phase))
            x += 3
        p.lineTo(W, H - hh)
        p.lineTo(0, H - hh)
        p.close()
        c.drawPath(p, stroke=0, fill=1)

    wave(H - hh + 9 * mm, 2.6 * mm, 0.6, TEAL2)
    wave(H - hh + 3 * mm, 2.0 * mm, 2.2, TEAL3)
    c.setFillColor(SANDY)
    c.rect(0, H - hh - 1.5 * mm, W, 1.5 * mm, stroke=0, fill=1)

    pw, ph = 30 * mm, 36 * mm
    px = W - 18 * mm - pw
    py = H - hh / 2 - ph / 2 + 2 * mm
    c.setFillColor(HexColor('#0F3A33'))
    c.roundRect(px - 2.4 * mm, py - 2.4 * mm, pw + 4.8 * mm, ph + 4.8 * mm, 4.2 * mm, stroke=0, fill=1)
    photo_rounded(c, px, py, pw, ph, 3.2 * mm)
    c.setStrokeColor(SANDY)
    c.setLineWidth(0.9)
    c.roundRect(px - 2.4 * mm, py - 2.4 * mm, pw + 4.8 * mm, ph + 4.8 * mm, 4.2 * mm, stroke=1, fill=0)

    nx = px - 11 * mm           # right edge of the name block
    ny = py + ph - 7 * mm
    rline(c, nx, ny, NAME, 'ARB', 21, HexColor('#FFFDF9'))
    hair(c, nx - 30 * mm, ny - 5.6 * mm, nx, SANDY, 1.0)
    rline(c, nx, ny - 12.6 * mm, TITLE, 'AR', 10.2, SAND2)
    rline(c, nx, ny - 18.8 * mm, FIELD, 'ARB', 9.4, HexColor('#9FC0B6'))

    cy = ny - 28.0 * mm
    cxr = nx
    for txt in [CONTACT_AR, PHONE, EMAIL]:
        w = pill(c, cxr, cy, txt, 'AR', 8.2, HexColor('#FFFDF9'), TEAL3, padx=3.0, lat='LatoR')
        cxr -= w + 4 * mm

    M = 18 * mm
    MXr, MXl = W - M, M
    MW = MXr - MXl
    y = H - hh - 14 * mm

    def label(y, text):
        c.setFillColor(SANDY)
        c.rect(MXr - 3.2, y - 0.6, 3.2, 3.2, stroke=0, fill=1)
        w = rline(c, MXr - 6.5, y, text, 'ARB', 9.6, TEAL)
        hair(c, MXl, y + 2.6, MXr - 6.5 - w - 5, LINE, 0.6)
        return y

    label(y, H_SECTIONS['profile'])
    y -= 7.0 * mm
    y = rpara(c, MXr, y, MW, SUMMARY, 'AR', 10.1, 15.4, BODY)
    y -= 10.0 * mm

    label(y, H_SECTIONS['exp'])
    y -= 8.0 * mm
    rline(c, MXr, y, ROLE, 'ARB', 12.4, HexColor('#16302A'))
    rline(c, MXl + 40 * mm, y, DATE, 'ARB', 8.6, SANDY)
    y -= 5.6 * mm
    rline(c, MXr, y, ORG, 'AR', 11.4, TEAL2)
    y -= 6.8 * mm
    y = rbullets(c, MXr, y, MW, BULLETS, 'AR', 9.9, 14.9, 3.4 * mm, SANDY, BODY)

    y -= 6.0 * mm
    label(y, H_SECTIONS['edu'])
    y -= 7.8 * mm
    rline(c, MXr, y, DEGREE, 'ARB', 11.4, HexColor('#16302A'))
    rline(c, MXl + 22 * mm, y, GRAD, 'ARB', 8.6, SANDY)
    y -= 5.6 * mm
    rline(c, MXr, y, SCHOOL, 'AR', 11.4, TEAL2)

    y -= 12 * mm
    label(y, H_SECTIONS['focus'])
    y -= 7.6 * mm
    gapc = 5 * mm
    cw = (MW - 2 * gapc) / 3
    chh = 20 * mm
    for i, (tag, txt) in enumerate(FOCUS):
        cxr = MXr - i * (cw + gapc)
        c.setFillColor(HexColor('#F5EFE3'))
        c.roundRect(cxr - cw, y - chh, cw, chh, 3.0 * mm, stroke=0, fill=1)
        c.setFillColor(SANDY)
        c.rect(cxr - 4 * mm - 7 * mm, y - 6.0 * mm, 7 * mm, 0.9, stroke=0, fill=1)
        rline(c, cxr - 4 * mm, y - 9.6 * mm, tag, 'ARB', 7.6, TEAL)
        ty2 = y - 14.8 * mm
        for ln in rwrap(txt, cw - 8 * mm, 'AR', 8.4):
            drawR(c, cxr - 4 * mm, ty2, ln, 'AR', 8.4, BODY)
            ty2 -= 9.2

    fy = 52 * mm
    c.setFillColor(HexColor('#F4EEE2'))
    c.rect(0, 0, W, fy, stroke=0, fill=1)
    c.setFillColor(SANDY)
    c.rect(0, fy, W, 1.1 * mm, stroke=0, fill=1)

    rline(c, MXr, fy - 9.0 * mm, 'المهارات', 'ARB', 8.8, TEAL)
    px2 = MXr
    py2 = fy - 16.2 * mm
    for e in EXPERTISE:
        w = txt_w(e, 'AR', 8.0) + 5.0 * mm
        if px2 - w < MXl:
            px2 = MXr
            py2 -= 6.4 * mm
        pill(c, px2, py2, e, 'AR', 8.0, TEAL, HexColor('#EADFCC'), padx=2.2, pady=1.3, lat='LatoR')
        px2 -= w + 2.6 * mm

    rline(c, MXr, 13.2 * mm, H_SECTIONS['lang'], 'ARB', 8.8, TEAL)
    # two language pairs, laid out from the right and measured so nothing clips
    probe = canvas.Canvas('/dev/null', pagesize=A4)
    cells = []
    for lang, lvl in LANGS:
        item = f'{lang} - {lvl}'
        cells.append(item)
    widths = [txt_w(i, 'AR', 9.2) + 10 * mm for i in cells]
    cursor = MXr - 28 * mm
    for item, w in zip(cells, widths):
        cursor -= w
        drawR(c, cursor + w, 13.2 * mm, item, 'AR', 9.2, HexColor('#16302A'))
        cursor -= 4 * mm

    rc(c, W / 2, 5.8 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.4, HexColor('#A79F90'))
    c.showPage()
    c.save()


# =====================================================================
#  F (AR) — bold typographic
# =====================================================================
def build_F(path):
    CREAM = HexColor('#FAF7F1')
    OLIVE = HexColor('#3E4A2E')
    OLIVE2 = HexColor('#6B7A55')
    CLAY = HexColor('#B4674A')
    INK = HexColor('#20241C')
    MUTED = HexColor('#77726A')
    LINE = HexColor('#DCD6C8')
    BODY = HexColor('#333333')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')
    c.setFillColor(CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 20 * mm
    MXr, MXl = W - M, M
    MW = MXr - MXl

    rline(c, MXr, H - 16 * mm, 'السيرة الذاتية', 'ARB', 8.2, CLAY)
    hair(c, MXr - MW * 0.48, H - 19 * mm, MXr, LINE, 0.8)

    ny = H - 33 * mm
    rline(c, MXr, ny, NAME, 'ARB', 42, OLIVE)
    ny -= 15.0 * mm
    rline(c, MXr, ny, FIELD, 'AR', 13.4, OLIVE2)
    hair(c, MXl, ny - 3.4 * mm, MXr, LINE, 0.8)

    pw = 26 * mm
    phh = pw * 1.18
    photo_rounded(c, MXl, H - 21 * mm - phh, pw, phh, 1.6 * mm)
    c.setStrokeColor(CLAY)
    c.setLineWidth(0.8)
    c.rect(MXl - 1.6 * mm, H - 21 * mm - phh - 1.6 * mm, pw + 3.2 * mm, phh + 3.2 * mm, stroke=1, fill=0)

    cy = H - 21 * mm - phh - 7.6 * mm
    rline(c, MXl + pw, cy, f'{CONTACT_AR}  ·  {PHONE}', 'AR', 8.2, INK, lat='LatoR', lat_size=7.8)
    rline(c, MXl + pw, cy - 4.8 * mm, EMAIL, 'LatoR', 7.8, INK)

    y = H - 76 * mm

    def label(y, text):
        w = rline(c, MXr, y, text, 'ARB', 9.6, OLIVE)
        return y

    hair(c, MXl, y + 5.0 * mm, MXr, OLIVE, 1.2)
    label(y, H_SECTIONS['profile'])
    y -= 7.0 * mm
    y = rpara(c, MXr, y, MW * 0.94, SUMMARY, 'AR', 9.9, 15.2, BODY)
    y -= 12.0 * mm

    label(y, H_SECTIONS['exp'])
    y -= 8.2 * mm
    rline(c, MXr, y, ROLE, 'ARB', 14.0, INK)
    rline(c, MXl + 40 * mm, y, DATE, 'ARB', 8.8, CLAY)
    y -= 5.8 * mm
    rline(c, MXr, y, ORG, 'AR', 11.6, OLIVE2)
    y -= 6.6 * mm
    y = rbullets(c, MXr, y, MW, BULLETS, 'AR', 9.9, 15.0, 4.0 * mm, CLAY, BODY)

    y -= 9.0 * mm
    label(y, H_SECTIONS['edu'])
    y -= 7.6 * mm
    rline(c, MXr, y, DEGREE, 'ARB', 12.4, INK)
    rline(c, MXl + 22 * mm, y, GRAD, 'ARB', 8.8, CLAY)
    y -= 5.8 * mm
    rline(c, MXr, y, SCHOOL, 'AR', 11.6, OLIVE2)

    fy = 21 * mm
    hair(c, MXl, fy + 26 * mm, MXr, LINE, 0.8)
    rline(c, MXr, fy + 20 * mm, 'المهارات', 'ARB', 8.8, OLIVE)
    halfw = MW * 0.56
    colw = halfw / 2
    for i, e in enumerate(EXPERTISE):
        col, row = i % 2, i // 2
        exr = MXr - col * colw
        ey = fy + 13.6 * mm - row * 5.2 * mm
        c.setFillColor(CLAY)
        c.circle(exr - 0.8, ey + 2.2, 1.0, stroke=0, fill=1)
        rline(c, exr - 4.4, ey, e, 'AR', 9.2, BODY, lat='LatoR')

    lxr = MXr - halfw - 6 * mm
    rline(c, lxr, fy + 20 * mm, H_SECTIONS['lang'], 'ARB', 8.8, OLIVE)
    for i, (lang, lvl) in enumerate(LANGS):
        yy = fy + 13.6 * mm - i * 5.6 * mm
        w = rline(c, lxr, yy, lang, 'ARB', 9.4, INK)
        rline(c, lxr - w - 4, yy, '- ' + lvl, 'AR', 9.2, MUTED)

    rc(c, W / 2, 9 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.4, HexColor('#A9A39A'))
    c.showPage()
    c.save()


# =====================================================================
#  G (AR) — navy monogram, split header, rail on the right
# =====================================================================
def build_G(path):
    NAVY = HexColor('#1B2A3A')
    NAVY2 = HexColor('#2C4358')
    GOLD = HexColor('#C0A062')
    GOLD_L = HexColor('#E4D3A8')
    INK = HexColor('#1A2530')
    MUTED = HexColor('#6C7680')
    LINE = HexColor('#DEE3E7')
    BODY = HexColor('#333333')
    PANEL = HexColor('#F4F6F8')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')

    hh = 54 * mm
    c.setFillColor(NAVY)
    c.rect(W * 0.38, H - hh, W * 0.62, hh, stroke=0, fill=1)
    c.setFillColor(NAVY2)
    c.rect(0, H - hh, W * 0.38, hh, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.rect(0, H - hh - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)

    pr = 17.5 * mm
    pcx, pcy = W * 0.38, H - hh / 2
    c.setFillColor(NAVY)
    c.circle(pcx, pcy, pr + 2.0 * mm, stroke=0, fill=1)
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.2)
    c.circle(pcx, pcy, pr + 2.0 * mm, stroke=1, fill=0)
    photo_circle(c, pcx, pcy, pr)

    nxr = W - 18 * mm
    rline(c, nxr, pcy + 10.0 * mm, NAME, 'ARB', 21, HexColor('#F7F4EC'))
    rline(c, nxr, pcy + 2.4 * mm, TITLE, 'AR', 9.6, GOLD_L)
    rline(c, nxr, pcy - 3.4 * mm, FIELD, 'ARB', 9.2, HexColor('#93A7B8'))

    lx = 16 * mm
    ly = pcy + 9.0 * mm
    for txt in [CONTACT_AR, PHONE, EMAIL]:
        rline(c, lx + txt_w(txt, 'AR', 8.6, 'LatoR', 8.4), ly, txt, 'AR', 8.6,
              HexColor('#E9EEF3'), lat='LatoR', lat_size=8.4)
        ly -= 5.4 * mm

    M = 16 * mm
    TXr = W - M - 4.0 * mm
    MXl = M
    MW = TXr - MXl
    top = H - hh - 12 * mm

    c.setStrokeColor(LINE)
    c.setLineWidth(1.0)
    c.line(W - M - 1.2 * mm, 22 * mm, W - M - 1.2 * mm, top + 2 * mm)

    def label(y, text):
        c.setFillColor(GOLD)
        c.circle(W - M - 1.2 * mm, y + 2.2, 2.1, stroke=0, fill=1)
        c.setFillColor(NAVY)
        c.circle(W - M - 1.2 * mm, y + 2.2, 0.9, stroke=0, fill=1)
        w = rline(c, TXr, y, text, 'ARB', 9.6, NAVY)
        hair(c, MXl, y + 2.4, TXr - w - 6, LINE, 0.6)
        return y

    y = label(top, H_SECTIONS['profile'])
    y -= 7.0 * mm
    y = rpara(c, TXr, y, MW, SUMMARY, 'AR', 9.9, 15.0, BODY)
    y -= 13.5 * mm

    y = label(y, H_SECTIONS['exp'])
    y -= 8.0 * mm
    rline(c, TXr, y, ROLE, 'ARB', 12.2, INK)
    rline(c, MXl + txt_w(DATE, 'ARB', 8.6), y, DATE, 'ARB', 8.6, GOLD)
    y -= 5.6 * mm
    rline(c, TXr, y, ORG, 'AR', 11.4, NAVY2)
    y -= 6.8 * mm
    y = rbullets(c, TXr, y, MW, BULLETS, 'AR', 9.8, 14.9, 4.0 * mm, GOLD, BODY)

    y -= 9.0 * mm
    y = label(y, H_SECTIONS['edu'])
    y -= 8.0 * mm
    rline(c, TXr, y, DEGREE, 'ARB', 11.4, INK)
    rline(c, MXl + txt_w(GRAD, 'ARB', 8.6), y, GRAD, 'ARB', 8.6, GOLD)
    y -= 5.6 * mm
    rline(c, TXr, y, SCHOOL, 'AR', 11.4, NAVY2)

    py = 22 * mm
    ph = 40 * mm
    c.setFillColor(PANEL)
    c.rect(M, py, W - 2 * M, ph, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.rect(M, py + ph - 0.8, W - 2 * M, 0.8, stroke=0, fill=1)

    rline(c, W - M - 6 * mm, py + ph - 8.6 * mm, 'المهارات', 'ARB', 8.8, NAVY)
    colw = (W - 2 * M) * 0.30
    for i, e in enumerate(EXPERTISE):
        col, row = i % 2, i // 2
        exr = W - M - 6 * mm - col * colw
        ey = py + ph - 15.4 * mm - row * 5.6 * mm
        c.setFillColor(GOLD)
        c.rect(exr - 1.6, ey + 1.5, 1.6, 1.6, stroke=0, fill=1)
        rline(c, exr - 4.6, ey, e, 'AR', 9.2, BODY, lat='LatoR')

    lxr = W - M - 6 * mm - 2 * colw - 4 * mm
    rline(c, lxr, py + ph - 8.6 * mm, H_SECTIONS['lang'], 'ARB', 8.8, NAVY)
    for i, (lang, lvl) in enumerate(LANGS):
        yy = py + ph - 15.4 * mm - i * 5.8 * mm
        w = rline(c, lxr, yy, lang, 'ARB', 9.4, INK)
        rline(c, lxr - w - 4, yy, '- ' + lvl, 'AR', 9.2, MUTED)

    rc(c, W / 2, 11 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.6, HexColor('#A5ADB4'))
    c.showPage()
    c.save()


# =====================================================================
#  H (AR) — vertical name rail on the right edge
# =====================================================================
def build_H(path):
    PLUM = HexColor('#3B2A3F')
    PLUM2 = HexColor('#5B4262')
    SAGE = HexColor('#7E9C8A')
    BLUSH = HexColor('#D9B8B0')
    PAPER = HexColor('#FBFAF8')
    INK = HexColor('#241D27')
    MUTED = HexColor('#736A74')
    LINE = HexColor('#E3DEE1')
    BODY = HexColor('#333333')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('هاجر محمود - السيرة الذاتية')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    RAIL = 20 * mm
    c.setFillColor(PLUM)
    c.rect(W - RAIL, 0, RAIL, H, stroke=0, fill=1)
    c.setFillColor(BLUSH)
    c.rect(W - RAIL - 0.9 * mm, 0, 0.9 * mm, H, stroke=0, fill=1)

    c.saveState()
    c.translate(W - RAIL / 2, H / 2)
    c.rotate(90)
    rc(c, 0, -3.0, 'هاجر محمود', 'ARB', 14.0, HexColor('#F6F1EE'))
    c.restoreState()

    Xr = W - RAIL - 12 * mm
    MW = Xr - 15 * mm

    pw, phh = 26 * mm, 30 * mm
    photo_rounded(c, 15 * mm, H - 15 * mm - 30 * mm, pw, phh, 2.0 * mm)
    c.setStrokeColor(BLUSH)
    c.setLineWidth(0.8)
    c.rect(15 * mm - 1.2 * mm, H - 15 * mm - 30 * mm - 1.2 * mm, pw + 2.4 * mm, phh + 2.4 * mm,
           stroke=1, fill=0)

    ny = H - 24 * mm
    rline(c, Xr, ny, NAME, 'ARB', 28, INK)
    rline(c, Xr, ny - 8.4 * mm, TITLE, 'ARB', 9.4, PLUM2)
    rline(c, Xr, ny - 14.8 * mm, FIELD, 'AR', 12.0, SAGE)

    cy = ny - 22.0 * mm
    rline(c, Xr, cy, f'{CONTACT_AR}   ·   {PHONE}   ·   {EMAIL}', 'AR', 8.8, MUTED, lat='LatoR', lat_size=8.4)
    hair(c, 15 * mm, cy - 4.8 * mm, Xr, LINE, 0.8)

    top = cy - 12 * mm
    main_w = MW * 0.60
    main_r = Xr
    side_r = Xr - main_w - 9 * mm
    side_w = side_r - 15 * mm

    def label(x_right, y, text, left_edge):
        w = rline(c, x_right, y, text, 'ARB', 9.0, PLUM)
        hair(c, left_edge, y - 2.6 * mm, x_right, LINE, 0.6)
        return y

    y = label(main_r, top, H_SECTIONS['profile'], main_r - main_w)
    y -= 7.0 * mm
    y = rpara(c, main_r, y, main_w, SUMMARY, 'AR', 9.7, 14.8, BODY)

    y -= 12.0 * mm
    y = label(main_r, y, H_SECTIONS['exp'], main_r - main_w)
    y -= 8.0 * mm
    rline(c, main_r, y, ROLE, 'ARB', 11.8, INK)
    y -= 5.4 * mm
    rline(c, main_r, y, ORG, 'AR', 11.2, PLUM2)
    y -= 4.6 * mm
    rline(c, main_r, y, DATE, 'ARB', 8.2, BLUSH)
    y -= 5.4 * mm
    y = rbullets(c, main_r, y, main_w, BULLETS, 'AR', 9.4, 14.4, 3.4 * mm, BLUSH, BODY)

    ry = label(side_r, top, 'المهارات', 15 * mm)
    ry -= 7.0 * mm
    for e in EXPERTISE:
        c.setFillColor(BLUSH)
        c.circle(side_r - 0.8, ry + 2.6, 1.05, stroke=0, fill=1)
        for k, ln in enumerate(rwrap(e, side_w - 4.6, 'AR', 9.2)):
            drawR(c, side_r - 4.8, ry - k * 11.8, ln, 'AR', 9.2, BODY)
            ry -= 0
        ry -= 11.8 * max(1, len(rwrap(e, side_w - 4.6, 'AR', 9.2))) + 2.4 * mm

    ry -= 9.0 * mm
    ry = label(side_r, ry, H_SECTIONS['edu'], 15 * mm)
    ry -= 7.2 * mm
    rline(c, side_r, ry, DEGREE, 'ARB', 10.6, INK)
    ry -= 5.0 * mm
    for ln in rwrap(SCHOOL, side_w, 'AR', 10.8):
        drawR(c, side_r, ry, ln, 'AR', 10.8, PLUM2)
        ry -= 5.2 * mm
    rline(c, side_r, ry, GRAD, 'ARB', 8.6, MUTED)

    ry -= 14.0 * mm
    ry = label(side_r, ry, H_SECTIONS['lang'], 15 * mm)
    ry -= 7.4 * mm
    for lang, lvl in LANGS:
        w = rline(c, side_r, ry, lang, 'ARB', 9.4, INK)
        rline(c, 15 * mm, ry, lvl, 'AR', 9.0, MUTED)
        ry -= 7.0 * mm

    # bottom band: registration focus
    band_top = 64 * mm
    c.setFillColor(HexColor('#F3EFF2'))
    c.rect(0, 0, W - RAIL - 0.9 * mm, band_top, stroke=0, fill=1)
    c.setFillColor(PLUM)
    c.rect(0, band_top, W - RAIL - 0.9 * mm, 0.9 * mm, stroke=0, fill=1)

    rline(c, Xr, band_top - 12 * mm, H_SECTIONS['focus'], 'ARB', 8.8, PLUM)
    gapc = 5 * mm
    cw = (MW - 2 * gapc) / 3
    for i, (tag, txt) in enumerate(FOCUS):
        fxr = Xr - i * (cw + gapc)
        c.setFillColor(HexColor('#FFFFFF'))
        c.roundRect(fxr - cw, band_top - 46 * mm, cw, 22 * mm, 2.4 * mm, stroke=0, fill=1)
        c.setFillColor(BLUSH)
        c.rect(fxr - 3.6 * mm - 6 * mm, band_top - 33.0 * mm, 6 * mm, 0.8, stroke=0, fill=1)
        rline(c, fxr - 3.6 * mm, band_top - 37.6 * mm, tag, 'ARB', 7.4, PLUM2)
        ty = band_top - 43.0 * mm
        for ln in rwrap(txt, cw - 7.2 * mm, 'AR', 8.4):
            drawR(c, fxr - 3.6 * mm, ty, ln, 'AR', 8.4, BODY)
            ty -= 9.0

    rc(c, (15 * mm + Xr) / 2, 8 * mm, 'التوصيات متاحة عند الطلب', 'AR', 7.4, HexColor('#A9A2AA'))
    c.showPage()
    c.save()


if __name__ == '__main__':
    for letter, fn in [('A', build_A), ('B', build_B), ('C', build_C), ('D', build_D),
                       ('E', build_E), ('F', build_F), ('G', build_G), ('H', build_H)]:
        out = os.path.join(BASE, f'Hagar_Mahmoud_CV_AR_{letter}.pdf')
        fn(out)
        print('built', out)
