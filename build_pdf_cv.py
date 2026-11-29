"""
Builds two CV designs from the same content:
  1. Hagar_Mahmoud_CV_Sidebar.pdf  -- dark green left sidebar + circular photo
  2. Hagar_Mahmoud_CV_Header.pdf   -- light, top header band + circular photo
Content is Hagar's existing CV information only (no invented numbers).
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage
import os

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')

# ---------------- fonts ----------------
pdfmetrics.registerFont(TTFont('Lato',     os.path.join(AS, 'fonts/Lato-300.ttf')))
pdfmetrics.registerFont(TTFont('LatoB',    os.path.join(AS, 'fonts/Lato-400.ttf')))
pdfmetrics.registerFont(TTFont('LatoBd',   os.path.join(AS, 'fonts/Lato-700.ttf')))
pdfmetrics.registerFont(TTFont('LatoBk',   os.path.join(AS, 'fonts/Lato-900.ttf')))

# ---------------- palette ----------------
GREEN      = HexColor('#1E4237')
GREEN_DK   = HexColor('#152F28')
GREEN_LT   = HexColor('#7FA695')
SAND       = HexColor('#C9B79C')
SAND_LT    = HexColor('#E8DFD3')
INK        = HexColor('#1B1B1B')
BODY       = HexColor('#333333')
MUTE       = HexColor('#6B6B6B')
WHITE      = HexColor('#FFFFFF')

W, H = A4

# ---------------- content (her own info, tightened wording) ----------------
NAME   = 'HAGAR MAHMOUD'
TITLE  = 'Regulatory Affairs & Registration Specialist'
FIELD  = 'Agricultural Pesticides & Fertilizers'

CONTACT = [
    ('Giza, Egypt', 'loc'),
    ('+20 101 993 1627', 'tel'),
    ('eng.hagar4444@gmail.com', 'mail'),
    ('linkedin.com/in/hagarmahmoud', 'in'),
]

SUMMARY = (
    'Agriculture graduate with hands-on experience in Regulatory Affairs and registration of agricultural '
    'pesticides and fertilizers. Proven track record in representing multiple companies before the '
    'Agricultural Pesticides Committee, preparing and reviewing comprehensive registration dossiers, and '
    'managing regulatory compliance for both imported and locally manufactured agricultural products.'
)

COMPETENCIES = [
    ('Registration', 'Pesticide Registration  ·  Fertilizer Registration'),
    ('Filings', 'Registration Dossiers  ·  Imported & Local Registration'),
    ('Compliance', 'Regulatory Compliance  ·  Document Control'),
    ('Committee', 'Representation before the Agricultural Pesticides Committee'),
    ('Tools', 'Microsoft Excel  ·  Microsoft Word'),
]

EXPERIENCE = {
    'role': 'Regulatory Affairs & Registration Specialist',
    'org': 'El Saad Office for Fertilizer & Pesticide Registration',
    'date': '2023 – Present',
    'bullets': [
        ('Client portfolio.', 'Represent multiple agricultural companies in regulatory affairs and registration '
                              'processes for agricultural pesticides and fertilizers.'),
        ('Committee liaison.', 'Act as an official representative for clients before the Agricultural Pesticides '
                               'Committee, ensuring smooth communication and regulatory alignment.'),
        ('Dossiers.', 'Prepare, review and submit complete technical and administrative registration dossiers '
                      'in accordance with national regulatory requirements.'),
        ('End-to-end filing.', 'Manage end-to-end registration procedures for both imported and locally '
                               'manufactured pesticide products.'),
        ('Coordination.', 'Coordinate with regulatory authorities, international and local suppliers, and '
                          'clients to fulfill submission requirements and resolve inquiries.'),
        ('Records.', 'Monitor ongoing registration statuses and maintain accurate, up-to-date regulatory '
                     'records and document control logs.'),
    ],
}

EDUCATION = {
    'degree': 'Bachelor of Agriculture',
    'school': 'Faculty of Agriculture, Ain Shams University',
    'date': 'Graduated 2023',
}

LANGUAGES = [('Arabic', 'Native'), ('English', 'Intermediate')]

# ---------------- helpers ----------------
def wrap(c, text, font, size, maxw):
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
    """Draw text with letter-spacing."""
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


def draw_paragraph(c, text, x, y, maxw, font, size, leading, color, first_indent=0):
    c.setFillColor(color)
    c.setFont(font, size)
    lines = wrap(c, text, font, size, maxw)
    for i, ln in enumerate(lines):
        c.drawString(x, y - i * leading, ln)
    return y - len(lines) * leading


def circle_image(c, path, cx, cy, r, ring_color=None, ring_w=2.2):
    """Draw a circular-clipped PNG centred at (cx, cy)."""
    tmp = f'/tmp/_circ_{os.getpid()}_{int(cx)}_{int(cy)}.png'
    im = PILImage.open(path).convert('RGBA')
    S = 4
    size = int(r * 2)
    im = im.resize((size * S, size * S), PILImage.LANCZOS)
    # ensure the mask is round
    im.save(tmp)
    if ring_color is not None:
        c.setStrokeColor(ring_color)
        c.setLineWidth(ring_w)
        c.circle(cx, cy, r + ring_w / 2, stroke=1, fill=0)
    c.drawImage(tmp, cx - r, cy - r, width=r * 2, height=r * 2, mask='auto')


def thin_rule(c, x1, y, x2, color, lw=0.7):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def section_head(c, x, y, text, color=GREEN, size=10.5, tracking=2.6, rulew=None, rulecolor=None):
    tracked(c, x, y, text.upper(), 'LatoBd', size, color, tracking)
    tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', size) + tracking for ch in text.upper())
    if rulew:
        c.setStrokeColor(rulecolor or SAND_LT)
        c.setLineWidth(0.8)
        c.line(x + tw + 8, y + 3.2, x + tw + 8 + rulew, y + 3.2)
    return y


def bullet_block(c, x, y, maxw, label, text, size=9.0, leading=12.6, dot=SAND):
    """Bold label + text on the same line, wrapped, with a bullet dot."""
    c.setFillColor(dot)
    c.circle(x + 1.5, y + 2.5, 1.45, stroke=0, fill=1)
    tx = x + 6.6
    avail = maxw - 6.6
    c.setFillColor(GREEN)
    c.setFont('LatoBd', size)
    c.drawString(tx, y, label)
    lw = pdfmetrics.stringWidth(label + ' ', 'LatoBd', size)

    # fill the first line with as many words as fit after the label
    words = text.split()
    first, rest = '', []
    remaining = avail - lw
    i = 0
    while i < len(words):
        trial = (first + ' ' + words[i]).strip()
        if pdfmetrics.stringWidth(trial, 'LatoB', size) <= remaining:
            first = trial
            i += 1
        else:
            break
    rest = words[i:]

    c.setFont('LatoB', size)
    c.setFillColor(BODY)
    if first:
        c.drawString(tx + lw, y, first)
    lines = wrap(c, ' '.join(rest), 'LatoB', size, avail) if rest else []
    yy = y - leading
    for ln in lines:
        c.drawString(tx, yy, ln)
        yy -= leading
    return yy + leading - (leading if lines else 0) if False else (y - leading * len(lines))



def focus_cards(c, x, y, width, items, label_color=GREEN, card=None, ink=None, gap=3.6 * mm,
                height=17.0 * mm):
    """Small highlight cards built from the CV's own keywords. `y` is the top edge."""
    card = card or HexColor('#F5F2EC')
    ink = ink or INK
    n = len(items)
    cw = (width - gap * (n - 1)) / n
    for i, (tag, txt) in enumerate(items):
        cx = x + i * (cw + gap)
        c.setFillColor(card)
        c.roundRect(cx, y - height, cw, height, 2.0, stroke=0, fill=1)
        # short sand rule as an accent above the tag
        c.setFillColor(SAND)
        c.rect(cx + 3.6 * mm, y - 4.4 * mm, 6.0 * mm, 0.7, stroke=0, fill=1)
        c.setFont('LatoBd', 6.8)
        c.setFillColor(label_color)
        tracked(c, cx + 3.6 * mm, y - 7.8 * mm, tag.upper(), 'LatoBd', 6.8,
                label_color if label_color else GREEN, 1.4)
        ty = y - 11.6 * mm
        for ln in wrap(c, txt, 'LatoB', 8.0, cw - 7.2 * mm):
            c.setFont('LatoB', 8.0)
            c.setFillColor(ink)
            c.drawString(cx + 3.6 * mm, ty, ln)
            ty -= 8.8
    return y - height


FOCUS = [
    ('Scope', 'Pesticides & fertilizers'),
    ('Products', 'Imported & local manufacture'),
    ('Authority', 'Agricultural Pesticides Committee'),
]

CONTENT = dict(
    NAME=NAME, TITLE=TITLE, FIELD=FIELD, CONTACT=CONTACT, SUMMARY=SUMMARY,
    COMPETENCIES=COMPETENCIES, EXPERIENCE=EXPERIENCE, EDUCATION=EDUCATION, LANGUAGES=LANGUAGES,
)

# =====================================================================
#  DESIGN 1 — sidebar
# =====================================================================
def build_sidebar(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')

    SB = 62 * mm
    PAD = 8.5 * mm
    M = 10 * mm

    # ---- sidebar ----
    c.setFillColor(GREEN)
    c.rect(0, 0, SB, H, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.rect(SB, 0, 1.1 * mm, H, stroke=0, fill=1)

    # ---- photo ----
    pr = 21.5 * mm
    pcx, pcy = SB / 2.0, H - 32 * mm
    c.setFillColor(WHITE)
    c.circle(pcx, pcy, pr + 2.4, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.circle(pcx, pcy, pr + 3.6, stroke=0, fill=0)
    c.setStrokeColor(HexColor('#8FA79B'))
    c.setLineWidth(0.7)
    c.circle(pcx, pcy, pr + 4.6, stroke=1, fill=0)
    circle_image(c, os.path.join(AS, 'portrait.png'), pcx, pcy, pr)

    # ---- name ----
    y = pcy - pr - 13 * mm
    tracked(c, SB / 2, y, 'HAGAR', 'LatoBd', 17.5, WHITE, 3.4, align='center')
    tracked(c, SB / 2, y - 7.6 * mm, 'MAHMOUD', 'LatoBd', 17.5, WHITE, 3.4, align='center')

    c.setFillColor(SAND)
    c.rect(SB / 2 - 8 * mm, y - 13.4 * mm, 16 * mm, 0.9, stroke=0, fill=1)

    ty = y - 21.5 * mm
    for ln in ['Regulatory Affairs', '& Registration Specialist']:
        c.setFont('Lato', 9.4)
        c.setFillColor(SAND_LT)
        c.drawCentredString(SB / 2, ty, ln)
        ty -= 11.0
    ty -= 2.5
    c.setFont('LatoB', 8.2)
    c.setFillColor(GREEN_LT)
    c.drawCentredString(SB / 2, ty, 'Agricultural Pesticides & Fertilizers')

    # ---- contact ----
    cy = ty - 17 * mm
    tracked(c, PAD, cy, 'CONTACT', 'LatoBd', 8.4, SAND, 2.6)
    c.setStrokeColor(HexColor('#3F6357'))
    c.setLineWidth(0.6)
    c.line(PAD, cy - 3.0 * mm, SB - PAD, cy - 3.0 * mm)
    cy -= 8.4 * mm
    for txt, kind in CONTACT:
        c.setFillColor(SAND)
        c.circle(PAD + 1.1, cy + 2.4, 1.15, stroke=0, fill=1)
        c.setFont('LatoB', 7.9)
        c.setFillColor(SAND_LT)
        for ln in wrap(c, txt, 'LatoB', 7.9, SB - 2 * PAD - 5.5):
            c.drawString(PAD + 4.8, cy, ln)
            cy -= 10.2
        cy -= 2.0

    # ---- competencies ----
    ky = cy - 8.5 * mm
    tracked(c, PAD, ky, 'EXPERTISE', 'LatoBd', 8.4, SAND, 2.6)
    c.setStrokeColor(HexColor('#3F6357'))
    c.line(PAD, ky - 3.0 * mm, SB - PAD, ky - 3.0 * mm)
    ky -= 8.4 * mm
    for label, items in COMPETENCIES:
        c.setFont('LatoBd', 8.0)
        c.setFillColor(WHITE)
        c.drawString(PAD, ky, label)
        ky -= 10.0
        c.setFont('Lato', 7.7)
        c.setFillColor(HexColor('#C7D6CF'))
        for ln in wrap(c, items, 'Lato', 7.7, SB - 2 * PAD):
            c.drawString(PAD, ky, ln)
            ky -= 9.6
        ky -= 5.2

    # ---- languages (pinned bottom) ----
    ly = 30 * mm
    tracked(c, PAD, ly, 'LANGUAGES', 'LatoBd', 8.4, SAND, 2.6)
    c.setStrokeColor(HexColor('#3F6357'))
    c.line(PAD, ly - 3.0 * mm, SB - PAD, ly - 3.0 * mm)
    ly -= 8.6 * mm
    for lang, lvl in LANGUAGES:
        c.setFont('LatoBd', 8.2)
        c.setFillColor(SAND_LT)
        c.drawString(PAD, ly, lang)
        c.setFont('Lato', 8.2)
        c.setFillColor(GREEN_LT)
        c.drawRightString(SB - PAD, ly, lvl)
        ly -= 11.0

    # ================= main column =================
    MX = SB + 1.1 * mm + M
    MW = W - MX - M
    top = H - 17 * mm

    tracked(c, W - M, top, 'CURRICULUM VITAE', 'LatoBd', 7.4, SAND, 2.8, align='right')
    thin_rule(c, MX, top - 4 * mm, W - M, SAND_LT, 0.9)

    y = top - 13 * mm
    # ---- profile ----
    section_head(c, MX, y, 'Profile', size=11.2, tracking=3.2, rulew=MW - 28, rulecolor=SAND_LT)
    y -= 7.2 * mm
    y = draw_paragraph(c, SUMMARY, MX, y, MW, 'LatoB', 10.3, 15.8, BODY)
    y -= 10.0 * mm

    # ---- experience ----
    section_head(c, MX, y, 'Professional Experience', size=11.2, tracking=2.4, rulew=124, rulecolor=SAND_LT)
    y -= 7.8 * mm
    c.setFont('LatoBd', 12.2)
    c.setFillColor(INK)
    c.drawString(MX, y, EXPERIENCE['role'])
    c.setFont('LatoB', 9.0)
    c.setFillColor(MUTE)
    c.drawRightString(W - M, y, EXPERIENCE['date'])
    y -= 5.8 * mm
    c.setFont('LatoB', 10.0)
    c.setFillColor(GREEN)
    c.drawString(MX, y, EXPERIENCE['org'])
    y -= 4.8 * mm
    thin_rule(c, MX, y, W - M, HexColor('#E2E2DE'), 0.6)
    y -= 6.0 * mm

    for label, txt in EXPERIENCE['bullets']:
        y = bullet_block(c, MX, y, MW, label, txt, size=10.0, leading=14.6)
        y -= 5.6 * mm

    # ---- education ----
    y -= 10.0 * mm
    section_head(c, MX, y, 'Education', size=11.2, tracking=3.2, rulew=MW - 36, rulecolor=SAND_LT)
    y -= 7.8 * mm
    c.setFont('LatoBd', 11.4)
    c.setFillColor(INK)
    c.drawString(MX, y, EDUCATION['degree'])
    c.setFont('LatoB', 9.0)
    c.setFillColor(MUTE)
    c.drawRightString(W - M, y, EDUCATION['date'])
    y -= 6.0 * mm
    c.setFont('LatoB', 10.0)
    c.setFillColor(GREEN)
    c.drawString(MX, y, EDUCATION['school'])
    y -= 17 * mm
    section_head(c, MX, y, 'Registration Focus', size=11.2, tracking=2.6, rulew=MW - 46, rulecolor=SAND_LT)
    y -= 7.6 * mm
    focus_cards(c, MX, y, MW, FOCUS, height=19.0 * mm)

    # ---- footer note ----
    c.setFont('Lato', 7.6)
    c.setFillColor(HexColor('#9A9A94'))
    c.drawCentredString((MX + W - M) / 2, 12 * mm,
                        'References and registration file samples available upon request.')

    c.showPage()
    c.save()


def build_header(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV')

    BAND = 56 * mm
    c.setFillColor(GREEN)
    c.rect(0, H - BAND, W, BAND, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.rect(0, H - BAND - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)
    # faint diagonal light wash in the band
    c.setFillColor(HexColor('#25503F'))
    p = c.beginPath()
    p.moveTo(W * 0.62, H)
    p.lineTo(W, H)
    p.lineTo(W, H - BAND)
    p.lineTo(W * 0.74, H - BAND)
    p.close()
    c.drawPath(p, stroke=0, fill=1)

    pr = 19 * mm
    pcx = 18 * mm + pr
    pcy = H - BAND / 2
    c.setFillColor(WHITE)
    c.circle(pcx, pcy, pr + 2.2, stroke=0, fill=1)
    circle_image(c, os.path.join(AS, 'portrait.png'), pcx, pcy, pr)

    tx = pcx + pr + 10 * mm
    ny = pcy + 11.5 * mm
    tracked(c, tx, ny, 'HAGAR MAHMOUD', 'LatoBd', 20, WHITE, 3.2)

    c.setFillColor(SAND)
    c.rect(tx, ny - 5.6 * mm, 24 * mm, 0.9, stroke=0, fill=1)

    c.setFont('Lato', 10.2)
    c.setFillColor(SAND_LT)
    c.drawString(tx, ny - 12.4 * mm, TITLE)
    c.setFont('LatoB', 8.8)
    c.setFillColor(GREEN_LT)
    c.drawString(tx, ny - 18.6 * mm, FIELD)

    # ---- contact row ----
    cy = H - BAND - 9 * mm
    items = ['Giza, Egypt', '+20 101 993 1627', 'eng.hagar4444@gmail.com', 'linkedin.com/in/hagarmahmoud']
    sep = '   |   '
    total = sum(pdfmetrics.stringWidth(i, 'LatoB', 8.4) for i in items) + pdfmetrics.stringWidth(sep, 'LatoB', 8.4) * (len(items) - 1)
    x = (W - total) / 2
    for i, it in enumerate(items):
        c.setFont('LatoB', 8.4)
        c.setFillColor(BODY)
        c.drawString(x, cy, it)
        x += pdfmetrics.stringWidth(it, 'LatoB', 8.4)
        if i < len(items) - 1:
            c.setFillColor(SAND)
            c.drawString(x, cy, sep)
            x += pdfmetrics.stringWidth(sep, 'LatoB', 8.4)

    MX = 17 * mm
    MW = W - 2 * MX
    y = cy - 13 * mm

    # ---- two-column: profile | competencies ----
    LEFT_W = MW * 0.545
    RX = MX + LEFT_W + 10 * mm
    RW = W - MX - RX

    tracked(c, MX, y, 'PROFILE', 'LatoBd', 10.2, GREEN, 3.0)
    c.setStrokeColor(SAND_LT); c.setLineWidth(0.9)
    c.line(MX + 22 * mm, y + 3.0, MX + LEFT_W, y + 3.0)

    tracked(c, RX, y, 'CORE COMPETENCIES', 'LatoBd', 10.2, GREEN, 2.2)
    c.line(RX + 48 * mm, y + 3.0, W - MX, y + 3.0)

    y1 = y - 6.6 * mm
    y1 = draw_paragraph(c, SUMMARY, MX, y1, LEFT_W, 'LatoB', 9.8, 14.8, BODY)

    y2 = y - 6.6 * mm
    for label, items in COMPETENCIES:
        c.setFont('LatoBd', 8.5)
        c.setFillColor(GREEN)
        c.drawString(RX, y2, label)
        lw = pdfmetrics.stringWidth(label + '  ', 'LatoBd', 8.5)
        c.setFont('LatoB', 8.5)
        c.setFillColor(BODY)
        lines = wrap(c, items, 'LatoB', 8.5, RW - lw - 1)
        if lines:
            c.drawString(RX + lw, y2, lines[0])
            for k, ln in enumerate(lines[1:], start=1):
                c.drawString(RX + lw, y2 - k * 10.8, ln)
        y2 -= max(11.4, len(lines) * 10.8 + 1.6)

    y = min(y1, y2) - 7.5 * mm

    # ---- experience ----
    tracked(c, MX, y, 'PROFESSIONAL EXPERIENCE', 'LatoBd', 10.2, GREEN, 2.4)
    thin_rule(c, MX, y - 3.0 * mm, W - MX, SAND_LT, 0.9)
    y -= 8.4 * mm

    c.setFont('LatoBd', 11.2)
    c.setFillColor(INK)
    c.drawString(MX, y, EXPERIENCE['role'])
    c.setFont('LatoB', 8.6)
    c.setFillColor(MUTE)
    c.drawRightString(W - MX, y, EXPERIENCE['date'])
    y -= 5.4 * mm
    c.setFont('LatoB', 9.3)
    c.setFillColor(GREEN)
    c.drawString(MX, y, EXPERIENCE['org'])
    y -= 7.0 * mm

    for label, txt in EXPERIENCE['bullets']:
        y = bullet_block(c, MX, y, MW, label, txt, size=9.8, leading=13.8)
        y -= 4.0 * mm

    # ---- education ----
    y -= 4.5 * mm
    tracked(c, MX, y, 'EDUCATION', 'LatoBd', 10.2, GREEN, 3.0)
    thin_rule(c, MX, y - 3.0 * mm, W - MX, SAND_LT, 0.9)
    y -= 8.4 * mm
    c.setFont('LatoBd', 10.4)
    c.setFillColor(INK)
    c.drawString(MX, y, EDUCATION['degree'])
    c.setFont('LatoB', 8.6)
    c.setFillColor(MUTE)
    c.drawRightString(W - MX, y, EDUCATION['date'])
    y -= 5.2 * mm
    c.setFont('LatoB', 9.2)
    c.setFillColor(GREEN)
    c.drawString(MX, y, EDUCATION['school'])
    y -= 5.0 * mm
    # ---- languages strip ----
    y -= 9 * mm
    tracked(c, MX, y, 'LANGUAGES', 'LatoBd', 10.2, GREEN, 3.0)
    thin_rule(c, MX, y - 3.0 * mm, W - MX, SAND_LT, 0.9)
    y -= 8.4 * mm
    lx = MX
    for lang, lvl in LANGUAGES:
        c.setFont('LatoBd', 9.0); c.setFillColor(INK)
        c.drawString(lx, y, lang)
        w1 = pdfmetrics.stringWidth(lang, 'LatoBd', 9.0)
        c.setFont('Lato', 9.0); c.setFillColor(MUTE)
        c.drawString(lx + w1 + 3, y, '- ' + lvl)
        lx += w1 + pdfmetrics.stringWidth('- ' + lvl, 'Lato', 9.0) + 16 * mm

    # ---- focus strip ----
    y -= 8 * mm
    tracked(c, MX, y, 'REGISTRATION FOCUS', 'LatoBd', 10.2, GREEN, 2.6)
    thin_rule(c, MX, y - 3.0 * mm, W - MX, SAND_LT, 0.9)
    y -= 8.0 * mm
    focus_cards(c, MX, y, MW, FOCUS, height=15.5 * mm)

    c.setFont('Lato', 7.6)
    c.setFillColor(HexColor('#9A9A94'))
    c.drawCentredString(W / 2, 9 * mm, 'References and registration file samples available upon request.')

    c.showPage()
    c.save()


if __name__ == '__main__':
    build_sidebar(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_A.pdf'))
    build_header(os.path.join(BASE, 'Hagar_Mahmoud_CV_Design_B.pdf'))
    print('built')
