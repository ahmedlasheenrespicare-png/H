"""
Three more English CV designs where 3D depth comes from different techniques:

  I — Extruded slab   : cards with a real thick side (dark edge), a tilted backdrop
                        sheet and a tilted photo tile.
  J — Glassmorphism   : blurred colour blobs behind translucent frosted panels.
  K — Neumorphism     : soft-UI cards embossed from the background with a light
                        highlight on one side and a dark shadow on the other.

Output: Hagar_Mahmoud_CV_3D_I.pdf / _J.pdf / _K.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

for name, f in [('Lato', 'Lato-300'), ('LatoR', 'Lato-400'), ('LatoBd', 'Lato-700'),
                ('LatoBk', 'Lato-900'), ('PF7', 'PF-700')]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(F, f + '.ttf')))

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
GRAD = '2023'
SKILLS = ['Pesticide Registration', 'Fertilizer Registration', 'Registration Dossiers',
          'Regulatory Compliance', 'Imported & Local Registration', 'Document Control',
          'Committee Representation', 'MS Excel & MS Word']
LANGS = [('Arabic', 'Native'), ('English', 'Intermediate')]
FOCUS = [('Scope', 'Pesticides & fertilizers'), ('Products', 'Imported & local manufacture'),
         ('Authority', 'Agricultural Pesticides Committee')]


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


def hair(c, x1, y, x2, color, lw=0.6):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def rrect_img(x_top, w, h, radius, body, shadows, pad=26, scale=3):
    """
    Build a rounded-rect image: `shadows` is a list of (dx, dy, blur, rgba).
    Returns (path, pad) — draw at (x - pad, y_top - h - pad) with size w+2*pad, h+2*pad.
    """
    iw = int((w + 2 * pad) * scale)
    ih = int((h + 2 * pad) * scale)
    im = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    for dx, dy, blur, col in shadows:
        sh = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle([(pad + dx) * scale, (pad + dy) * scale,
                             (pad + w + dx) * scale, (pad + h + dy) * scale],
                            radius=radius * scale, fill=col)
        sh = sh.filter(ImageFilter.GaussianBlur(blur * scale))
        im = PILImage.alpha_composite(im, sh)
    body_img = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body_img)
    bd.rounded_rectangle([pad * scale, pad * scale, (pad + w) * scale, (pad + h) * scale],
                         radius=radius * scale, fill=body)
    im = PILImage.alpha_composite(im, body_img)
    path = f'/tmp/rr_{abs(hash((round(w), round(h), round(radius), shadows[0][3])))%999999}.png'
    im.save(path)
    return path, pad


def draw_rr(c, x, y_top, w, h, radius, body, shadows, pad=26):
    path, pad = rrect_img(x, w, h, radius, body, shadows, pad)
    c.drawImage(path, x - pad, y_top - h - pad, width=w + 2 * pad, height=h + 2 * pad, mask='auto')


def soft_card(c, x, y_top, w, h, radius=6.0, blur=7.0, dy=3.4, alpha=95,
              body=(255, 255, 255, 255), pad=26):
    draw_rr(c, x, y_top, w, h, radius, body,
            [(0, dy, blur, (16, 44, 37, alpha))], pad=pad)


def extruded(c, x, y_top, w, h, radius, face, side, edge=3.2, blur=9.0, dy=4.0, alpha=95, pad=30):
    """Card with a solid 'thickness' on the right + bottom, plus a soft shadow."""
    # thickness block
    c.setFillColor(side)
    c.roundRect(x + edge * 0.35, y_top - h - edge, w, h, radius, stroke=0, fill=1)
    c.rect(x + w - edge * 0.65, y_top - h - edge, edge, h, stroke=0, fill=1)
    c.rect(x, y_top - h - edge, w, edge, stroke=0, fill=1)
    # face with shadow
    draw_rr(c, x, y_top, w, h, radius, face, [(0, dy, blur, (16, 44, 37, alpha))], pad=pad)


def photo_circle_flat(c, cx, cy, r, ring=None, shadow=True):
    S = 4
    d = int(r * 2 + 24)
    im = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    if shadow:
        sh = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse([12 * S, 15 * S, (d - 12) * S, (d - 9) * S], fill=(14, 40, 33, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(6 * S))
        im = PILImage.alpha_composite(im, sh)
    src = PILImage.open(os.path.join(AS, 'portrait.png')).convert('RGBA').resize(
        (int(r * 2 * S), int(r * 2 * S)), PILImage.LANCZOS)
    if ring is not None:
        rr = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        ImageDraw.Draw(rr).ellipse([12 * S, 12 * S, (d - 12) * S, (d - 12) * S], fill=ring)
        im = PILImage.alpha_composite(im, rr)
    im.paste(src, (int(12 * S), int(12 * S)), src)
    path = f'/tmp/pc3d_{int(r)}_{int(cx)}.png'
    im.save(path)
    c.drawImage(path, cx - d / 2.0, cy - d / 2.0, width=d, height=d, mask='auto')


def bullets(c, x, y, maxw, items, dot, size=9.5, leading=13.9, gap=2.4 * mm, color=HexColor('#3B4A43')):
    for b in items:
        c.setFillColor(dot)
        c.circle(x + 1.4, y + 2.6, 1.35, stroke=0, fill=1)
        c.setFillColor(HexColor('#FFFFFF'))
        c.circle(x + 1.4, y + 2.6, 0.5, stroke=0, fill=1)
        for i, ln in enumerate(wrap(b, 'LatoR', size, maxw - 8.4)):
            c.setFont('LatoR', size)
            c.setFillColor(color)
            c.drawString(x + 8.4, y - i * leading, ln)
        y -= leading * len(wrap(b, 'LatoR', size, maxw - 8.4)) + gap
    return y


def label(c, x, y, text, color, size=8.6, tracking=2.4):
    tracked(c, x, y, text.upper(), 'LatoBd', size, color, tracking)


def chip3d(c, x, y, text, fg, bg, size=7.6, padx=3.0, pady=1.9, font='LatoR'):
    tw = pdfmetrics.stringWidth(text, font, size)
    wpt = tw + padx * 2 * mm
    hpt = size + pady * 2 * mm + 2
    soft_card(c, x, y + hpt, wpt, hpt, radius=hpt, blur=3.0, dy=2.0, alpha=80, pad=14)
    c.setFillColor(bg)
    c.roundRect(x, y, wpt, hpt, hpt / 2, stroke=0, fill=1)
    c.setFont(font, size)
    c.setFillColor(fg)
    c.drawString(x + padx * mm, y + pady * mm + 1.0, text)
    return wpt


# =====================================================================
#  shared layout — the theme decides how surfaces are drawn
# =====================================================================
def layout(c, t):
    M = 12 * mm
    CW = W - 2 * M
    BOT = 14 * mm
    GAP = 6.5 * mm

    prof_lines = wrap(SUMMARY, 'LatoR', 9.4, CW - 15 * mm)
    prof_h = 15.6 * mm + len(prof_lines) * 5.0 * mm + 3.4 * mm
    exp_lines = [len(wrap(b, 'LatoR', 9.5, CW - 24 * mm)) for b in BULLETS]
    exp_h = 24.4 * mm + sum(n * 5.0 * mm + 2.4 * mm for n in exp_lines) + 4.0 * mm
    bottom_h = 30 * mm
    focus_h = 23 * mm
    head_h = 42 * mm

    total = head_h + prof_h + exp_h + bottom_h + focus_h
    avail = H - 12 * mm - BOT
    slack = avail - total
    GAP = max(5.5 * mm, min(13.5 * mm, (slack / 4) if slack > 0 else 5.5 * mm))

    y = H - 12 * mm
    ink, body, mute, accent = t['ink'], t['body'], t['mute'], t['accent']

    # ---------- header ----------
    t['header_backdrop'](c, M, y, CW, head_h)
    t['card'](c, M, y, CW, head_h)
    c.setFillColor(accent)
    c.roundRect(M + 6, y - head_h + 7, 3.2, head_h - 14, 1.6, stroke=0, fill=1)

    pr = 15.0 * mm
    pcx = M + 10 * mm + pr
    pcy = y - head_h / 2
    t['photo'](c, pcx, pcy, pr)

    nx = pcx + pr + 9 * mm
    ny = pcy + 14.0 * mm
    tracked(c, nx, ny, NAME, 'LatoBd', 19.0, ink, 2.8)
    c.setFont('LatoR', 10.0)
    c.setFillColor(t['sub'])
    c.drawString(nx, ny - 7.4 * mm, TITLE)
    tracked(c, nx, ny - 13.4 * mm, FIELD.upper(), 'LatoBd', 7.4, accent, 2.0)

    cy_chip = y - head_h + 4.6 * mm
    cx = nx
    for txt in CONTACT:
        wpt = chip3d(c, cx, cy_chip, txt, body, t['chip'], size=7.4, padx=2.8, font='LatoR')
        cx += wpt + 3.2 * mm

    y -= head_h + GAP

    # ---------- profile ----------
    t['card'](c, M, y, CW, prof_h)
    label(c, M + 7 * mm, y - 7.4 * mm, 'Profile', accent)
    t['rule'](c, M + 7 * mm, y - 10.2 * mm, W - M - 7 * mm)
    ty = y - 15.4 * mm
    for ln in prof_lines:
        c.setFont('LatoR', 9.4)
        c.setFillColor(body)
        c.drawString(M + 7 * mm, ty, ln)
        ty -= 5.0 * mm

    y -= prof_h + GAP

    # ---------- experience ----------
    t['card'](c, M, y, CW, exp_h)
    label(c, M + 7 * mm, y - 7.4 * mm, 'Professional Experience', accent)
    t['rule'](c, M + 7 * mm, y - 10.2 * mm, W - M - 7 * mm)

    ry = y - 16.2 * mm
    c.setFont('LatoBd', 11.4)
    c.setFillColor(ink)
    c.drawString(M + 7 * mm, ry, ROLE)
    c.setFont('LatoR', 9.4)
    c.setFillColor(t['sub'])
    c.drawString(M + 7 * mm, ry - 4.8 * mm, ORG)

    dw = pdfmetrics.stringWidth(DATE, 'LatoBd', 7.4) + 6.2 * mm
    chip3d(c, W - M - 7 * mm - dw, ry - 3.2 * mm, DATE, HexColor('#FFFFFF'), accent, size=7.4)

    by = ry - 11.6 * mm
    by = bullets(c, M + 7.5 * mm, by, CW - 15 * mm, BULLETS, accent, size=9.5, leading=13.9,
                 gap=2.4 * mm, color=body)

    y -= exp_h + GAP

    # ---------- bottom row ----------
    gapb = 5.5 * mm
    w1 = CW * 0.335
    w2 = CW * 0.415
    w3 = CW - w1 - w2 - 2 * gapb

    t['card'](c, M, y, w1, bottom_h)
    label(c, M + 5.6 * mm, y - 7.0 * mm, 'Education', accent, size=8.2)
    t['rule'](c, M + 5.6 * mm, y - 9.6 * mm, M + w1 - 5.6 * mm)
    c.setFont('LatoBd', 9.8)
    c.setFillColor(ink)
    c.drawString(M + 5.6 * mm, y - 15.2 * mm, DEGREE)
    c.setFont('LatoBd', 7.0)
    c.setFillColor(accent)
    c.drawRightString(M + w1 - 5.6 * mm, y - 14.8 * mm, GRAD)
    c.setFont('LatoR', 8.4)
    c.setFillColor(t['sub'])
    for i, ln in enumerate(wrap(SCHOOL, 'LatoR', 8.4, w1 - 11 * mm)):
        c.drawString(M + 5.6 * mm, y - 20.2 * mm - i * 4.2 * mm, ln)

    s2 = M + w1 + gapb
    t['card'](c, s2, y, w2, bottom_h)
    label(c, s2 + 5.6 * mm, y - 7.0 * mm, 'Expertise', accent, size=8.2)
    t['rule'](c, s2 + 5.6 * mm, y - 9.6 * mm, s2 + w2 - 5.6 * mm)
    for i, sk in enumerate(SKILLS):
        row, col = i % 4, i // 4
        bx = s2 + 5.6 * mm + col * ((w2 - 11 * mm) / 2)
        byy = y - 14.4 * mm - row * 4.4 * mm
        c.setFillColor(accent)
        c.circle(bx + 1.0, byy + 2.1, 0.9, stroke=0, fill=1)
        c.setFont('LatoR', 7.6)
        c.setFillColor(body)
        c.drawString(bx + 3.8, byy, sk)

    s3 = s2 + w2 + gapb
    t['card'](c, s3, y, w3, bottom_h)
    label(c, s3 + 5.6 * mm, y - 7.0 * mm, 'Languages', accent, size=8.2)
    t['rule'](c, s3 + 5.6 * mm, y - 9.6 * mm, s3 + w3 - 5.6 * mm)
    lyy = y - 15.2 * mm
    for lang, lvl in LANGS:
        c.setFont('LatoBd', 8.8)
        c.setFillColor(ink)
        c.drawString(s3 + 5.6 * mm, lyy, lang)
        c.setFont('LatoR', 8.2)
        c.setFillColor(mute)
        c.drawString(s3 + 5.6 * mm, lyy - 4.2 * mm, lvl)
        lyy -= 10.0 * mm

    y -= bottom_h + GAP

    # ---------- focus strip ----------
    gapf = 5.5 * mm
    fw = (CW - 2 * gapf) / 3
    for i, (tag, txt) in enumerate(FOCUS):
        fx = M + i * (fw + gapf)
        t['card'](c, fx, y, fw, focus_h)
        c.setFillColor(accent)
        c.roundRect(fx + 5.0 * mm, y - 7.0 * mm, 7 * mm, 1.1, 0.55, stroke=0, fill=1)
        tracked(c, fx + 5.0 * mm, y - 11.2 * mm, tag.upper(), 'LatoBd', 6.9, t['sub'], 1.8)
        tyy = y - 16.2 * mm
        for ln in wrap(txt, 'LatoR', 8.0, fw - 10 * mm):
            c.setFont('LatoR', 8.0)
            c.setFillColor(body)
            c.drawString(fx + 5.0 * mm, tyy, ln)
            tyy -= 4.4 * mm

    c.setFont('LatoR', 7.2)
    c.setFillColor(t['foot'])
    c.drawCentredString(W / 2, 8.5 * mm, 'References available on request')


# =====================================================================
#  I — extruded slab
# =====================================================================
def build_I(path):
    SAND = HexColor('#EFE9DD')
    FACE = (255, 255, 255, 255)
    SIDE = HexColor('#D8CFBD')
    DEEP = HexColor('#17423A')
    GOLD = HexColor('#B98F45')
    INK = HexColor('#14211C')
    BODY = HexColor('#3B4A43')
    SUB = HexColor('#2C5F52')
    MUTE = HexColor('#7F8D86')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV (3D extruded)')
    c.setFillColor(SAND)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # tilted backdrop sheet for depth
    c.saveState()
    c.translate(W / 2, H / 2)
    c.rotate(-2.6)
    c.translate(-W / 2, -H / 2)
    c.setFillColor(HexColor('#E4DCCC'))
    c.roundRect(9 * mm, 9 * mm, W - 18 * mm, H - 18 * mm, 7, stroke=0, fill=1)
    c.setFillColor(HexColor('#F7F3EA'))
    c.roundRect(11 * mm, 11 * mm, W - 22 * mm, H - 22 * mm, 7, stroke=0, fill=1)
    c.restoreState()

    def card(c, x, y_top, w, h):
        extruded(c, x, y_top, w, h, 6.0, FACE, SIDE, edge=3.0, blur=8.0, dy=4.0, alpha=90, pad=30)

    def header_backdrop(c, x, y_top, w, h):
        # two more slabs peeking out behind the header
        extruded(c, x + 3.4 * mm, y_top - 3.0 * mm, w - 6.8 * mm, h, 6.0,
                 (250, 247, 240, 255), HexColor('#D8CFBD'), edge=2.4, blur=5.0, dy=2.4, alpha=70, pad=24)

    def rule(c, x1, y, x2):
        hair(c, x1, y, x2, HexColor('#EDE6D8'), 0.8)

    t = dict(ink=INK, body=BODY, sub=SUB, mute=MUTE, accent=DEEP, chip=HexColor('#F1ECE1'),
             foot=HexColor('#8C948D'), card=card, header_backdrop=header_backdrop, rule=rule,
             photo=lambda c, cx, cy, r: photo_circle_flat(c, cx, cy, r, ring=(255, 255, 255, 255)))
    layout(c, t)
    c.showPage()
    c.save()


# =====================================================================
#  J — glassmorphism
# =====================================================================
def build_J(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV (3D glass)')

    # --- colourful backdrop, blurred blobs ---
    S = 2
    w, h = int(W * S), int(H * S)
    base = PILImage.new('RGB', (w, h), (238, 246, 244))
    blobs = PILImage.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(blobs)
    d.ellipse([-w * 0.30, -h * 0.18, w * 0.55, h * 0.42], fill=(26, 122, 108, 235))
    d.ellipse([w * 0.52, h * 0.02, w * 1.25, h * 0.52], fill=(80, 168, 132, 215))
    d.ellipse([-w * 0.25, h * 0.60, w * 0.55, h * 1.15], fill=(19, 74, 66, 220))
    d.ellipse([w * 0.55, h * 0.62, w * 1.30, h * 1.20], fill=(196, 158, 84, 200))
    blobs = blobs.filter(ImageFilter.GaussianBlur(w * 0.07))
    img = PILImage.alpha_composite(base.convert('RGBA'), blobs)
    # light frost over everything
    frost = PILImage.new('RGBA', (w, h), (255, 255, 255, 92))
    img = PILImage.alpha_composite(img, frost).convert('RGB')
    bg = '/tmp/cv3d_glass_bg.png'
    img.save(bg)
    c.drawImage(bg, 0, 0, width=W, height=H)

    WHITE_ISH = (255, 255, 255, 150)
    INK = HexColor('#10312A')
    BODY = HexColor('#28433C')
    SUB = HexColor('#1F5A4C')
    MUTE = HexColor('#556E65')

    def card(c, x, y_top, w, h):
        # frosted panel: pale fill + outer dark glow + light top edge
        draw_rr(c, x, y_top, w, h, 6.0, WHITE_ISH,
                [(0, 5.0, 12.0, (10, 40, 34, 85)), (0, -1.2, 5.0, (255, 255, 255, 190))], pad=34)
        c.setStrokeColor(HexColor('#FFFFFF'))
        c.setLineWidth(1.0)
        c.roundRect(x, y_top - h, w, h, 6.0, stroke=1, fill=0)
        c.setStrokeColor(HexColor('#A9C9BE'))
        c.setLineWidth(0.4)
        c.roundRect(x + 0.9, y_top - h - 0.9, w - 1.8, h - 1.8, 5.4, stroke=1, fill=0)

    def rule(c, x1, y, x2):
        hair(c, x1, y, x2, HexColor('#8FB3A7'), 0.7)

    def photo(c, cx, cy, r):
        photo_circle_flat(c, cx, cy, r, ring=(255, 255, 255, 235))

    t = dict(ink=INK, body=BODY, sub=SUB, mute=MUTE, accent=HexColor('#0F5C4C'),
             chip=HexColor('#E7F2EC'), foot=HexColor('#42655B'),
             card=card, header_backdrop=lambda *a: None, rule=rule, photo=photo)
    layout(c, t)
    c.showPage()
    c.save()


# =====================================================================
#  K — neumorphism (soft UI)
# =====================================================================
def build_K(path):
    BASE_C = (231, 236, 233)
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Hagar Mahmoud - CV (3D soft UI)')
    c.setFillColor(HexColor('#E7ECE9'))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # faint vignette for depth
    S = 2
    w, h = int(W * S), int(H * S)
    vg = PILImage.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(vg)
    gd.ellipse([-w * 0.2, -h * 0.15, w * 1.2, h * 1.15], fill=(255, 255, 255, 120))
    vg = vg.filter(ImageFilter.GaussianBlur(w * 0.06))
    img = PILImage.alpha_composite(PILImage.new('RGBA', (w, h), BASE_C + (255,)), vg).convert('RGB')
    img.save('/tmp/cv3d_soft_bg.png')
    c.drawImage('/tmp/cv3d_soft_bg.png', 0, 0, width=W, height=H)

    INK = HexColor('#22322D')
    BODY = HexColor('#3F4F49')
    SUB = HexColor('#2F6156')
    MUTE = HexColor('#7B8B85')
    ACC = HexColor('#2F6E5D')

    def card(c, x, y_top, w, h):
        draw_rr(c, x, y_top, w, h, 9.0, (236, 241, 238, 255),
                [(-3.2, -3.2, 7.0, (255, 255, 255, 235)),
                 (4.0, 5.0, 9.0, (150, 165, 158, 150))], pad=30)
        c.setStrokeColor(HexColor('#FFFFFF'))
        c.setLineWidth(0.7)
        c.roundRect(x + 0.6, y_top - h - 0.6, w - 1.2, h - 1.2, 8.4, stroke=1, fill=0)

    def rule(c, x1, y, x2):
        hair(c, x1, y, x2, HexColor('#D3DCD8'), 0.8)

    t = dict(ink=INK, body=BODY, sub=SUB, mute=MUTE, accent=ACC,
             chip=HexColor('#E9EFEC'), foot=HexColor('#93A19B'),
             card=card, header_backdrop=lambda *a: None, rule=rule,
             photo=lambda c, cx, cy, r: photo_circle_flat(c, cx, cy, r, ring=(240, 244, 242, 255)))
    layout(c, t)
    c.showPage()
    c.save()


if __name__ == '__main__':
    build_I(os.path.join(BASE, 'Hagar_Mahmoud_CV_3D_I.pdf'))
    build_J(os.path.join(BASE, 'Hagar_Mahmoud_CV_3D_J.pdf'))
    build_K(os.path.join(BASE, 'Hagar_Mahmoud_CV_3D_K.pdf'))
    print('built I, J, K')
