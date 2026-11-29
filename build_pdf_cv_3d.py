"""
English CV in a 3D / layered "floating cards" style.

Depth comes from: a soft gradient backdrop, cards with real blurred drop shadows
(pre-rendered with PIL), a glowing photo medallion, and small overlapping accents.

Output: Hagar_Mahmoud_CV_3D.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw, ImageFilter
import math

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

pdfmetrics.registerFont(TTFont('Lato',   os.path.join(F, 'Lato-300.ttf')))
pdfmetrics.registerFont(TTFont('LatoR',  os.path.join(F, 'Lato-400.ttf')))
pdfmetrics.registerFont(TTFont('LatoBd', os.path.join(F, 'Lato-700.ttf')))
pdfmetrics.registerFont(TTFont('LatoBk', os.path.join(F, 'Lato-900.ttf')))
pdfmetrics.registerFont(TTFont('PF7',    os.path.join(F, 'PF-700.ttf')))

W, H = A4

# ---------------- content ----------------
NAME = 'HAGAR MAHMOUD'
TITLE = 'Regulatory Affairs & Registration Specialist'
FIELD = 'Agricultural Pesticides & Fertilizers'
CONTACT = ['Giza, Egypt', '+20 101 993 1627', 'eng.hagar4444@gmail.com']
SUMMARY = ('Agriculture graduate with hands-on experience in Regulatory Affairs and registration of '
           'agricultural pesticides and fertilizers. Proven track record in representing multiple companies '
           'before the Agricultural Pesticides Committee, preparing and reviewing comprehensive registration '
           'dossiers, and managing regulatory compliance for both imported and locally manufactured '
           'agricultural products.')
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
GRAD = 'Graduated 2023'
SKILLS = ['Pesticide Registration', 'Fertilizer Registration', 'Registration Dossiers',
          'Regulatory Compliance', 'Imported & Local Registration', 'Document Control',
          'Committee Representation', 'MS Excel & MS Word']
LANGS = [('Arabic', 'Native'), ('English', 'Intermediate')]

# ---------------- palette ----------------
DEEP = HexColor('#123F35')
DEEP2 = HexColor('#1C5A4A')
GOLD = HexColor('#C9A254')
GOLD_L = HexColor('#E2CB9C')
INK = HexColor('#16241E')
BODY = HexColor('#3B4A43')
MUTE = HexColor('#7A8B82')
WHITE = HexColor('#FFFFFF')
CARD = (255, 255, 255, 255)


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


_BG = None


def background(c):
    """Soft gradient + glow blobs, rendered once with PIL."""
    global _BG
    if _BG is None:
        S = 2
        w, h = int(W * S), int(H * S)
        img = PILImage.new('RGB', (w, h), (244, 246, 243))
        top = (238, 242, 238)
        bot = (215, 226, 219)
        grad = PILImage.new('L', (1, h))
        for yy in range(h):
            grad.putpixel((0, yy), int(255 * yy / h))
        grad = grad.resize((w, h))
        img = PILImage.composite(PILImage.new('RGB', (w, h), bot), PILImage.new('RGB', (w, h), top), grad)

        glow = PILImage.new('RGBA', (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([-w * 0.35, -h * 0.25, w * 0.55, h * 0.30], fill=(255, 255, 255, 150))
        gd.ellipse([w * 0.55, h * 0.55, w * 1.35, h * 1.15], fill=(28, 90, 74, 46))
        glow = glow.filter(ImageFilter.GaussianBlur(w * 0.06))
        img = PILImage.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
        path = '/tmp/cv3d_bg.png'
        img.save(path)
        _BG = path
    c.drawImage(_BG, 0, 0, width=W, height=H)


def card(c, x, y_top, w, h, radius=7.0, shadow=9.0, lift=0.55, fill=CARD, tint=None):
    """White card with a soft blurred drop shadow. y_top = top edge in points."""
    S = 3
    m = shadow * 2.2
    iw, ih = int((w + 2 * m) * S), int((h + 2 * m) * S)
    im = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))

    sh = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    off = lift * shadow
    d.rounded_rectangle([m * S, (m + off) * S, (m + w) * S, (m + h + off) * S],
                        radius=radius * S, fill=(18, 52, 43, 78))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow * 0.55 * S))
    im = PILImage.alpha_composite(im, sh)

    body = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle([m * S, m * S, (m + w) * S, (m + h) * S], radius=radius * S, fill=fill)
    if tint:
        bd.rounded_rectangle([m * S, m * S, (m + w) * S, (m + h) * S], radius=radius * S, fill=tint)
    # a whisper of an inner top highlight for a glossy feel
    hl = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle([m * S, m * S, (m + w) * S, (m + h * 0.42) * S],
                         radius=radius * S, fill=(255, 255, 255, 34))
    body = PILImage.alpha_composite(body, hl.filter(ImageFilter.GaussianBlur(2 * S)))
    im = PILImage.alpha_composite(im, body)

    path = f'/tmp/cv3d_card_{int(w)}_{int(h)}_{int(shadow)}.png'
    im.save(path)
    c.drawImage(path, x - m, (y_top - h) - m, width=w + 2 * m, height=h + 2 * m, mask='auto')


def photo_medallion(c, cx, cy, r):
    """Circular photo with a soft shadow and a glossy rim."""
    S = 4
    d = int(r * 2 + 26)
    im = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    sh = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([13 * S, 18 * S, (d - 13) * S, (d - 8) * S], fill=(12, 40, 33, 105))
    sh = sh.filter(ImageFilter.GaussianBlur(7 * S))
    im = PILImage.alpha_composite(im, sh)

    src = PILImage.open(os.path.join(AS, 'portrait.png')).convert('RGBA')
    size = int((r * 2) * S)
    src = src.resize((size, size), PILImage.LANCZOS)
    ring = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([13 * S, 13 * S, (d - 13) * S, (d - 13) * S], fill=(255, 255, 255, 255))
    im = PILImage.alpha_composite(im, ring)
    pos = (int(13 * S), int(13 * S))
    im.paste(src, pos, src)
    # glossy arc
    gl = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.arc([14 * S, 14 * S, (d - 14) * S, (d - 14) * S], start=200, end=320,
           fill=(255, 255, 255, 130), width=int(2.4 * S))
    im = PILImage.alpha_composite(im, gl)

    path = f'/tmp/cv3d_photo_{int(r)}.png'
    im.save(path)
    c.drawImage(path, cx - d / 2.0, cy - d / 2.0, width=d, height=d, mask='auto')


def hair(c, x1, y, x2, color=HexColor('#E6ECE8'), lw=0.6):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def chip(c, x, y, text, fg, bg, size=7.4, padx=3.0, pady=1.7, font='LatoBd'):
    """Small floating pill (used for the date tag)."""
    tw = pdfmetrics.stringWidth(text, font, size)
    wpt = tw + padx * 2 * mm
    hpt = size + pady * 2 * mm + 2
    card(c, x, y + hpt, wpt, hpt, radius=hpt / 2, shadow=4.4, lift=0.5, fill=(255, 255, 255, 255))
    c.setFillColor(bg)
    c.roundRect(x, y, wpt, hpt, hpt / 2, stroke=0, fill=1)
    c.setFont(font, size)
    c.setFillColor(fg)
    c.drawString(x + padx * mm, y + pady * mm + 1.2, text)
    return wpt


def bullet(c, x, y, maxw, text, size=9.6, leading=14.0):
    c.setFillColor(GOLD)
    c.circle(x + 1.5, y + 2.6, 1.5, stroke=0, fill=1)
    c.setFillColor(HexColor('#F2F6F3'))
    c.circle(x + 1.5, y + 2.6, 0.6, stroke=0, fill=1)
    lines = wrap(text, 'LatoR', size, maxw - 9)
    for i, ln in enumerate(lines):
        c.setFont('LatoR', size)
        c.setFillColor(BODY)
        c.drawString(x + 9, y - i * leading, ln)
    return y - len(lines) * leading


def section_label(c, x, y, text, color=DEEP, size=8.8, tracking=2.6):
    tracked(c, x, y, text.upper(), 'LatoBd', size, color, tracking)


# =====================================================================
def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV (3D)')
    background(c)

    M = 12 * mm
    CW = W - 2 * M
    GAP = 6.5 * mm
    BOT = 14 * mm           # bottom margin

    # ---------- measure ----------
    prof_lines = wrap(SUMMARY, 'LatoR', 9.4, CW - 15 * mm)
    prof_h = 15.6 * mm + len(prof_lines) * 5.0 * mm + 3.4 * mm

    exp_lines = [len(wrap(b, 'LatoR', 9.6, CW - 24 * mm)) for b in BULLETS]
    exp_h = 24.4 * mm + sum(n * 5.0 * mm + 2.6 * mm for n in exp_lines) + 4.0 * mm

    bottom_h = 30 * mm
    focus_h = 24 * mm
    head_h = 44 * mm

    total = head_h + prof_h + exp_h + bottom_h + focus_h
    avail = H - 12 * mm - BOT
    slack = avail - total
    n_gaps = 4
    # put any leftover space into the gaps (reaches the bottom margin cleanly)
    GAP = max(5.5 * mm, min(13.5 * mm, (slack / n_gaps) if slack > 0 else 5.5 * mm))

    y = H - 12 * mm

    # ---------------- header card ----------------
    # paper stack behind the header for depth
    card(c, M + 4.0 * mm, y - 3.6 * mm, CW - 8.0 * mm, head_h, radius=8.0, shadow=6.0,
         fill=(255, 255, 255, 205))
    card(c, M + 2.0 * mm, y - 1.8 * mm, CW - 4.0 * mm, head_h, radius=8.0, shadow=8.0,
         fill=(255, 255, 255, 232))
    card(c, M, y, CW, head_h, radius=8.0, shadow=13.0)

    c.setFillColor(DEEP)
    c.roundRect(M + 6, y - head_h + 7, 3.4, head_h - 14, 1.7, stroke=0, fill=1)

    pr = 15.5 * mm
    pcx = M + 10 * mm + pr
    pcy = y - head_h / 2
    photo_medallion(c, pcx, pcy, pr)

    nx = pcx + pr + 9 * mm
    ny = pcy + 14.5 * mm
    tracked(c, nx, ny, NAME, 'LatoBd', 19.5, INK, 3.0)
    c.setFont('LatoR', 10.2)
    c.setFillColor(DEEP2)
    c.drawString(nx, ny - 7.6 * mm, TITLE)
    tracked(c, nx, ny - 13.8 * mm, FIELD.upper(), 'LatoBd', 7.6, GOLD, 2.0)

    # contact chips in a single row along the bottom of the header card
    cy_chip = y - head_h + 5.4 * mm
    cx = pcx + pr + 9 * mm
    for txt in CONTACT:
        tw = pdfmetrics.stringWidth(txt, 'LatoR', 8.0)
        wpt = tw + 5.8 * mm
        card(c, cx, cy_chip + 6.2 * mm, wpt, 6.2 * mm, radius=3.1 * mm, shadow=3.0, lift=0.45)
        c.setFont('LatoR', 8.0)
        c.setFillColor(BODY)
        c.drawString(cx + 2.9 * mm, cy_chip + 1.9 * mm, txt)
        cx += wpt + 3.4 * mm

    y -= head_h + GAP

    # ---------------- profile card ----------------
    card(c, M, y, CW, prof_h, radius=7.0, shadow=9.0)
    section_label(c, M + 7 * mm, y - 7.6 * mm, 'Profile')
    hair(c, M + 7 * mm, y - 10.4 * mm, W - M - 7 * mm)
    ty = y - 15.6 * mm
    for ln in prof_lines:
        c.setFont('LatoR', 9.4)
        c.setFillColor(BODY)
        c.drawString(M + 7 * mm, ty, ln)
        ty -= 5.0 * mm

    y -= prof_h + GAP

    # ---------------- experience card ----------------
    card(c, M, y, CW, exp_h, radius=7.0, shadow=11.0)
    section_label(c, M + 7 * mm, y - 7.6 * mm, 'Professional Experience')
    hair(c, M + 7 * mm, y - 10.4 * mm, W - M - 7 * mm)

    ry = y - 16.4 * mm
    c.setFont('LatoBd', 11.6)
    c.setFillColor(INK)
    c.drawString(M + 7 * mm, ry, ROLE)
    c.setFont('LatoR', 9.6)
    c.setFillColor(DEEP2)
    c.drawString(M + 7 * mm, ry - 4.9 * mm, ORG)

    dw = pdfmetrics.stringWidth(DATE, 'LatoBd', 7.4) + 6.4 * mm
    chip(c, W - M - 7 * mm - dw, ry - 3.4 * mm, DATE, DEEP, HexColor('#EAF1EC'))

    by = ry - 11.8 * mm
    for b in BULLETS:
        by = bullet(c, M + 7.5 * mm, by, CW - 15 * mm, b) - 2.6 * mm

    y -= exp_h + GAP

    # ---------------- bottom row: education + skills + languages ----------------
    gapb = 5.5 * mm
    w1 = CW * 0.335
    w2 = CW * 0.415
    w3 = CW - w1 - w2 - 2 * gapb

    card(c, M, y, w1, bottom_h, radius=7.0, shadow=9.0)
    section_label(c, M + 5.6 * mm, y - 7.2 * mm, 'Education', size=8.4)
    hair(c, M + 5.6 * mm, y - 9.8 * mm, M + w1 - 5.6 * mm)
    c.setFont('LatoBd', 9.86)
    c.setFillColor(INK)
    c.drawString(M + 5.6 * mm, y - 15.4 * mm, DEGREE)
    c.setFont('LatoBd', 7.0)
    c.setFillColor(GOLD)
    c.drawRightString(M + w1 - 5.6 * mm, y - 15.0 * mm, '2023')
    c.setFont('LatoR', 8.4)
    c.setFillColor(DEEP2)
    for i, ln in enumerate(wrap(SCHOOL, 'LatoR', 8.4, w1 - 11 * mm)):
        c.drawString(M + 5.6 * mm, y - 20.4 * mm - i * 4.2 * mm, ln)

    s2 = M + w1 + gapb
    card(c, s2, y, w2, bottom_h, radius=7.0, shadow=9.0)
    section_label(c, s2 + 5.6 * mm, y - 7.2 * mm, 'Expertise', size=8.4)
    hair(c, s2 + 5.6 * mm, y - 9.8 * mm, s2 + w2 - 5.6 * mm)
    for i, sk in enumerate(SKILLS):
        row, col = i % 4, i // 4
        bx = s2 + 5.6 * mm + col * ((w2 - 11 * mm) / 2)
        bs = 7.6
        byy = y - 14.6 * mm - row * 4.4 * mm
        c.setFillColor(GOLD)
        c.circle(bx + 1.0, byy + 2.1, 0.95, stroke=0, fill=1)
        c.setFont('LatoR', bs)
        c.setFillColor(BODY)
        c.drawString(bx + 4.0, byy, sk)

    s3 = s2 + w2 + gapb
    card(c, s3, y, w3, bottom_h, radius=7.0, shadow=9.0)
    section_label(c, s3 + 5.6 * mm, y - 7.2 * mm, 'Languages', size=8.4)
    hair(c, s3 + 5.6 * mm, y - 9.8 * mm, s3 + w3 - 5.6 * mm)
    lyy = y - 15.4 * mm
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 8.8)
        c.setFillColor(INK)
        c.drawString(s3 + 5.6 * mm, lyy, lang)
        c.setFont('LatoR', 8.2)
        c.setFillColor(MUTE)
        c.drawString(s3 + 5.6 * mm, lyy - 4.2 * mm, lvl)
        lyy -= 10.0 * mm

    y -= bottom_h + GAP

    # ---------------- focus strip (three small floating cards) ----------------
    focus = [('Scope', 'Pesticides & fertilizers'),
             ('Products', 'Imported & local manufacture'),
             ('Authority', 'Agricultural Pesticides Committee')]
    gapf = 5.5 * mm
    fw = (CW - 2 * gapf) / 3
    for i, (tag, txt) in enumerate(focus):
        fx = M + i * (fw + gapf)
        card(c, fx, y, fw, focus_h, radius=6.0, shadow=7.5, fill=(255, 255, 255, 255))
        c.setFillColor(GOLD)
        c.roundRect(fx + 5.0 * mm, y - 7.2 * mm, 7 * mm, 1.1, 0.55, stroke=0, fill=1)
        tracked(c, fx + 5.0 * mm, y - 11.4 * mm, tag.upper(), 'LatoBd', 7.0, DEEP2, 1.8)
        tyy = y - 16.6 * mm
        for ln in wrap(txt, 'LatoR', 8.0, fw - 10 * mm):
            c.setFont('LatoR', 8.0)
            c.setFillColor(BODY)
            c.drawString(fx + 5.0 * mm, tyy, ln)
            tyy -= 4.4 * mm

    c.setFont('LatoR', 7.2)
    c.setFillColor(HexColor('#93A29B'))
    c.drawCentredString(W / 2, 8.5 * mm, 'References available on request')

    c.showPage()
    c.save()


if __name__ == '__main__':
    build(os.path.join(BASE, 'Hagar_Mahmoud_CV_3D.pdf'))
    print('built 3D')
