"""
Four more CV designs (E–H) for Hagar Mahmoud, all from the same content.

  E — Wave header      : soft wave/dune graphics, sand + teal, rounded photo card
  F — Bold typographic : huge stacked name, cream + olive, indented body (very ATS-safe)
  G — Navy monogram    : header split in two tones, initial medallion, thin timeline column
  H — Vertical name rail: rotated name strip on the left edge, dense two-column layout

Run:  python3 build_pdf_cv_more.py
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw
import os
import math

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

pdfmetrics.registerFont(TTFont('Lato',   os.path.join(F, 'Lato-300.ttf')))
pdfmetrics.registerFont(TTFont('LatoR',  os.path.join(F, 'Lato-400.ttf')))
pdfmetrics.registerFont(TTFont('LatoBd', os.path.join(F, 'Lato-700.ttf')))
pdfmetrics.registerFont(TTFont('LatoBk', os.path.join(F, 'Lato-900.ttf')))
pdfmetrics.registerFont(TTFont('PF',     os.path.join(F, 'PF-400.ttf')))
pdfmetrics.registerFont(TTFont('PF6',    os.path.join(F, 'PF-600.ttf')))
pdfmetrics.registerFont(TTFont('PF7',    os.path.join(F, 'PF-700.ttf')))
pdfmetrics.registerFont(TTFont('PFi',    os.path.join(F, 'PF-400i.ttf')))
pdfmetrics.registerFont(TTFont('CG',     os.path.join(F, 'CG-400.ttf')))
pdfmetrics.registerFont(TTFont('CG6',    os.path.join(F, 'CG-600.ttf')))
pdfmetrics.registerFont(TTFont('CGi',    os.path.join(F, 'CG-400i.ttf')))

W, H = A4

# ---------------- content ----------------
NAME_F, NAME_L = 'HAGAR', 'MAHMOUD'
FULL_NAME = 'HAGAR MAHMOUD'
TITLE = 'Regulatory Affairs & Registration Specialist'
FIELD = 'Agricultural Pesticides & Fertilizers'
CONTACT = ['Giza, Egypt', '+20 101 993 1627', 'eng.hagar4444@gmail.com']
SUMMARY = (
    'Agriculture graduate with hands-on experience in Regulatory Affairs and registration of agricultural '
    'pesticides and fertilizers. Proven track record in representing multiple companies before the '
    'Agricultural Pesticides Committee, preparing and reviewing comprehensive registration dossiers, and '
    'managing regulatory compliance for both imported and locally manufactured agricultural products.'
)
EXPERTISE = [
    'Pesticide Registration', 'Fertilizer Registration', 'Registration Dossiers', 'Regulatory Compliance',
    'Imported & Local Registration', 'Document Control', 'Committee Representation', 'MS Excel & MS Word',
]
ROLE = 'Regulatory Affairs & Registration Specialist'
ORG = 'El Saad Office for Fertilizer & Pesticide Registration'
DATE = '2023 – Present'
BULLETS = [
    'Represent multiple agricultural companies in regulatory affairs and registration processes for '
    'agricultural pesticides and fertilizers.',
    'Act as an official representative for clients before the Agricultural Pesticides Committee, ensuring '
    'smooth communication and regulatory alignment.',
    'Prepare, review and submit complete technical and administrative registration dossiers in accordance '
    'with national regulatory requirements.',
    'Manage end-to-end registration procedures for both imported and locally manufactured pesticide products.',
    'Coordinate with regulatory authorities, international and local suppliers, and clients to fulfill '
    'submission requirements and resolve inquiries.',
    'Monitor ongoing registration statuses and maintain accurate, up-to-date regulatory records and '
    'document control logs.',
]
DEGREE = 'Bachelor of Agriculture'
SCHOOL = 'Faculty of Agriculture, Ain Shams University'
GRAD = '2023'
LANGS = [('Arabic', 'Native'), ('English', 'Intermediate')]


# ---------------- helpers ----------------
def wrap(text, font, size, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tracked(c, x, y, text, font, size, color, tracking=0.0, align='left'):
    total = sum(pdfmetrics.stringWidth(ch, font, size) + tracking for ch in text) - (tracking if text else 0)
    if align == 'center':
        x -= total / 2.0
    elif align == 'right':
        x -= total
    c.setFont(font, size)
    c.setFillColor(color)
    cx = x
    for ch in text:
        c.drawString(cx, y, ch)
        cx += pdfmetrics.stringWidth(ch, font, size) + tracking
    return total


def para(c, text, x, y, maxw, font, size, leading, color):
    lines = wrap(text, font, size, maxw)
    c.setFillColor(color)
    c.setFont(font, size)
    for i, ln in enumerate(lines):
        c.drawString(x, y - i * leading, ln)
    return y - len(lines) * leading


def hair(c, x1, y, x2, color, lw=0.6, dash=None):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    if dash:
        c.setDash(dash)
    c.line(x1, y, x2, y)
    if dash:
        c.setDash()


def photo_circle(c, cx, cy, r, path=None):
    path = path or os.path.join(AS, 'portrait.png')
    size = int(r * 6)
    im = PILImage.open(path).convert('RGBA').resize((size, size), PILImage.LANCZOS)
    tmp = f'/tmp/pc_{os.getpid()}_{int(cx)}_{int(cy)}_{int(r)}.png'
    im.save(tmp)
    c.drawImage(tmp, cx - r, cy - r, width=r * 2, height=r * 2, mask='auto')


def photo_rounded(c, path_src, x, y, w, h, radius):
    """Rounded-corner portrait fitted to a w×h box, `x`,`y` = lower-left."""
    S = 3
    iw, ih = int(w * S), int(h * S)
    im = PILImage.open(path_src).convert('RGB')
    tw, th = im.size
    target = w / h
    if tw / th > target:
        cw, ch = th * target, th
    else:
        cw, ch = tw, tw / target
    left = (tw - cw) / 2
    top = (th - ch) * 0.30
    im = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((iw, ih), PILImage.LANCZOS).convert('RGBA')
    mask = PILImage.new('L', (iw, ih), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw - 1, ih - 1], radius=radius * S, fill=255)
    out = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    out.paste(im, (0, 0))
    out.putalpha(mask)
    tmp = f'/tmp/pr_{os.getpid()}_{int(x)}_{int(y)}_{int(w)}.png'
    out.save(tmp)
    c.drawImage(tmp, x, y, width=w, height=h, mask='auto')


def pill(c, x, y, text, font='LatoBd', size=7.4, pad=(2.6, 1.5), fg=None, bg=None, r=None):
    """Draw a small rounded pill around `text`; y = baseline-ish. Returns width."""
    tw = pdfmetrics.stringWidth(text, font, size)
    wpt = tw + pad[0] * 2 * mm
    hpt = size + pad[1] * 2 * mm
    r = r if r is not None else hpt / 2
    c.setFillColor(bg)
    c.roundRect(x, y - pad[1] * mm - 1.2, wpt, hpt, r, stroke=0, fill=1)
    c.setFont(font, size)
    c.setFillColor(fg)
    c.drawString(x + pad[0] * mm, y, text)
    return wpt


def bullets(c, x, y, maxw, items, font='LatoR', size=9.6, leading=14.0, gap=2.6 * mm,
            color=None, dot=None, dot_r=1.1):
    color = color or BODY
    dot = dot or BRONZE
    for b in items:
        c.setFillColor(dot)
        c.circle(x + dot_r, y + 2.5, dot_r, stroke=0, fill=1)
        lines = wrap(b, font, size, maxw - 5.4)
        c.setFont(font, size)
        c.setFillColor(color)
        for i, ln in enumerate(lines):
            c.drawString(x + 5.4, y - i * leading, ln)
        y -= leading * len(lines) + gap
    return y


# ---------------- palette shared ----------------
BODY = HexColor('#3A3A36')


# =====================================================================
#  E — wave header, sand & teal
# =====================================================================
def build_E(path):
    TEAL   = HexColor('#14483F')
    TEAL2  = HexColor('#1D5F53')
    SANDY  = HexColor('#C79A63')
    SAND2  = HexColor('#E7D2B4')
    PAPER  = HexColor('#FFFDF9')
    MUTED  = HexColor('#6E6A61')
    LINE   = HexColor('#E4DCCD')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # ---- wave header ----
    hh = 62 * mm
    c.setFillColor(TEAL)
    c.rect(0, H - hh, W, hh, stroke=0, fill=1)

    # soft dune waves at the bottom of the band
    def wave(base_y, amp, phase, color):
        """Fills the area between a sine curve and the bottom of the header band."""
        c.setFillColor(color)
        p = c.beginPath()
        x = 0
        step = 3
        p.moveTo(0, base_y + amp * math.sin(phase))
        while x <= W:
            yy = base_y + amp * math.sin((x / W) * math.pi * 2.1 + phase)
            p.lineTo(x, yy)
            x += step
        p.lineTo(W, H - hh)
        p.lineTo(0, H - hh)
        p.close()
        c.drawPath(p, stroke=0, fill=1)

    wave(H - hh + 9 * mm, 2.6 * mm, 0.6, TEAL2)
    wave(H - hh + 3 * mm, 2.0 * mm, 2.2, HexColor('#26695C'))

    # sand ribbon
    c.setFillColor(SANDY)
    c.rect(0, H - hh - 1.5 * mm, W, 1.5 * mm, stroke=0, fill=1)

    # ---- photo card ----
    pw, ph = 30 * mm, 36 * mm
    px, py = 18 * mm, H - hh / 2 - ph / 2 + 2 * mm
    c.setFillColor(HexColor('#0F3A33'))
    c.roundRect(px - 2.4 * mm, py - 2.4 * mm, pw + 4.8 * mm, ph + 4.8 * mm, 4.2 * mm, stroke=0, fill=1)
    photo_rounded(c, os.path.join(AS, 'portrait.png'), px, py, pw, ph, 3.2 * mm)
    c.setStrokeColor(SANDY)
    c.setLineWidth(0.9)
    c.roundRect(px - 2.4 * mm, py - 2.4 * mm, pw + 4.8 * mm, ph + 4.8 * mm, 4.2 * mm, stroke=1, fill=0)

    # ---- name ----
    nx = px + pw + 11 * mm
    ny = py + ph - 6 * mm
    tracked(c, nx, ny, 'HAGAR MAHMOUD', 'LatoBd', 19, HexColor('#FFFDF9'), 3.0)
    hair(c, nx, ny - 5.4 * mm, nx + 30 * mm, SANDY, 1.0)
    c.setFont('LatoR', 10.0)
    c.setFillColor(SAND2)
    c.drawString(nx, ny - 12.0 * mm, TITLE)
    c.setFont('Lato', 9.4)
    c.setFillColor(HexColor('#9FC0B6'))
    c.drawString(nx, ny - 18.2 * mm, FIELD)

    # contact pills inside the band
    cy = ny - 27.5 * mm
    cx = nx
    for txt in CONTACT:
        wpt = pill(c, cx, cy, txt, fg=HexColor('#FFFDF9'), bg=HexColor('#26695C'))
        cx += wpt + 4 * mm

    # ---- body ----
    M = 18 * mm
    MW = W - 2 * M

    y = H - hh - 14 * mm

    # section label with small sand square
    def label(y, text, x=M, right=None):
        c.setFillColor(SANDY)
        c.rect(x, y - 0.6, 3.2, 3.2, stroke=0, fill=1)
        tracked(c, x + 6.5, y, text.upper(), 'LatoBd', 9.2, TEAL, 2.4)
        tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 9.2) + 2.4 for ch in text.upper())
        hair(c, x + 6.5 + tw + 5, y + 2.4, right or (W - M), LINE, 0.6)
        return y

    label(y, 'Profile')
    y -= 6.8 * mm
    y = para(c, SUMMARY, M, y, MW, 'LatoR', 10.1, 15.4, BODY)
    y -= 13.0 * mm

    label(y, 'Professional Experience')
    y -= 7.6 * mm
    c.setFont('LatoBd', 12.0)
    c.setFillColor(HexColor('#16302A'))
    c.drawString(M, y, ROLE)
    c.setFont('LatoBd', 8.4)
    c.setFillColor(SANDY)
    c.drawRightString(W - M, y, DATE)
    y -= 4.9 * mm
    c.setFont('CGi', 12.0)
    c.setFillColor(TEAL2)
    c.drawString(M, y, ORG)
    y -= 6.6 * mm
    y = bullets(c, M, y, MW, BULLETS, size=9.9, leading=14.9, gap=3.6 * mm, dot=SANDY)
    y -= 8.0 * mm

    label(y, 'Education')
    y -= 7.4 * mm
    c.setFont('LatoBd', 11.0)
    c.setFillColor(HexColor('#16302A'))
    c.drawString(M, y, DEGREE)
    c.setFont('LatoBd', 8.4)
    c.setFillColor(SANDY)
    c.drawRightString(W - M, y, GRAD)
    y -= 4.9 * mm
    c.setFont('CGi', 12.0)
    c.setFillColor(TEAL2)
    c.drawString(M, y, SCHOOL)

    # ---- registration focus cards ----
    y -= 17 * mm
    label(y, 'Registration Focus')
    y -= 8.0 * mm
    cards = [('Scope', 'Pesticides & fertilizers'),
             ('Products', 'Imported & local manufacture'),
             ('Authority', 'Agricultural Pesticides Committee')]
    gapc = 5 * mm
    cw = (MW - 2 * gapc) / 3
    chh = 24 * mm
    for i, (tag, txt) in enumerate(cards):
        cx = M + i * (cw + gapc)
        c.setFillColor(HexColor('#F5EFE3'))
        c.roundRect(cx, y - chh, cw, chh, 3.0 * mm, stroke=0, fill=1)
        c.setFillColor(SANDY)
        c.rect(cx + 4 * mm, y - 6.0 * mm, 7 * mm, 0.9, stroke=0, fill=1)
        tracked(c, cx + 4 * mm, y - 10.0 * mm, tag.upper(), 'LatoBd', 7.0, TEAL, 1.8)
        ty = y - 15.4 * mm
        for ln in wrap(txt, 'LatoR', 8.6, cw - 8 * mm):
            c.setFont('LatoR', 8.6)
            c.setFillColor(BODY)
            c.drawString(cx + 4 * mm, ty, ln)
            ty -= 9.4

    # ---- expertise pills + languages footer band ----
    fy = 50 * mm
    c.setFillColor(HexColor('#F4EEE2'))
    c.rect(0, 0, W, fy, stroke=0, fill=1)
    c.setFillColor(SANDY)
    c.rect(0, fy, W, 1.1 * mm, stroke=0, fill=1)

    c.setFont('LatoBd', 8.2)
    c.setFillColor(TEAL)
    tracked(c, M, fy - 9.5 * mm, 'EXPERTISE', 'LatoBd', 8.4, TEAL, 2.4)

    px2 = M
    py2 = fy - 16.5 * mm
    for e in EXPERTISE:
        wpt = pdfmetrics.stringWidth(e, 'LatoR', 8.4) + 6 * mm
        if px2 + wpt > W - M:
            px2 = M
            py2 -= 6.6 * mm
        pill(c, px2, py2, e, font='LatoR', size=8.4, fg=TEAL, bg=HexColor('#EADFCC'))
        px2 += wpt + 3 * mm

    c.setFont('LatoBd', 8.4)
    tracked(c, M, 12 * mm, 'LANGUAGES', 'LatoBd', 8.4, TEAL, 2.4)
    lx = M + 30 * mm
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 9.2)
        c.setFillColor(HexColor('#16302A'))
        c.drawString(lx, 12 * mm, lang)
        c.setFont('LatoR', 9.0)
        c.setFillColor(MUTED)
        c.drawString(lx + pdfmetrics.stringWidth(lang, 'LatoBd', 9.2) + 3.4, 12 * mm, '- ' + lvl)
        lx += 40 * mm

    c.setFont('LatoR', 7.4)
    c.setFillColor(HexColor('#A79F90'))
    c.drawRightString(W - M, 5.6 * mm, 'References available upon request')

    c.showPage()
    c.save()


# =====================================================================
#  F — bold typographic, cream & olive, very ATS-safe
# =====================================================================
def build_F(path):
    CREAM  = HexColor('#FAF7F1')
    OLIVE  = HexColor('#3E4A2E')
    OLIVE2 = HexColor('#6B7A55')
    CLAY   = HexColor('#B4674A')
    INK    = HexColor('#20241C')
    MUTED  = HexColor('#77726A')
    LINE   = HexColor('#DCD6C8')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')
    c.setFillColor(CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 20 * mm
    MW = W - 2 * M

    # top meta row
    tracked(c, M, H - 16 * mm, 'CURRICULUM VITAE', 'LatoBd', 7.4, CLAY, 3.2)
    hair(c, M, H - 19 * mm, W - M * 0.52, LINE, 0.8)

    # stacked name
    ny = H - 36 * mm
    tracked(c, M, ny, 'HAGAR', 'PF7', 46, OLIVE, 2.0)
    ny -= 17.4 * mm
    tracked(c, M, ny, 'MAHMOUD', 'PF', 41, OLIVE, 6.0)

    # right column: photo small square + contacts
    pw = 26 * mm
    phh = pw * 1.18
    photo_rounded(c, os.path.join(AS, 'portrait.png'), W - M - pw, H - 21 * mm - phh, pw, phh, 1.6 * mm)
    c.setStrokeColor(CLAY)
    c.setLineWidth(0.8)
    c.rect(W - M - pw - 1.6 * mm, H - 21 * mm - phh - 1.6 * mm, pw + 3.2 * mm, phh + 3.2 * mm, stroke=1, fill=0)

    cy = H - 21 * mm - phh - 8.0 * mm
    CX0 = W - M - pw
    tracked(c, CX0, cy, 'CONTACT', 'LatoBd', 7.6, CLAY, 2.4)
    c.setStrokeColor(LINE); c.setLineWidth(0.7)
    c.line(CX0, cy - 2.4 * mm, W - M, cy - 2.4 * mm)
    cy -= 6.0 * mm
    for txt in CONTACT:
        c.setFont('LatoR', 7.9)
        c.setFillColor(INK)
        c.drawRightString(W - M, cy, txt)
        cy -= 4.6 * mm

    # title block under the name
    ty = ny - 12 * mm
    c.setFont('LatoBd', 10.6)
    c.setFillColor(CLAY)
    c.drawString(M, ty, TITLE)
    c.setFont('CGi', 12.4)
    c.setFillColor(OLIVE2)
    c.drawString(M, ty - 6.2 * mm, FIELD)
    hair(c, M, ty - 10.4 * mm, W - M, OLIVE, 1.4)

    y = ty - 18 * mm

    def label(y, text):
        c.setFont('LatoBd', 9.0)
        c.setFillColor(OLIVE)
        tracked(c, M, y, text.upper(), 'LatoBd', 9.0, OLIVE, 2.6)
        return y

    label(y, 'Profile')
    y -= 6.6 * mm
    y = para(c, SUMMARY, M, y, MW * 0.92, 'LatoR', 10.0, 15.2, BODY)
    y -= 12.0 * mm

    # experience
    label(y, 'Experience')
    y -= 7.4 * mm
    c.setFont('PF6', 14.0)
    c.setFillColor(INK)
    c.drawString(M, y, ROLE)
    c.setFont('LatoBd', 8.6)
    c.setFillColor(CLAY)
    c.drawRightString(W - M, y + 0.4, DATE)
    y -= 5.4 * mm
    c.setFont('CGi', 12.2)
    c.setFillColor(OLIVE2)
    c.drawString(M, y, ORG)
    y -= 6.4 * mm
    y = bullets(c, M, y, MW, BULLETS, size=9.9, leading=15.0, gap=4.0 * mm, dot=CLAY)

    # education
    y -= 9.0 * mm
    label(y, 'Education')
    y -= 7.2 * mm
    c.setFont('PF6', 12.4)
    c.setFillColor(INK)
    c.drawString(M, y, DEGREE)
    c.setFont('LatoBd', 8.6)
    c.setFillColor(CLAY)
    c.drawRightString(W - M, y + 0.4, GRAD)
    y -= 5.2 * mm
    c.setFont('CGi', 12.0)
    c.setFillColor(OLIVE2)
    c.drawString(M, y, SCHOOL)

    # expertise — two columns, rules between
    fy = 21 * mm
    hair(c, M, fy + 26 * mm, W - M, LINE, 0.8)
    c.setFont('LatoBd', 8.4)
    tracked(c, M, fy + 20 * mm, 'EXPERTISE', 'LatoBd', 8.4, OLIVE, 2.6)
    halfw = MW * 0.56
    colw = halfw / 2
    for i, e in enumerate(EXPERTISE):
        col, row = i % 2, i // 2
        ex = M + col * colw
        ey = fy + 13.6 * mm - row * 5.0 * mm
        c.setFillColor(CLAY)
        c.circle(ex + 1.0, ey + 2.2, 1.0, stroke=0, fill=1)
        c.setFont('LatoR', 9.2)
        c.setFillColor(BODY)
        c.drawString(ex + 4.4, ey, e)

    lx = M + halfw + 6 * mm
    tracked(c, lx, fy + 20 * mm, 'LANGUAGES', 'LatoBd', 8.4, OLIVE, 2.6)
    for i, (lang, lvl) in enumerate(LANGS):
        yy = fy + 13.6 * mm - i * 5.4 * mm
        c.setFont('LatoBd', 9.2)
        c.setFillColor(INK)
        c.drawString(lx, yy, lang)
        c.setFont('LatoR', 9.0)
        c.setFillColor(MUTED)
        c.drawString(lx + pdfmetrics.stringWidth(lang, 'LatoBd', 9.2) + 3.4, yy, '- ' + lvl)

    c.setFont('LatoR', 7.4)
    c.setFillColor(HexColor('#A9A39A'))
    c.drawCentredString(W / 2, 9 * mm, 'References available upon request')

    c.showPage()
    c.save()


# =====================================================================
#  G — navy monogram, split header, thin timeline
# =====================================================================
def build_G(path):
    NAVY   = HexColor('#1B2A3A')
    NAVY2  = HexColor('#2C4358')
    GOLD   = HexColor('#C0A062')
    GOLD_L = HexColor('#E4D3A8')
    PAPER  = HexColor('#FFFFFF')
    INK    = HexColor('#1A2530')
    MUTED  = HexColor('#6C7680')
    LINE   = HexColor('#DEE3E7')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')

    # header: two tone split
    hh = 54 * mm
    c.setFillColor(NAVY)
    c.rect(0, H - hh, W * 0.62, hh, stroke=0, fill=1)
    c.setFillColor(NAVY2)
    c.rect(W * 0.62, H - hh, W * 0.38, hh, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.rect(0, H - hh - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)

    # photo circle on the split line
    pr = 17.5 * mm
    pcx, pcy = W * 0.62, H - hh / 2
    c.setFillColor(NAVY)
    c.circle(pcx, pcy, pr + 2.0 * mm, stroke=0, fill=1)
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.2)
    c.circle(pcx, pcy, pr + 2.0 * mm, stroke=1, fill=0)
    photo_circle(c, pcx, pcy, pr)

    # left of photo: name + title
    nx = 18 * mm
    tracked(c, nx, pcy + 9.5 * mm, 'HAGAR MAHMOUD', 'PF7', 17.6, HexColor('#F7F4EC'), 2.4)
    c.setFont('LatoR', 9.4)
    c.setFillColor(GOLD_L)
    c.drawString(nx, pcy + 2.0 * mm, TITLE)
    c.setFont('Lato', 9.0)
    c.setFillColor(HexColor('#93A7B8'))
    c.drawString(nx, pcy - 3.6 * mm, FIELD)

    # right of photo: contact stacked, right aligned
    rx = W - 16 * mm
    ry = pcy + 9.0 * mm
    for txt in CONTACT:
        c.setFont('LatoR', 8.6)
        c.setFillColor(HexColor('#E9EEF3'))
        c.drawRightString(rx, ry, txt)
        ry -= 5.2 * mm

    # ---- body ----
    M = 16 * mm
    TX = M + 4.0 * mm              # text column starts slightly right of the rail
    MW = W - M - TX
    top = H - hh - 12 * mm

    # left rail
    c.setStrokeColor(LINE)
    c.setLineWidth(1.0)
    c.line(M + 1.2 * mm, 22 * mm, M + 1.2 * mm, top + 2 * mm)

    def label(y, text):
        c.setFillColor(GOLD)
        c.circle(M + 1.2 * mm, y + 2.2, 2.1, stroke=0, fill=1)
        c.setFillColor(NAVY)
        c.circle(M + 1.2 * mm, y + 2.2, 0.9, stroke=0, fill=1)
        tracked(c, TX, y, text.upper(), 'LatoBd', 9.0, NAVY, 2.2)
        tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 9.0) + 2.2 for ch in text.upper())
        hair(c, TX + tw + 6, y + 2.4, W - M, LINE, 0.6)
        return y

    y = label(top, 'Profile')
    y -= 6.8 * mm
    y = para(c, SUMMARY, TX, y, MW, 'LatoR', 10.0, 15.2, BODY)
    y -= 13.5 * mm

    y = label(y, 'Professional Experience')
    y -= 7.6 * mm
    c.setFont('LatoBd', 12.0)
    c.setFillColor(INK)
    c.drawString(TX, y, ROLE)
    c.setFont('LatoBd', 8.5)
    c.setFillColor(GOLD)
    c.drawRightString(W - M, y, DATE)
    y -= 5.0 * mm
    c.setFont('CGi', 12.0)
    c.setFillColor(NAVY2)
    c.drawString(TX, y, ORG)
    y -= 6.6 * mm
    y = bullets(c, TX, y, MW, BULLETS, size=9.8, leading=14.9, gap=4.0 * mm, dot=GOLD)

    y -= 9.0 * mm
    y = label(y, 'Education')
    y -= 7.4 * mm
    c.setFont('LatoBd', 11.0)
    c.setFillColor(INK)
    c.drawString(TX, y, DEGREE)
    c.setFont('LatoBd', 8.5)
    c.setFillColor(GOLD)
    c.drawRightString(W - M, y, GRAD)
    y -= 5.0 * mm
    c.setFont('CGi', 12.0)
    c.setFillColor(NAVY2)
    c.drawString(TX, y, SCHOOL)

    # ---- expertise / languages in a pale panel ----
    py = 22 * mm
    ph = 40 * mm
    c.setFillColor(HexColor('#F4F6F8'))
    c.rect(M, py, W - 2 * M, ph, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.rect(M, py + ph - 0.8, W - 2 * M, 0.8, stroke=0, fill=1)

    c.setFont('LatoBd', 8.4)
    tracked(c, M + 6 * mm, py + ph - 8.4 * mm, 'EXPERTISE', 'LatoBd', 8.4, NAVY, 2.4)
    colw = (W - 2 * M) * 0.30
    for i, e in enumerate(EXPERTISE):
        col, row = i % 2, i // 2
        ex = M + 6 * mm + col * colw
        ey = py + ph - 15.0 * mm - row * 5.4 * mm
        c.setFillColor(GOLD)
        c.rect(ex, ey + 1.4, 1.6, 1.6, stroke=0, fill=1)
        c.setFont('LatoR', 9.2)
        c.setFillColor(BODY)
        c.drawString(ex + 4.2, ey, e)

    lx = M + 6 * mm + 2 * colw + 3 * mm
    c.setFont('LatoBd', 8.4)
    tracked(c, lx, py + ph - 8.4 * mm, 'LANGUAGES', 'LatoBd', 8.4, NAVY, 2.4)
    for i, (lang, lvl) in enumerate(LANGS):
        yy = py + ph - 15.0 * mm - i * 5.4 * mm
        c.setFont('LatoBd', 9.2)
        c.setFillColor(INK)
        c.drawString(lx, yy, lang)
        c.setFont('LatoR', 9.0)
        c.setFillColor(MUTED)
        c.drawString(lx + pdfmetrics.stringWidth(lang, 'LatoBd', 9.2) + 3.4, yy, '- ' + lvl)

    c.setFont('LatoR', 7.4)
    c.setFillColor(HexColor('#A5ADB4'))
    c.drawCentredString(W / 2, 11 * mm, 'References available upon request')

    c.showPage()
    c.save()


# =====================================================================
#  H — vertical name rail, dense two-column body
# =====================================================================
def build_H(path):
    PLUM   = HexColor('#3B2A3F')
    PLUM2  = HexColor('#5B4262')
    SAGE   = HexColor('#7E9C8A')
    BLUSH  = HexColor('#D9B8B0')
    PAPER  = HexColor('#FBFAF8')
    INK    = HexColor('#241D27')
    MUTED  = HexColor('#736A74')
    LINE   = HexColor('#E3DEE1')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    RAIL = 20 * mm
    c.setFillColor(PLUM)
    c.rect(0, 0, RAIL, H, stroke=0, fill=1)
    c.setFillColor(BLUSH)
    c.rect(RAIL, 0, 0.9 * mm, H, stroke=0, fill=1)

    # rotated name
    c.saveState()
    c.translate(RAIL / 2, H / 2)
    c.rotate(90)
    tracked(c, 0, -2.4, 'H A G A R   M A H M O U D', 'LatoBd', 12.4, HexColor('#F6F1EE'), 3.2, align='center')
    c.restoreState()

    c.saveState()
    c.translate(RAIL / 2 - 4.2 * mm, H / 2)
    c.rotate(90)
    c.setFont('LatoR', 7.6)
    c.setFillColor(SAGE)
    c.drawCentredString(0, 0, 'REGULATORY AFFAIRS  ·  REGISTRATION')
    c.restoreState()

    # ---- header ----
    X = RAIL + 12 * mm
    RW = W - X - 15 * mm

    py = H - 15 * mm - 30 * mm
    photo_rounded(c, os.path.join(AS, 'portrait.png'), W - 15 * mm - 26 * mm, py, 26 * mm, 30 * mm, 2.0 * mm)
    c.setStrokeColor(BLUSH)
    c.setLineWidth(0.8)
    c.rect(W - 15 * mm - 27.2 * mm, py - 1.2 * mm, 28.4 * mm, 32.4 * mm, stroke=1, fill=0)

    ny = H - 24 * mm
    c.setFont('PF7', 25)
    c.setFillColor(INK)
    c.drawString(X, ny, 'Hagar Mahmoud')
    c.setFont('LatoBd', 8.6)
    tracked(c, X, ny - 7.6 * mm, TITLE.upper(), 'LatoBd', 8.2, PLUM2, 1.8)
    c.setFont('CGi', 12.4)
    c.setFillColor(SAGE)
    c.drawString(X, ny - 14.0 * mm, FIELD)

    # contact under the name
    cy = ny - 21.6 * mm
    c.setFont('LatoR', 8.8)
    c.setFillColor(MUTED)
    c.drawString(X, cy, '   ·   '.join(CONTACT))

    hair(c, X, cy - 4.6 * mm, W - 15 * mm, LINE, 0.8)

    # ---- body: left main / right side ----
    top = cy - 12 * mm
    MW = (W - 15 * mm - X) * 0.60
    RX = X + MW + 9 * mm
    RW2 = W - 15 * mm - RX

    def label(x, y, text, right):
        c.setFont('LatoBd', 8.8)
        tracked(c, x, y, text.upper(), 'LatoBd', 8.8, PLUM, 2.4)
        tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 8.8) + 2.4 for ch in text.upper())
        hair(c, x, y - 2.6 * mm, right, LINE, 0.6)
        return y

    y = label(X, top, 'Profile', X + MW)
    y -= 6.6 * mm
    y = para(c, SUMMARY, X, y, MW, 'LatoR', 9.9, 15.0, BODY)

    y -= 12.0 * mm
    y = label(X, y, 'Professional Experience', X + MW)
    y -= 7.2 * mm
    c.setFont('LatoBd', 11.4)
    c.setFillColor(INK)
    c.drawString(X, y, ROLE)
    y -= 4.8 * mm
    c.setFont('CGi', 11.4)
    c.setFillColor(PLUM2)
    c.drawString(X, y, ORG)
    y -= 4.4 * mm
    tracked(c, X, y, DATE.upper(), 'LatoBd', 8.0, BLUSH, 1.6)
    y -= 5.2 * mm
    y = bullets(c, X, y, MW, BULLETS, size=9.6, leading=14.6, gap=3.8 * mm, dot=BLUSH)

    # right column
    ry = label(RX, top, 'Expertise', W - 15 * mm)
    ry -= 6.8 * mm
    for e in EXPERTISE:
        c.setFillColor(BLUSH)
        c.circle(RX + 1.0, ry + 2.4, 1.0, stroke=0, fill=1)
        lines = wrap(e, 'LatoR', 9.0, RW2 - 4.4)
        c.setFont('LatoR', 9.0)
        c.setFillColor(BODY)
        for k, ln in enumerate(lines):
            c.drawString(RX + 4.4, ry - k * 11.6, ln)
        ry -= 11.6 * len(lines) + 2.4 * mm

    ry -= 10.0 * mm
    ry = label(RX, ry, 'Education', W - 15 * mm)
    ry -= 7.0 * mm
    c.setFont('LatoBd', 10.4)
    c.setFillColor(INK)
    c.drawString(RX, ry, DEGREE)
    ry -= 4.6 * mm
    c.setFont('CGi', 11.0)
    c.setFillColor(PLUM2)
    for ln in wrap(SCHOOL, 'CGi', 11.0, RW2):
        c.drawString(RX, ry, ln)
        ry -= 4.6 * mm
    c.setFont('LatoR', 8.6)
    c.setFillColor(MUTED)
    c.drawString(RX, ry, GRAD)

    ry -= 14.0 * mm
    ry = label(RX, ry, 'Languages', W - 15 * mm)
    ry -= 7.0 * mm
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 9.2)
        c.setFillColor(INK)
        c.drawString(RX, ry, lang)
        c.setFont('LatoR', 8.8)
        c.setFillColor(MUTED)
        c.drawRightString(W - 15 * mm, ry, lvl)
        ry -= 6.6 * mm

    # ---- bottom band: registration focus ----
    band_top = 62 * mm
    c.setFillColor(HexColor('#F3EFF2'))
    c.rect(RAIL + 0.9 * mm, 0, W - RAIL - 0.9 * mm, band_top, stroke=0, fill=1)
    c.setFillColor(PLUM)
    c.rect(RAIL + 0.9 * mm, band_top, W - RAIL - 0.9 * mm, 0.9 * mm, stroke=0, fill=1)

    tracked(c, X, band_top - 12 * mm, 'REGISTRATION FOCUS', 'LatoBd', 8.4, PLUM, 2.4)
    focus = [('Scope', 'Pesticides & fertilizers'),
             ('Products', 'Imported & local manufacture'),
             ('Authority', 'Agricultural Pesticides Committee')]
    gapc = 5 * mm
    avail = W - 15 * mm - X
    cw = (avail - 2 * gapc) / 3
    for i, (tag, txt) in enumerate(focus):
        fx = X + i * (cw + gapc)
        c.setFillColor(HexColor('#FFFFFF'))
        c.roundRect(fx, band_top - 46 * mm, cw, 22 * mm, 2.4 * mm, stroke=0, fill=1)
        c.setFillColor(BLUSH)
        c.rect(fx + 3.6 * mm, band_top - 31.0 * mm, 6 * mm, 0.8, stroke=0, fill=1)
        tracked(c, fx + 3.6 * mm, band_top - 35.0 * mm, tag.upper(), 'LatoBd', 6.8, PLUM2, 1.8)
        ty = band_top - 40.0 * mm
        for ln in wrap(txt, 'LatoR', 8.4, cw - 7.2 * mm):
            c.setFont('LatoR', 8.4)
            c.setFillColor(BODY)
            c.drawString(fx + 3.6 * mm, ty, ln)
            ty -= 9.0

    c.setFont('LatoR', 7.2)
    c.setFillColor(HexColor('#A9A2AA'))
    c.drawRightString(W - 15 * mm, 8 * mm, 'References available upon request')

    c.showPage()
    c.save()


if __name__ == '__main__':
    build_E(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_E.pdf'))
    build_F(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_F.pdf'))
    build_G(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_G.pdf'))
    build_H(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_H.pdf'))
    print('built E, F, G, H')
