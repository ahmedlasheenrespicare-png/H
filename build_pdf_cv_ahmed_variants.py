"""
Alternative one-page A4 designs for Ahmed Lashin.

  B — Editorial serif : cream paper, double rules, big serif name, two columns.
  C — Header band     : deep teal band with the portrait overlapping its edge.
  D — Date gutter     : minimal, ink + rust accent, dates in a left gutter.
  E — Modular cards   : soft-UI cards on a cool grey field.

All four use the same content constants and the new portrait.
Output: Ahmed_Lashin_CV_B/C/D/E.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw, ImageFilter
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

for name, f in [('Lato', 'Lato-300'), ('LatoR', 'Lato-400'), ('LatoBd', 'Lato-700'),
                ('LatoBk', 'Lato-900'), ('PF4', 'PF-400'), ('PF4i', 'PF-400i'),
                ('PF6', 'PF-600'), ('PF7', 'PF-700')]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(F, f + '.ttf')))

W, H = A4
HM = H / mm

# ---------------- content ----------------
NAME = 'Ahmed Lashin'
ROLE = 'Technical Support Biomedical Engineer'
ROLE2 = 'Service · Repair · Technical Support'
CONTACT = ['Riyadh, Saudi Arabia', '+966 59 397 8698', '+20 107 033 0835',
           'ahmedlasheenrespicare@gmail.com']
LANGS = [('Arabic', 'Excellent', 5), ('English', 'Excellent', 5)]
FOCUS = ['Sleep medicine & home-care ventilation',
         'Cochlear implants — MED-EL systems',
         'Device service, repair & maintenance']
TRAINING = [('MED-EL Technical Training', 'MED-EL Middle East · Dubai, UAE', 'June 2022'),
            ('CI Audiology Workshop', 'Mövenpick Hotel · Jeddah', 'Jan 2021'),
            ('MED-EL Technical Online Training', 'Remote', 'Oct 2023')]
INTERESTS = ['Football', 'Travelling', 'Driving licence']
DEVICES = ['Resmed', 'Philips', 'MED-EL', 'Sleep therapy', 'Home ventilation', 'Cochlear implants']

SUMMARY = ('Biomedical engineer with more than a decade in technical support, service and repair of '
           'sleep-medicine, home-care ventilation and cochlear-implant systems. Works closely with '
           'end-users to assess requirements and deliver a high-quality customer experience — from '
           'first-line technical calls to maintenance to manufacturer specifications.')

EXPERIENCE = [
    dict(role='Senior Engineer — Service & Repair',
         org='Attieh Medico · MED-EL agency', place='Riyadh, Saudi Arabia',
         date='2020 — Present',
         bullets=[
             'Lead service and repair of MED-EL cochlear-implant systems — diagnostics, troubleshooting and '
             'maintenance to manufacturer specifications.',
             'Run technical service visits and support calls for hospitals, clinics and audiology centres, '
             'keeping device downtime to a minimum.',
             'Report issues with clear technical information and recommended solutions, following every '
             'case through to a verified fix.',
             'Manage stock and spare parts, arranging loaner and replacement units to meet end-user demand, '
             'and train medical staff on device handling.',
         ]),
    dict(role='Technical Support Engineer',
         org='Respicare · Sleep medicine & home-care ventilation', place='Resmed & Philips devices',
         date='2015 — 2019',
         bullets=[
             'Supported CPAP, BiPAP and home-care ventilation devices — installation, set-up, patient '
             'follow-up and technical call handling.',
             'Gathered business requirements from clients with detailed data analysis, turning clinical '
             'needs into the right device configuration.',
             'Built lasting relationships with hospitals, distributors and patients, backed by accurate '
             'spare-parts knowledge.',
         ]),
    dict(role='Technical Support Engineer',
         org='Egycare · Sleep medicine & home-care ventilation', place='Resmed agency',
         date='2013 — 2015',
         bullets=[
             'Delivered technical support and field service for respiratory-care equipment across Egypt.',
             'Performed preventive maintenance and fault reporting, supporting end-users through the whole '
             'device life cycle.',
         ]),
]

SKILLS = ['Critical thinking & troubleshooting', 'Requirements gathering & data analysis',
          'Technical support & service calls', 'Maintenance to manufacturer specs',
          'Customer relationship management', 'Fault reporting & clear documentation',
          'Stock & spare-parts management', 'Loaner & replacement coordination',
          'Planning, organisation & leadership', 'Training for medical professionals']

EDU = ("Bachelor's Degree", 'Systems & Bio-medical Engineering', 'Cairo University', '2013')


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


def tracked(c, x, y, text, font, size, color, tracking=0.0):
    if tracking <= 0:
        c.setFont(font, size)
        c.setFillColor(color)
        c.drawString(x, y, text)
        return
    c.saveState()
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setCharSpace(tracking)
    t.setFillColor(color)
    t.textOut(text)
    c.drawText(t)
    c.restoreState()


def tw_tracked(text, font, size, tracking=0.0):
    return sum(pdfmetrics.stringWidth(ch, font, size) + tracking for ch in text) - tracking


def rule(c, x1, y, x2, color, lw=0.6):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x1, y, x2, y)


def photosq(cx_frac=0.485, cy_frac=0.425, side_frac=0.78):
    """Square crop of the portrait centred on the face."""
    im = PILImage.open(os.path.join(AS, 'ahmed', 'portrait.png')).convert('RGBA')
    w, h = im.size
    s = side_frac * w
    x = cx_frac * w - s / 2
    y = cy_frac * h - s / 2
    return im.crop((int(x), int(y), int(x + s), int(y + s)))


def photo_circle(c, cx, cy, r, ring=None, ring_w=1.6, shadow=(0, 4, 9, (14, 40, 60, 95))):
    """Circular portrait, optionally ringed, with a soft drop shadow."""
    S = 4
    d = int(r * 2 + 16)
    im = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    if shadow:
        dx, dy, blur, col = shadow
        sh = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([8 * S + dx * S, 8 * S + dy * S,
                                    (8 + r * 2) * S + dx * S, (8 + r * 2) * S + dy * S], fill=col)
        im = PILImage.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur * S * 0.55)))
    if ring is not None:
        rg = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        ImageDraw.Draw(rg).ellipse([8 * S - ring_w * S, 8 * S - ring_w * S,
                                    (8 + r * 2) * S + ring_w * S, (8 + r * 2) * S + ring_w * S], fill=ring)
        im = PILImage.alpha_composite(im, rg)
    src = photosq().resize((int(r * 2 * S), int(r * 2 * S)), PILImage.LANCZOS)
    mask = PILImage.new('L', (int(r * 2 * S), int(r * 2 * S)), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, r * 2 * S, r * 2 * S], fill=255)
    layer = PILImage.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
    layer.paste(src, (8 * S, 8 * S), mask)
    im = PILImage.alpha_composite(im, layer)
    path = '/tmp/ahmed_ph_%d_%d.png' % (int(r), int(cx))
    im.save(path)
    c.drawImage(path, cx - d / 2.0, cy - d / 2.0, width=d, height=d, mask='auto')


def bullets(c, x, y, w, items, dot, size=8.9, leading=4.25 * mm, gap=1.3 * mm, color=None,
            indent=4.8 * mm):
    for b in items:
        lines = wrap(b, 'LatoR', size, w - indent)
        c.setFillColor(dot)
        c.circle(x + 1.2, y + 1.0, 1.15, stroke=0, fill=1)
        for i, ln in enumerate(lines):
            c.setFont('LatoR', size)
            if color:
                c.setFillColor(color)
            c.drawString(x + indent, y - i * leading, ln)
        y -= len(lines) * leading + gap
    return y


def chiprow(c, x, y, items, fg, line, size=6.8, padx=2.2 * mm, h=4.6 * mm, gapx=1.7 * mm,
            limit=None, tracking=0.0):
    limit = limit if limit is not None else x + 999
    cx = x
    for it in items:
        wpt = pdfmetrics.stringWidth(it, 'LatoR', size) + 2 * padx
        if cx + wpt > limit:
            cx = x
            y -= h + 1.2 * mm
        c.setStrokeColor(line)
        c.setLineWidth(0.5)
        c.roundRect(cx, y - h + 1.2 * mm, wpt, h, h / 2, stroke=1, fill=0)
        c.setFont('LatoR', size)
        c.setFillColor(fg)
        c.drawString(cx + padx, y - h + 2.6 * mm, it)
        cx += wpt + gapx
    return y - h


# =====================================================================
#  B — editorial serif
# =====================================================================
def build_B(path):
    CREAM = (250, 247, 241)
    INK = HexColor('#1C1A17')
    BODY = HexColor('#3D3A34')
    SUB = HexColor('#6E6559')
    GOLD = HexColor('#A9853E')
    HAIR = HexColor('#DCD3C1')
    RULE = HexColor('#B7A98F')
    ACC = HexColor('#8A6B2C')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (editorial)')
    c.setFillColorRGB(CREAM[0] / 255, CREAM[1] / 255, CREAM[2] / 255)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 15 * mm
    usable = W - 2 * M
    y0 = H - 15 * mm

    # ---------------- measure first ----------------
    gap = 8 * mm
    cw_l = usable * 0.615
    cw_r = usable - gap - cw_l

    # ---------------- masthead ----------------
    r = 18.0 * mm
    photo_circle(c, W - M - r, y0 - 17 * mm, r, ring=(255, 255, 255, 255), ring_w=2.0,
                 shadow=(0, 3, 9, (120, 100, 70, 70)))
    c.setFont('PF7', 34)
    c.setFillColor(INK)
    c.drawString(M, y0 - 13.5 * mm, NAME)
    tracked(c, M, y0 - 20.2 * mm, ROLE.upper(), 'LatoBd', 7.6, ACC, 1.6)
    c.setFont('PF4i', 9.6)
    c.setFillColor(SUB)
    c.drawString(M, y0 - 26.4 * mm, ROLE2)
    c.setFont('LatoR', 8.4)
    c.setFillColor(BODY)
    c.drawString(M, y0 - 32.4 * mm, '   ·   '.join(CONTACT))

    rule(c, M, y0 + 2.5 * mm, W - M, RULE, 1.1)
    rule(c, M, y0 - 37.0 * mm, W - M, RULE, 1.1)
    rule(c, M, y0 - 38.6 * mm, W - M, HAIR, 0.5)

    # ---------------- profile, full width ----------------
    y = y0 - 48.0 * mm
    tracked(c, M, y, 'PROFILE', 'LatoBd', 7.2, ACC, 1.7)
    rule(c, M + 16 * mm, y + 1.9, W - M, HAIR, 0.5)
    y -= 6.0 * mm
    for ln in wrap(SUMMARY, 'PF4', 10.5, usable):
        c.setFont('PF4', 10.5)
        c.setFillColor(BODY)
        c.drawString(M, y, ln)
        y -= 5.05 * mm

    # ---------------- left column: experience ----------------
    xl = M
    ly = y - 3.2 * mm
    tracked(c, xl, ly, 'EXPERIENCE', 'LatoBd', 7.2, ACC, 1.7)
    rule(c, xl + 27 * mm, ly + 1.9, xl + cw_l, HAIR, 0.5)
    ly -= 7.0 * mm
    for idx, job in enumerate(EXPERIENCE):
        c.setFont('PF6', 11.6)
        c.setFillColor(INK)
        c.drawString(xl, ly, job['role'])
        c.setFont('LatoR', 7.4)
        c.setFillColor(SUB)
        c.drawRightString(xl + cw_l, ly + 0.5, job['date'])
        ly -= 4.5 * mm
        c.setFont('PF4i', 9.0)
        c.setFillColor(ACC)
        c.drawString(xl, ly, job['org'])
        ly -= 3.9 * mm
        c.setFont('LatoR', 7.8)
        c.setFillColor(SUB)
        c.drawString(xl, ly, job['place'])
        ly -= 4.9 * mm
        ly = bullets(c, xl, ly, cw_l, job['bullets'], GOLD, size=9.6, leading=4.75 * mm,
                     gap=1.7 * mm, color=BODY, indent=4.8 * mm)
        ly -= 6.4 * mm

    # ---------------- right column ----------------
    xr = M + cw_l + gap
    ry = y - 3.2 * mm

    def rlabel(text, yy):
        tracked(c, xr, yy, text, 'LatoBd', 7.2, ACC, 1.7)
        rule(c, xr + 1, yy - 1.9, xr + cw_r, HAIR, 0.5)
        return yy - 6.4 * mm

    ry = rlabel('CORE SKILLS', ry)
    for sk in SKILLS:
        c.setFillColor(GOLD)
        c.circle(xr + 1.1, ry + 1.1, 0.95, stroke=0, fill=1)
        c.setFont('LatoR', 8.9)
        c.setFillColor(BODY)
        c.drawString(xr + 4.4 * mm, ry, sk)
        ry -= 5.6 * mm

    ry -= 2.6 * mm
    ry = rlabel('TRAINING', ry)
    for title, where, when in TRAINING:
        c.setFont('PF6', 8.8)
        c.setFillColor(INK)
        c.drawString(xr, ry, title)
        ry -= 3.6 * mm
        # date on the detail line, so long titles never collide with it
        c.setFont('LatoR', 7.2)
        c.setFillColor(ACC)
        c.drawRightString(xr + cw_r, ry, when)
        for ln in wrap(where, 'LatoR', 7.3, cw_r - 16 * mm):
            c.setFont('LatoR', 7.3)
            c.setFillColor(SUB)
            c.drawString(xr, ry, ln)
            ry -= 3.2 * mm
        ry -= 2.8 * mm

    ry -= 1.2 * mm
    ry = rlabel('EDUCATION', ry)
    c.setFont('PF6', 8.6)
    c.setFillColor(INK)
    c.drawString(xr, ry, EDU[0] + ' — ' + EDU[3])
    ry -= 3.8 * mm
    c.setFont('LatoR', 7.6)
    c.setFillColor(BODY)
    for ln in wrap(EDU[1], 'LatoR', 7.6, cw_r):
        c.drawString(xr, ry, ln)
        ry -= 3.5 * mm
    c.setFillColor(SUB)
    c.drawString(xr, ry, EDU[2])
    ry -= 7.4 * mm

    ry = rlabel('LANGUAGES', ry)
    for nm, lvl, n in LANGS:
        c.setFont('LatoR', 8.4)
        c.setFillColor(INK)
        c.drawString(xr, ry, nm)
        c.setFont('PF4i', 7.8)
        c.setFillColor(SUB)
        c.drawRightString(xr + cw_r, ry, lvl)
        for i in range(5):
            c.setFillColor(GOLD if i < n else HexColor('#E0D7C6'))
            c.rect(xr + i * 3.1 * mm, ry - 2.4 * mm, 2.3 * mm, 0.8, stroke=0, fill=1)
        ry -= 6.6 * mm

    ry -= 1.2 * mm
    ry = rlabel('INTERESTS', ry)
    c.setFont('PF4i', 8.4)
    c.setFillColor(BODY)
    c.drawString(xr, ry, '  ·  '.join(INTERESTS))

    # closing rule + colophon, so the editorial page ends deliberately
    end_y = min(ly, ry) - 9.0 * mm
    rule(c, M, end_y, W - M, RULE, 1.1)
    rule(c, M, end_y - 1.6 * mm, W - M, HAIR, 0.5)
    c.setFont('PF4i', 8.0)
    c.setFillColor(HexColor('#8E8478'))
    c.drawCentredString(W / 2, end_y - 7.0 * mm,
                        'Ahmed Lashin  ·  Curriculum Vitae  ·  Riyadh, Saudi Arabia')

    print('B: left ends %.1f mm · right ends %.1f mm' % (HM - ly / mm, HM - ry / mm))
    c.showPage()
    c.save()


# =====================================================================
#  C — header band, portrait on the band edge
# =====================================================================
def build_C(path):
    DEEP = (13, 50, 66)
    DEEP2 = (18, 84, 104)
    INK = HexColor('#102330')
    BODY = HexColor('#42535F')
    SUB = HexColor('#1A6A72')
    MUTE = HexColor('#8A99A2')
    TEAL = HexColor('#3FA9A0')
    GOLD = HexColor('#C79A52')
    HAIR = HexColor('#E1E7E9')
    WHITE = HexColor('#FFFFFF')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (header band)')
    c.setFillColorRGB(1, 1, 1)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    BAND = 62 * mm
    S = 3
    bw, bh = int(W * S), int(BAND * S)
    grad = PILImage.new('L', (1, bh))
    for i in range(bh):
        grad.putpixel((0, i), int(255 * i / bh))
    grad = grad.resize((bw, bh))
    band = PILImage.composite(PILImage.new('RGB', (bw, bh), DEEP2),
                              PILImage.new('RGB', (bw, bh), DEEP), grad)
    glow = PILImage.new('RGBA', (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-bw * 0.2, -bh * 0.7, bw * 0.75, bh * 1.3], fill=(120, 200, 200, 42))
    band = PILImage.alpha_composite(band.convert('RGBA'),
                                    glow.filter(ImageFilter.GaussianBlur(bw * 0.07)))
    band.convert('RGB').save('/tmp/ahmed_band.png')
    c.drawImage('/tmp/ahmed_band.png', 0, H - BAND, width=W, height=BAND)

    M = 15 * mm
    # identity
    tracked(c, M, H - 24 * mm, 'AHMED LASHIN', 'LatoBk', 26.0, WHITE, 1.7)
    c.setFont('LatoBd', 9.2)
    c.setFillColor(HexColor('#C3DBE0'))
    c.drawString(M, H - 31.4 * mm, ROLE)
    c.setFont('LatoR', 7.9)
    c.setFillColor(HexColor('#93B7C1'))
    c.drawString(M, H - 36.2 * mm, ROLE2)
    c.setFont('LatoR', 8.2)
    c.setFillColor(HexColor('#D9E7EB'))
    c.drawString(M, H - 43.6 * mm, '   ·   '.join(CONTACT[:2]))
    c.drawString(M, H - 48.0 * mm, CONTACT[2])

    # photo, straddling the band edge
    r = 17 * mm
    photo_circle(c, W - M - r, H - 62 * mm, r, ring=(255, 255, 255, 255), ring_w=2.4,
                 shadow=(0, 4, 10, (10, 30, 44, 90)))

    rx = M
    rw = W - 2 * M
    y = H - BAND - 15 * mm        # below the photo's bottom edge (62+17 = 79 mm)

    # profile
    c.setFont('PF4i', 10.6)
    c.setFillColor(SUB)
    c.drawString(rx, y, 'Profile')
    y -= 5.8 * mm
    for ln in wrap(SUMMARY, 'LatoR', 9.5, rw):
        c.setFont('LatoR', 9.5)
        c.setFillColor(BODY)
        c.drawString(rx, y, ln)
        y -= 5.05 * mm

    y -= 1.4 * mm
    y = chiprow(c, rx, y, DEVICES, HexColor('#3F5A66'), HexColor('#C9D6DB'), size=6.7, limit=W - M)

    # experience
    y -= 9.4 * mm
    tracked(c, rx, y, 'PROFESSIONAL EXPERIENCE', 'LatoBd', 7.5, SUB, 1.5)
    rule(c, rx + 54 * mm, y + 1.9, W - M, HAIR, 0.6)
    y -= 6.8 * mm
    for job in EXPERIENCE:
        c.setFont('LatoBd', 10.4)
        c.setFillColor(INK)
        c.drawString(rx, y, job['role'])
        c.setFont('LatoBd', 7.1)
        c.setFillColor(GOLD)
        c.drawRightString(W - M, y + 0.5, job['date'].upper())
        y -= 4.5 * mm
        c.setFont('LatoR', 8.5)
        c.setFillColor(SUB)
        c.drawString(rx, y, job['org'])
        c.setFont('LatoR', 7.7)
        c.setFillColor(MUTE)
        c.drawRightString(W - M, y, job['place'])
        y -= 4.9 * mm
        y = bullets(c, rx, y, rw, job['bullets'], TEAL, size=9.2, leading=4.5 * mm,
                    gap=1.0 * mm, color=BODY)
        y -= 3.0 * mm

    # skills
    y -= 6.0 * mm
    tracked(c, rx, y, 'CORE SKILLS', 'LatoBd', 7.5, SUB, 1.5)
    rule(c, rx + 28 * mm, y + 1.9, W - M, HAIR, 0.6)
    y -= 6.2 * mm
    colw = (rw - 6 * mm) / 2
    half = (len(SKILLS) + 1) // 2
    for i, sk in enumerate(SKILLS):
        col, row = i // half, i % half
        bx = rx + col * (colw + 6 * mm)
        byy = y - row * 5.3 * mm
        c.setFillColor(GOLD)
        c.circle(bx + 1.0, byy + 1.1, 0.95, stroke=0, fill=1)
        c.setFont('LatoR', 8.6)
        c.setFillColor(BODY)
        c.drawString(bx + 3.9 * mm, byy, sk)
    y -= (half - 1) * 5.3 * mm

    # bottom strip: education | languages | interests
    strip_h = 28 * mm
    sy = 27 * mm
    c.setFillColor(HexColor('#F1F5F6'))
    c.rect(0, sy - strip_h, W, strip_h, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, sy, W, 0.9, stroke=0, fill=1)
    t = sy - 8.0 * mm
    w3 = (W - 2 * M) / 3
    cols = [
        ('EDUCATION', [EDU[0] + ' — ' + EDU[3], EDU[1], EDU[2]]),
        ('LANGUAGES', ['Arabic — Excellent', 'English — Excellent']),
        ('INTERESTS', ['Football · Travelling', 'Driving licence']),
    ]
    for i, (head, lines) in enumerate(cols):
        cx = M + i * w3
        tracked(c, cx, t, head, 'LatoBd', 7.1, SUB, 1.5)
        for j, ln in enumerate(lines):
            c.setFont('LatoR', 7.9 if j == 0 else 7.5)
            c.setFillColor(BODY if j == 0 else MUTE)
            c.drawString(cx, t - 4.6 * mm - j * 3.8 * mm, ln)

    print('C: content ends %.1f mm (strip top %.1f mm)' % (HM - y / mm, HM - sy / mm))
    c.showPage()
    c.save()


# =====================================================================
#  D — minimal, dates in a gutter
# =====================================================================
def build_D(path):
    INK = HexColor('#15202B')
    BODY = HexColor('#44515C')
    RUST = HexColor('#A9502F')
    MUTE = HexColor('#8B97A1')
    HAIR = HexColor('#E2E6E9')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (minimal)')
    c.setFillColorRGB(1, 1, 1)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    M = 15 * mm
    r = 13 * mm
    top = H - 16 * mm
    photo_circle(c, M + r, top - r, r, ring=(255, 255, 255, 255), ring_w=1.5,
                 shadow=(0, 3, 7, (20, 30, 40, 70)))

    nx = M + 2 * r + 9 * mm
    c.setFont('LatoBk', 25)
    c.setFillColor(INK)
    c.drawString(nx, top - 11 * mm, 'Ahmed Lashin')
    tracked(c, nx, top - 17.6 * mm, ROLE.upper(), 'LatoBd', 7.6, RUST, 1.7)
    c.setFont('LatoR', 8.2)
    c.setFillColor(MUTE)
    c.drawString(nx, top - 22.8 * mm, ROLE2)

    c.setFont('LatoR', 8.2)
    c.setFillColor(BODY)
    cy = top - 8.6 * mm
    for item in CONTACT:
        c.drawRightString(W - M, cy, item)
        cy -= 4.5 * mm

    y = top - 2 * r - 5 * mm
    rule(c, M, y, W - M, HexColor('#C9CFD4'), 0.9)

    gutter = 27 * mm
    xc = M + gutter
    cw = W - M - xc

    def sect(text, yy):
        tracked(c, M, yy, text, 'LatoBd', 7.5, RUST, 1.9)
        rule(c, xc, yy - 0.2, W - M, HAIR, 0.6)
        return yy - 6.6 * mm

    y -= 6.6 * mm
    for ln in wrap(SUMMARY, 'LatoR', 9.4, W - 2 * M):
        c.setFont('LatoR', 9.4)
        c.setFillColor(BODY)
        c.drawString(M, y, ln)
        y -= 4.9 * mm

    # ---- experience ----
    y -= 5.4 * mm
    y = sect('EXPERIENCE', y)
    for job in EXPERIENCE:
        c.setFont('LatoBd', 7.2)
        c.setFillColor(RUST)
        for i, ln in enumerate(wrap(job['date'].upper(), 'LatoBd', 7.2, gutter - 3 * mm)):
            c.drawString(M, y - i * 3.5 * mm, ln)
        c.setFont('LatoBd', 10.2)
        c.setFillColor(INK)
        c.drawString(xc, y, job['role'])
        y -= 4.4 * mm
        c.setFont('LatoR', 8.4)
        c.setFillColor(BODY)
        c.drawString(xc, y, job['org'])
        c.setFont('LatoR', 7.7)
        c.setFillColor(MUTE)
        c.drawRightString(W - M, y, job['place'])
        y -= 4.9 * mm
        y = bullets(c, xc, y, cw, job['bullets'], RUST, size=9.1, leading=4.5 * mm,
                    gap=1.6 * mm, color=BODY)
        y -= 4.8 * mm

    # ---- training ----
    y -= 1.2 * mm
    y = sect('TRAINING', y)
    for title, where, when in TRAINING:
        c.setFont('LatoBd', 7.2)
        c.setFillColor(RUST)
        c.drawString(M, y, when.upper())
        c.setFont('LatoR', 9.2)
        c.setFillColor(INK)
        c.drawString(xc, y, title)
        y -= 4.1 * mm
        c.setFont('LatoR', 7.9)
        c.setFillColor(MUTE)
        c.drawString(xc, y, where)
        y -= 5.8 * mm

    # ---- skills (two columns) + education/languages column ----
    y -= 0.6 * mm
    y = sect('CORE SKILLS', y)
    col_gap = 7 * mm
    side_w = 62 * mm
    sk_w = W - M - xc - side_w - col_gap
    each = (sk_w - col_gap) / 2
    widest = max(pdfmetrics.stringWidth(s_, 'LatoR', 8.0) for s_ in SKILLS) + 3.5 * mm
    each = max(each, widest)
    sk_w = each * 2 + col_gap
    half = (len(SKILLS) + 1) // 2
    top_y = y
    for i, sk in enumerate(SKILLS):
        col, row = i // half, i % half
        bx = xc + col * (each + col_gap)
        byy = y - row * 5.0 * mm
        c.setFillColor(RUST)
        c.circle(bx + 0.9, byy + 1.1, 0.85, stroke=0, fill=1)
        c.setFont('LatoR', 8.3)
        c.setFillColor(BODY)
        c.drawString(bx + 3.5 * mm, byy, sk)
    y = top_y - (half - 1) * 5.0 * mm

    bx = xc + sk_w + col_gap
    ey = top_y
    tracked(c, bx, ey, 'EDUCATION', 'LatoBd', 7.0, RUST, 1.6)
    ey -= 4.8 * mm
    c.setFont('LatoR', 8.1)
    c.setFillColor(INK)
    c.drawString(bx, ey, EDU[0] + ', ' + EDU[3])
    for ln in wrap(EDU[1], 'LatoR', 7.5, side_w):
        ey -= 3.6 * mm
        c.setFont('LatoR', 7.5)
        c.setFillColor(BODY)
        c.drawString(bx, ey, ln)
    ey -= 3.6 * mm
    c.setFillColor(MUTE)
    c.drawString(bx, ey, EDU[2])
    ey -= 7.6 * mm
    tracked(c, bx, ey, 'LANGUAGES', 'LatoBd', 7.0, RUST, 1.6)
    c.setFont('LatoR', 7.7)
    c.setFillColor(BODY)
    c.drawString(bx, ey - 4.4 * mm, 'Arabic — Excellent')
    c.drawString(bx, ey - 8.0 * mm, 'English — Excellent')

    c.setFont('LatoR', 6.9)
    c.setFillColor(HexColor('#AAB4BB'))
    c.drawString(M, 9 * mm, 'Ahmed Lashin  ·  Curriculum Vitae  ·  References available on request')

    print('D: ends %.1f mm' % (HM - y / mm))
    c.showPage()
    c.save()


# =====================================================================
#  E — modular soft-UI cards
# =====================================================================
def rrect_img(w, h, radius, body, shadows, pad=22, scale=3, key=''):
    iw, ih = int((w + 2 * pad) * scale), int((h + 2 * pad) * scale)
    im = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    for dx, dy, blur, col in shadows:
        sh = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [(pad + dx) * scale, (pad + dy) * scale,
             (pad + w + dx) * scale, (pad + h + dy) * scale], radius=radius * scale, fill=col)
        im = PILImage.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur * scale)))
    bd = PILImage.new('RGBA', (iw, ih), (0, 0, 0, 0))
    ImageDraw.Draw(bd).rounded_rectangle([pad * scale, pad * scale,
                                          (pad + w) * scale, (pad + h) * scale],
                                         radius=radius * scale, fill=body)
    im = PILImage.alpha_composite(im, bd)
    p = '/tmp/ahmed_card_%s_%d_%d.png' % (key, int(w), int(h))
    im.save(p)
    return p


def build_E(path):
    BASE_C = (233, 238, 237)
    INK = HexColor('#152A31')
    BODY = HexColor('#41545C')
    SUB = HexColor('#1C6E66')
    MUTE = HexColor('#83949B')
    TEAL = HexColor('#2E8C80')
    GOLD = HexColor('#C79A52')

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (cards)')
    c.setFillColor(HexColor('#E9EEED'))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    S = 2
    w, h = int(W * S), int(H * S)
    vg = PILImage.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(vg).ellipse([-w * 0.2, -h * 0.2, w * 1.2, h * 1.1], fill=(255, 255, 255, 150))
    vg = vg.filter(ImageFilter.GaussianBlur(w * 0.06))
    img = PILImage.alpha_composite(PILImage.new('RGBA', (w, h), BASE_C + (255,)), vg).convert('RGB')
    img.save('/tmp/ahmed_cards_bg.png')
    c.drawImage('/tmp/ahmed_cards_bg.png', 0, 0, width=W, height=H)

    def card(x, y_top, ww, hh, radius=5.0, key=''):
        p = rrect_img(ww, hh, radius, (255, 255, 255, 250),
                      [(-2.2, -2.2, 6.0, (255, 255, 255, 225)),
                       (3.0, 4.0, 8.0, (148, 166, 161, 100))], key=key)
        c.drawImage(p, x - 22, y_top - hh - 22, width=ww + 44, height=hh + 44, mask='auto')

    M = 11 * mm
    CW = W - 2 * M
    gap = 4.4 * mm

    # ---------------- header card ----------------
    hh = 38 * mm
    y = H - M
    card(M, y, CW, hh, radius=6.5, key='head')
    r = 13.5 * mm
    photo_circle(c, M + 7 * mm + r, y - hh / 2, r, ring=(255, 255, 255, 255), ring_w=1.7,
                 shadow=(0, 3, 7, (90, 115, 110, 90)))
    nx = M + 7 * mm + 2 * r + 8 * mm
    c.setFont('LatoBk', 21.5)
    c.setFillColor(INK)
    c.drawString(nx, y - 14.6 * mm, 'AHMED LASHIN')
    c.setFont('LatoBd', 8.5)
    c.setFillColor(SUB)
    c.drawString(nx, y - 20.6 * mm, ROLE)
    c.setFont('LatoR', 7.7)
    c.setFillColor(MUTE)
    c.drawString(nx, y - 25.2 * mm, ROLE2)
    cx = nx
    for item in CONTACT:
        wpt = pdfmetrics.stringWidth(item, 'LatoR', 7.4) + 4.6 * mm
        if cx + wpt > M + CW - 5 * mm:
            break
        c.setFillColor(HexColor('#EDF4F3'))
        c.roundRect(cx, y - hh + 5.8 * mm, wpt, 5.8 * mm, 2.9 * mm, stroke=0, fill=1)
        c.setFont('LatoR', 7.4)
        c.setFillColor(BODY)
        c.drawString(cx + 2.3 * mm, y - hh + 7.9 * mm, item)
        cx += wpt + 2.0 * mm

    # ---------------- profile card ----------------
    y -= hh + gap
    prof_lines = wrap(SUMMARY, 'LatoR', 8.7, CW - 12 * mm)
    pf = 12.4 * mm + len(prof_lines) * 4.2 * mm
    card(M, y, CW, pf, key='prof')
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(M + 6 * mm, y - 6.8 * mm, 'PROFILE')
    ty = y - 11.8 * mm
    for ln in prof_lines:
        c.setFont('LatoR', 8.7)
        c.setFillColor(BODY)
        c.drawString(M + 6 * mm, ty, ln)
        ty -= 4.2 * mm

    # ---------------- experience card (measured) + right rail ----------------
    y -= pf + gap
    exp_lh = 3.95 * mm
    rail_w = CW * 0.30
    main_w = CW - rail_w - gap
    txt_w = main_w - 12 * mm
    exp_h = 13.0 * mm
    for job in EXPERIENCE:
        exp_h += 4.3 * mm + 3.7 * mm + 4.5 * mm
        for b in job['bullets']:
            exp_h += len(wrap(b, 'LatoR', 8.4, txt_w - 4.2 * mm)) * exp_lh + 0.9 * mm
        exp_h += 2.4 * mm
    exp_h += 2.2 * mm
    card(M, y, main_w, exp_h, key='exp')
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(M + 6 * mm, y - 6.8 * mm, 'PROFESSIONAL EXPERIENCE')
    ey = y - 13.4 * mm
    for job in EXPERIENCE:
        c.setFont('LatoBd', 9.7)
        c.setFillColor(INK)
        c.drawString(M + 6 * mm, ey, job['role'])
        c.setFont('LatoBd', 6.9)
        c.setFillColor(GOLD)
        c.drawRightString(M + main_w - 6 * mm, ey + 0.4, job['date'].upper())
        ey -= 4.3 * mm
        c.setFont('LatoR', 8.0)
        c.setFillColor(SUB)
        c.drawString(M + 6 * mm, ey, job['org'])
        ey -= 3.7 * mm
        c.setFont('LatoR', 7.4)
        c.setFillColor(MUTE)
        c.drawString(M + 6 * mm, ey, job['place'])
        ey -= 4.5 * mm
        ey = bullets(c, M + 6 * mm, ey, txt_w, job['bullets'], TEAL, size=8.4,
                     leading=exp_lh, gap=0.9 * mm, color=BODY, indent=4.2 * mm)
        ey -= 2.2 * mm

    rx = M + main_w + gap
    rail_top = y
    # skills
    sk_h = 12.6 * mm + sum(len(wrap(x_, 'LatoR', 7.6, rail_w - 13.4 * mm)) for x_ in SKILLS) * 3.5 * mm \
        + len(SKILLS) * 1.5 * mm
    card(rx, rail_top, rail_w, sk_h, key='sk')
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(rx + 5 * mm, rail_top - 6.8 * mm, 'CORE SKILLS')
    sy = rail_top - 12.6 * mm
    sk_w = rail_w - 13.4 * mm
    for sk in SKILLS:
        lines = wrap(sk, 'LatoR', 7.6, sk_w)
        c.setFillColor(GOLD)
        c.circle(rx + 5.7 * mm, sy + 1.1, 0.85, stroke=0, fill=1)
        for i, ln in enumerate(lines):
            c.setFont('LatoR', 7.6)
            c.setFillColor(BODY)
            c.drawString(rx + 8.8 * mm, sy - i * 3.5 * mm, ln)
        sy -= len(lines) * 3.5 * mm + 1.5 * mm

    # education + languages
    el_h = 44 * mm
    ey2 = rail_top - sk_h - gap
    card(rx, ey2, rail_w, el_h, key='ed')
    t = ey2 - 6.8 * mm
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(rx + 5 * mm, t, 'EDUCATION')
    t -= 4.9 * mm
    c.setFont('LatoR', 8.0)
    c.setFillColor(INK)
    c.drawString(rx + 5 * mm, t, EDU[0] + ', ' + EDU[3])
    t -= 3.8 * mm
    c.setFont('LatoR', 7.4)
    c.setFillColor(BODY)
    c.drawString(rx + 5 * mm, t, 'Systems & Bio-medical Eng.')
    t -= 3.6 * mm
    c.setFillColor(MUTE)
    c.drawString(rx + 5 * mm, t, EDU[2])
    t -= 7.2 * mm
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(rx + 5 * mm, t, 'LANGUAGES')
    t -= 4.8 * mm
    c.setFont('LatoR', 7.5)
    c.setFillColor(BODY)
    c.drawString(rx + 5 * mm, t, 'Arabic · Excellent')
    t -= 3.7 * mm
    c.drawString(rx + 5 * mm, t, 'English · Excellent')

    # ---------------- bottom row ----------------
    by = y - exp_h - gap
    bh = 46 * mm
    tw_ = CW * 0.605
    card(M, by, tw_, bh, key='tr')
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(M + 6 * mm, by - 6.8 * mm, 'TRAINING & CERTIFICATION')
    ty2 = by - 12.8 * mm
    for title, where, when in TRAINING:
        c.setFont('LatoR', 8.3)
        c.setFillColor(INK)
        c.drawString(M + 6 * mm, ty2, title)
        c.setFont('LatoBd', 6.8)
        c.setFillColor(GOLD)
        c.drawRightString(M + tw_ - 6 * mm, ty2 + 0.3, when.upper())
        ty2 -= 3.6 * mm
        c.setFont('LatoR', 7.3)
        c.setFillColor(MUTE)
        c.drawString(M + 6 * mm, ty2, where)
        ty2 -= 4.4 * mm

    bx = M + tw_ + gap
    bw = CW - tw_ - gap
    card(bx, by, bw, bh, key='in')
    c.setFont('LatoBd', 7.2)
    c.setFillColor(SUB)
    c.drawString(bx + 5 * mm, by - 6.8 * mm, 'FOCUS')
    fy = by - 12.4 * mm
    for f in FOCUS:
        for ln in wrap(f, 'LatoR', 7.4, bw - 10 * mm):
            c.setFont('LatoR', 7.4)
            c.setFillColor(BODY)
            c.drawString(bx + 5 * mm, fy, ln)
            fy -= 3.5 * mm
        fy -= 0.6 * mm
    fy -= 1.4 * mm
    c.setFont('LatoBd', 7.0)
    c.setFillColor(SUB)
    c.drawString(bx + 5 * mm, fy, 'PLATFORMS')
    fy -= 4.0 * mm
    tail = 'Resmed · Philips · MED-EL'
    for ln in wrap(tail, 'LatoR', 7.4, bw - 10 * mm):
        c.setFont('LatoR', 7.4)
        c.setFillColor(BODY)
        c.drawString(bx + 5 * mm, fy, ln)
        fy -= 3.5 * mm
    fy -= 1.2 * mm
    c.setFont('LatoBd', 7.0)
    c.setFillColor(SUB)
    c.drawString(bx + 5 * mm, fy, 'INTERESTS')
    fy -= 4.0 * mm
    for ln in wrap(' · '.join(INTERESTS), 'LatoR', 7.4, bw - 10 * mm):
        c.setFont('LatoR', 7.4)
        c.setFillColor(BODY)
        c.drawString(bx + 5 * mm, fy, ln)
        fy -= 3.5 * mm

    print('E: experience card %.1f mm tall, bottom %.1f mm'
          % (exp_h / mm, HM - (by - bh) / mm))
    c.showPage()
    c.save()


if __name__ == '__main__':
    build_B(os.path.join(BASE, 'Ahmed_Lashin_CV_B.pdf'))
    build_C(os.path.join(BASE, 'Ahmed_Lashin_CV_C.pdf'))
    build_D(os.path.join(BASE, 'Ahmed_Lashin_CV_D.pdf'))
    build_E(os.path.join(BASE, 'Ahmed_Lashin_CV_E.pdf'))
    print('built B, C, D, E')
