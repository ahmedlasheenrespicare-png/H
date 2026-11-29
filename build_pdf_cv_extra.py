"""
Two extra CV designs (C = editorial, D = timeline) built from Hagar's CV content.
Run after build_pdf_cv.py:  python3 build_pdf_cv_extra.py
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw
import os

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

pdfmetrics.registerFont(TTFont('Lato',   os.path.join(F, 'Lato-300.ttf')))
pdfmetrics.registerFont(TTFont('LatoR',  os.path.join(F, 'Lato-400.ttf')))
pdfmetrics.registerFont(TTFont('LatoBd', os.path.join(F, 'Lato-700.ttf')))
pdfmetrics.registerFont(TTFont('PF',     os.path.join(F, 'PF-400.ttf')))
pdfmetrics.registerFont(TTFont('PF6',    os.path.join(F, 'PF-600.ttf')))
pdfmetrics.registerFont(TTFont('PF7',    os.path.join(F, 'PF-700.ttf')))
pdfmetrics.registerFont(TTFont('PFi',    os.path.join(F, 'PF-400i.ttf')))
pdfmetrics.registerFont(TTFont('CG',     os.path.join(F, 'CG-400.ttf')))
pdfmetrics.registerFont(TTFont('CG6',    os.path.join(F, 'CG-600.ttf')))
pdfmetrics.registerFont(TTFont('CGi',    os.path.join(F, 'CG-400i.ttf')))

W, H = A4

# ---------- content ----------
NAME_F, NAME_L = 'HAGAR', 'MAHMOUD'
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
    'Pesticide Registration', 'Fertilizer Registration', 'Registration Dossiers',
    'Regulatory Compliance', 'Imported & Local Registration', 'Document Control',
    'Agricultural Pesticides Committee Representation', 'MS Excel & MS Word',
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

# ---------- palette ----------
CREAM    = HexColor('#FBF8F3')
INKG     = HexColor('#22372E')   # deep green ink
GREEN    = HexColor('#2E4A3E')
BRONZE   = HexColor('#A9834F')
BRONZE_L = HexColor('#CDB392')
BODY     = HexColor('#3A3A36')
MUTE     = HexColor('#7A756C')
HAIR     = HexColor('#DED5C6')


# ---------- helpers ----------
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


def para(c, text, x, y, maxw, font, size, leading, color, align='left'):
    lines = wrap(text, font, size, maxw)
    c.setFillColor(color)
    c.setFont(font, size)
    for i, ln in enumerate(lines):
        if align == 'left':
            c.drawString(x, y - i * leading, ln)
        elif align == 'just':
            c.drawString(x, y - i * leading, ln)
    return y - len(lines) * leading


def hair(c, x1, y, x2, color=HAIR, lw=0.6):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def photo_circle(c, path, cx, cy, r):
    size = int(r * 2 * 3)
    im = PILImage.open(path).convert('RGBA').resize((size, size), PILImage.LANCZOS)
    tmp = f'/tmp/c_{os.getpid()}_{int(cx)}_{int(cy)}.png'
    im.save(tmp)
    c.drawImage(tmp, cx - r, cy - r, width=r * 2, height=r * 2, mask='auto')


def photo_squircle(c, path, x, y, w, h, radius=5.0 * mm):
    """Rounded-rect (squircle) portrait, `x`,`y` = lower-left."""
    S = 3
    iw, ih = int(w * S), int(h * S)
    im = PILImage.open(path)
    # crop to the target aspect around the face, then resize
    tw, th = im.size
    target = w / h
    cw, ch = (tw, tw / target) if tw / th > target else (th * target, th)
    left, top = (tw - cw) / 2, (th - ch) * 0.35
    im = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((iw, ih), PILImage.LANCZOS).convert('RGBA')
    mask = PILImage.new('L', (iw, ih), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, iw - 1, ih - 1], radius=radius * S, fill=255)
    out = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    out.paste(im, (0, 0))
    out.putalpha(mask)
    tmp = f'/tmp/s_{os.getpid()}_{int(x)}_{int(y)}.png'
    out.save(tmp)
    c.drawImage(tmp, x, y, width=w, height=h, mask='auto')


# =====================================================================
#  DESIGN C — editorial / centred monogram-free, serif headings
# =====================================================================
def build_C(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')

    # cream paper
    c.setFillColor(CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 17 * mm
    # elegant double rules top & bottom
    hair(c, M, H - 11 * mm, W - M, BRONZE_L, 0.9)
    hair(c, M, H - 12.2 * mm, W - M, BRONZE_L, 0.4)
    hair(c, M, 11 * mm, W - M, BRONZE_L, 0.9)
    hair(c, M, 9.8 * mm, W - M, BRONZE_L, 0.4)

    tracked(c, W / 2, H - 19 * mm, 'CURRICULUM VITAE', 'LatoBd', 7.6, BRONZE, 3.4, align='center')

    # photo
    pr = 17.5 * mm
    pcy = H - 43 * mm
    c.setFillColor(HexColor('#FFFFFF'))
    c.circle(W / 2, pcy, pr + 1.9 * mm, stroke=0, fill=1)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.8)
    c.circle(W / 2, pcy, pr + 2.9 * mm, stroke=1, fill=0)
    photo_circle(c, os.path.join(AS, 'portrait.png'), W / 2, pcy, pr)

    # name
    ny = pcy - pr - 15 * mm
    tracked(c, W / 2, ny, f'{NAME_F} {NAME_L}', 'PF', 25, INKG, 4.0, align='center')

    # divider with diamond
    dy = ny - 8.5 * mm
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

    tracked(c, W / 2, dy - 8.6 * mm, TITLE.upper(), 'LatoBd', 8.4, GREEN, 1.9, align='center')
    c.setFont('PFi', 11.4)
    c.setFillColor(MUTE)
    c.drawCentredString(W / 2, dy - 14.6 * mm, FIELD)

    cy = dy - 21.5 * mm
    line = '      ·      '.join(CONTACT)
    c.setFont('LatoR', 8.8)
    c.setFillColor(BODY)
    c.drawCentredString(W / 2, cy, line)

    # ================= body: left / right columns =================
    top = cy - 13 * mm
    MW = W - 2 * M
    LW = MW * 0.615
    RX = M + LW + 10 * mm
    RW = W - M - RX

    # centre hairline between columns
    c.setStrokeColor(HAIR)
    c.setLineWidth(0.5)
    c.line(RX - 5 * mm, 15 * mm, RX - 5 * mm, top)

    def label(x, y, text, w=0):
        tracked(c, x, y, text.upper(), 'LatoBd', 8.0, BRONZE, 2.6)
        tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 8.0) + 2.6 for ch in text.upper())
        if w:
            hair(c, x + tw + 5, y + 2.4, x + w, BRONZE_L, 0.5)
        return y

    y = label(M, top, 'Profile', LW)
    y -= 6.4 * mm
    y = para(c, SUMMARY, M, y, LW, 'LatoR', 10.0, 15.2, BODY)
    y -= 9.0 * mm

    label(M, y, 'Professional Experience', LW)
    y -= 7.6 * mm
    c.setFont('PF6', 13.6)
    c.setFillColor(INKG)
    c.drawString(M, y, ROLE)
    y -= 5.2 * mm
    c.setFont('CG6', 12.2)
    c.setFillColor(GREEN)
    c.drawString(M, y, ORG)
    y -= 4.4 * mm
    tracked(c, M, y, DATE.upper(), 'LatoBd', 8.2, BRONZE, 1.6)
    y -= 4.4 * mm
    hair(c, M, y, M + LW, HAIR, 0.5)
    y -= 5.4 * mm

    for b in BULLETS:
        c.setFillColor(BRONZE)
        c.circle(M + 1.3, y + 2.6, 1.2, stroke=0, fill=1)
        lines = wrap(b, 'LatoR', 9.9, LW - 5.9)
        c.setFont('LatoR', 9.9)
        c.setFillColor(BODY)
        for i, ln in enumerate(lines):
            c.drawString(M + 5.9, y - i * 14.6, ln)
        y -= 14.6 * len(lines) + 3.0 * mm

    # ---- right column ----
    ry = label(RX, top, 'Expertise', RW)
    ry -= 6.6 * mm
    for i, e in enumerate(EXPERTISE):
        c.setFillColor(BRONZE)
        c.circle(RX + 1.0, ry + 2.5, 1.0, stroke=0, fill=1)
        lines = wrap(e, 'LatoR', 9.6, RW - 4.9)
        c.setFont('LatoR', 9.6)
        c.setFillColor(BODY)
        for k, ln in enumerate(lines):
            c.drawString(RX + 4.9, ry - k * 13.0, ln)
        ry -= 13.0 * len(lines) + 1.7 * mm

    ry -= 9.0 * mm
    label(RX, ry, 'Education', RW)
    ry -= 7.0 * mm
    c.setFont('PF6', 11.6)
    c.setFillColor(INKG)
    c.drawString(RX, ry, DEGREE)
    c.setFont('LatoR', 8.4)
    c.setFillColor(BRONZE)
    c.drawRightString(RX + RW, ry, GRAD)
    ry -= 4.6 * mm
    for ln in wrap(SCHOOL, 'CGi', 10.6, RW):
        c.setFont('CGi', 10.6)
        c.setFillColor(GREEN)
        c.drawString(RX, ry, ln)
        ry -= 4.6 * mm

    ry -= 8.5 * mm
    label(RX, ry, 'Languages', RW)
    ry -= 7.4 * mm
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 9.8)
        c.setFillColor(INKG)
        c.drawString(RX, ry, lang)
        c.setFont('LatoR', 9.0)
        c.setFillColor(MUTE)
        c.drawRightString(RX + RW, ry, lvl)
        ry -= 13.0

    c.showPage()
    c.save()


# =====================================================================
#  DESIGN D — timeline rail + monogram + squircle photo
# =====================================================================
def build_D(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')

    WHITE = HexColor('#FFFFFF')
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 16 * mm

    # ---- header ----
    hh = 46 * mm
    # slim green bar across the very top
    c.setFillColor(GREEN)
    c.rect(0, H - 4.2 * mm, W, 4.2 * mm, stroke=0, fill=1)
    c.setFillColor(BRONZE)
    c.rect(0, H - 5.1 * mm, W, 0.9, stroke=0, fill=1)

    # monogram box
    box = 24 * mm
    bx, by = M, H - 8 * mm - box
    c.setFillColor(GREEN)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.7)
    c.rect(bx + 2.0 * mm, by + 2.0 * mm, box - 4.0 * mm, box - 4.0 * mm, stroke=1, fill=0)
    c.setFont('PF', 19)
    c.setFillColor(HexColor('#F6F1E8'))
    c.drawCentredString(bx + box / 2, by + box / 2 - 2.6 * mm, 'HM')

    # name block
    nx = bx + box + 8 * mm
    tracked(c, nx, by + box - 9.0 * mm, f'{NAME_F} {NAME_L}', 'PF7', 20.5, INKG, 2.6)
    tracked(c, nx, by + box - 15.6 * mm, TITLE.upper(), 'LatoBd', 7.8, GREEN, 1.9)
    c.setFont('CGi', 11.0)
    c.setFillColor(MUTE)
    c.drawString(nx, by + box - 21.4 * mm, FIELD)

    # contact, two lines under the name
    ly = by - 5.0 * mm
    c.setFont('LatoR', 8.6)
    c.setFillColor(BODY)
    c.drawString(M, ly, '   ·   '.join(CONTACT))

    # squircle photo, right side of the header
    pw, ph = 27 * mm, 33 * mm
    photo_squircle(c, os.path.join(AS, 'portrait.png'), W - M - pw, H - 8 * mm - ph, pw, ph,
                   radius=4.5 * mm)
    c.setStrokeColor(BRONZE_L)
    c.setLineWidth(0.8)
    c.roundRect(W - M - pw - 1.4 * mm, H - 8 * mm - ph - 1.4 * mm, pw + 2.8 * mm, ph + 2.8 * mm,
                5.0 * mm, stroke=1, fill=0)

    # ---- timeline rail ----
    RAIL = M + 3.0 * mm
    CX = M + 11.0 * mm
    CW = W - M - CX
    top = H - 58 * mm
    c.setStrokeColor(HexColor('#E3DED4'))
    c.setLineWidth(1.0)
    c.line(RAIL, 25 * mm, RAIL, top + 3 * mm)

    def section(y, text):
        c.setFillColor(GREEN)
        c.circle(RAIL, y + 2.0, 2.35, stroke=0, fill=1)
        c.setFillColor(BRONZE)
        c.circle(RAIL, y + 2.0, 0.9, stroke=0, fill=1)
        tracked(c, CX, y, text.upper(), 'LatoBd', 9.0, GREEN, 2.2)
        tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 9.0) + 2.2 for ch in text.upper())
        hair(c, CX + tw + 6, y + 2.6, W - M, HexColor('#E3DED4'), 0.6)
        return y

    y = section(top, 'Profile')
    y -= 6.8 * mm
    y = para(c, SUMMARY, CX, y, CW, 'LatoR', 10.0, 15.2, BODY)

    y -= 12.5 * mm
    y = section(y, 'Professional Experience')
    y -= 7.6 * mm
    c.setFont('LatoBd', 12.2)
    c.setFillColor(INKG)
    c.drawString(CX, y, ROLE)
    c.setFont('LatoBd', 8.6)
    c.setFillColor(BRONZE)
    c.drawRightString(W - M, y, DATE)
    y -= 4.9 * mm
    c.setFont('CGi', 12.2)
    c.setFillColor(GREEN)
    c.drawString(CX, y, ORG)
    y -= 7.2 * mm

    for b in BULLETS:
        c.setStrokeColor(BRONZE_L)
        c.setLineWidth(1.1)
        c.rect(CX + 0.4, y + 1.5, 2.2, 2.2, stroke=1, fill=0)
        lines = wrap(b, 'LatoR', 9.9, CW - 6.4)
        c.setFont('LatoR', 9.9)
        c.setFillColor(BODY)
        for i, ln in enumerate(lines):
            c.drawString(CX + 6.4, y - i * 14.7, ln)
        y -= 14.7 * len(lines) + 4.6 * mm

    y -= 9.0 * mm
    y = section(y, 'Education')
    y -= 7.4 * mm
    c.setFont('LatoBd', 11.6)
    c.setFillColor(INKG)
    c.drawString(CX, y, DEGREE)
    c.setFont('LatoBd', 8.3)
    c.setFillColor(BRONZE)
    c.drawRightString(W - M, y, GRAD)
    y -= 4.9 * mm
    c.setFont('CGi', 12.2)
    c.setFillColor(GREEN)
    c.drawString(CX, y, SCHOOL)

    # ---- expertise + languages in two sub-columns on the rail ----
    y -= 12.5 * mm
    y = section(y, 'Expertise & Languages')
    y -= 7.0 * mm
    ex_top = y
    SHORT = ['Pesticide Registration', 'Fertilizer Registration', 'Registration Dossiers',
             'Regulatory Compliance', 'Imported & Local Registration', 'Document Control',
             'Committee Representation']
    half = (len(SHORT) + 1) // 2
    colgap = 7 * mm
    colw = max(pdfmetrics.stringWidth(e, 'LatoR', 9.7) for e in SHORT) + 6.0
    for i, e in enumerate(SHORT):
        col = i // half
        row = i % half
        ex = CX + col * (colw + colgap)
        ey = ex_top - row * 6.4 * mm
        c.setFillColor(BRONZE_L)
        c.rect(ex + 0.4, ey + 1.6, 1.9, 1.9, stroke=0, fill=1)
        c.setFont('LatoR', 9.7)
        c.setFillColor(BODY)
        c.drawString(ex + 4.9, ey, e)

    LX = CX + 2 * colw + colgap + 5 * mm
    lyy = ex_top
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 9.9)
        c.setFillColor(INKG)
        c.drawString(LX, lyy, lang)
        c.setFont('LatoR', 9.0)
        c.setFillColor(MUTE)
        c.drawString(LX + pdfmetrics.stringWidth(lang, 'LatoBd', 9.9) + 4, lyy, '- ' + lvl)
        lyy -= 7.2 * mm

    lyy -= 4.5 * mm
    c.setFont('LatoBd', 8.0)
    c.setFillColor(GREEN)
    tracked(c, LX, lyy, 'TOOLS', 'LatoBd', 7.6, BRONZE, 2.2)
    lyy -= 5.6 * mm
    c.setFont('LatoR', 9.7)
    c.setFillColor(BODY)
    c.drawString(LX, lyy, 'MS Excel  ·  MS Word')

    c.setFont('LatoR', 7.4)
    c.setFillColor(HexColor('#A9A296'))
    c.drawCentredString(W / 2, 11 * mm, 'References available upon request')

    c.showPage()
    c.save()


if __name__ == '__main__':
    build_C(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_C.pdf'))
    build_D(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_D.pdf'))
    print('built C and D')
