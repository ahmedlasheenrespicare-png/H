"""
One-page A4 CV for Ahmed Lashin — "navy column" design.

Left: a full-height deep-navy column holding the feathered portrait, the name,
contact details and the supporting blocks (languages, education, focus areas,
training, interests).  Block heights are measured first and the leftover space is
distributed as extra gaps, so the column always ends flush at the bottom margin.

Right: white column with the profile, a three-role experience timeline on a
hairline rail and a two-column skills grid.

The portrait is feathered into the panel with an alpha ramp rendered in PIL, so
there is no visible cut-out edge.

Output: Ahmed_Lashin_CV.pdf  (A4, one page)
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

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, 'assets')
F = os.path.join(AS, 'fonts')

for name, f in [('Lato', 'Lato-300'), ('LatoR', 'Lato-400'), ('LatoBd', 'Lato-700'),
                ('LatoBk', 'Lato-900')]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(F, f + '.ttf')))

W, H = A4
HM = H / mm            # page height in millimetres

# ---------------- content ----------------
NAME_FIRST = 'AHMED'
NAME_LAST = 'LASHIN'
ROLE = 'Technical Support Biomedical Engineer'
ROLE2 = 'Service · Repair · Technical Support'

CONTACT = [
    ('loc', 'Riyadh, Saudi Arabia'),
    ('tel', '055 856 7351'),
    ('mail', 'ahmedlasheenrespicare@gmail.com'),
]
LANGS = [('Arabic', 'Excellent', 5), ('English', 'Excellent', 5)]
FOCUS = ['Sleep medicine & home-care ventilation',
         'Cochlear implants — MED-EL systems',
         'Device service, repair & maintenance']
TRAINING = [
    ('MED-EL Technical Training', 'MED-EL Middle East · Dubai, UAE', 'June 2022'),
    ('CI Audiology Workshop', 'Mövenpick Hotel · Jeddah', 'Jan 2021'),
    ('MED-EL Technical Online Training', 'Remote', 'Oct 2023'),
]
INTERESTS = ['Football', 'Travelling', 'Driving licence']
DEVICES = ['Resmed', 'Philips', 'MED-EL', 'Sleep therapy', 'Home ventilation', 'Cochlear implants']

SUMMARY = ('Biomedical engineer with more than a decade in technical support, service and repair of '
           'sleep-medicine, home-care ventilation and cochlear-implant systems. Works closely with end-users to assess '
           'requirements and deliver a high-quality customer experience — from first-line technical calls '
           'to maintenance to manufacturer specifications.')

EXPERIENCE = [
    dict(role='Senior Engineer — Service & Repair',
         org='Attieh Medico  ·  MED-EL agency',
         place='Riyadh, Saudi Arabia',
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
         org='Respicare  ·  Sleep medicine & home-care ventilation',
         place='Resmed & Philips devices',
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
         org='Egycare  ·  Sleep medicine & home-care ventilation',
         place='Resmed agency',
         date='2013 — 2015',
         bullets=[
             'Delivered technical support and field service for respiratory-care equipment across Egypt.',
             'Performed preventive maintenance and fault reporting, supporting end-users through the whole '
             'device life cycle.',
         ]),
]

SKILLS = [
    'Critical thinking & troubleshooting',
    'Requirements gathering & data analysis',
    'Technical support & service calls',
    'Maintenance to manufacturer specs',
    'Customer relationship management',
    'Fault reporting & clear documentation',
    'Stock & spare-parts management',
    'Loaner & replacement coordination',
    'Planning, organisation & leadership',
    'Training for medical professionals',
]

# ---------------- palette ----------------
NAVY_T = (10, 32, 49)
NAVY_B = (17, 54, 74)
PANEL_EDGE = HexColor('#0A1E2C')
TEAL = HexColor('#57BCAE')
TEAL_D = HexColor('#16766B')
GOLD = HexColor('#D0A05F')
INK = HexColor('#10222D')
BODY = HexColor('#41525E')
SUB = HexColor('#1A5D56')
MUTE = HexColor('#8B99A3')
WHITE = HexColor('#FFFFFF')
ON_DARK = HexColor('#D6E2E9')
ON_DARK_MUTE = HexColor('#8CA4B2')
HAIR = HexColor('#E0E6E9')

SB = 73 * mm           # panel width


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
    """Letter-spaced text drawn in ONE text object via Tc, so the string stays
    extractable as real words (per-character drawing breaks copy/paste and ATS).
    Tc is part of the PDF graphics state, hence the q/Q wrapper."""
    if tracking <= 0:
        c.setFont(font, size)
        c.setFillColor(color)
        c.drawString(x, y, text)
        return
    c.saveState()
    t = c.beginText(x, y)
    if not hasattr(t, 'setFont'):       # measuring pass on the dummy canvas
        return
    t.setFont(font, size)
    t.setCharSpace(tracking)
    t.setFillColor(color)
    t.textOut(text)
    c.drawText(t)
    c.restoreState()


def section(c, x, y, text, right_edge, color=None, size=7.5, tracking=0.8):
    """Section heading with a hairline that starts where the text ends."""
    color = color if color is not None else TEAL_D
    tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', size) + tracking for ch in text) - tracking
    tracked(c, x, y, text, 'LatoBd', size, color, tracking)
    c.setFillColor(HAIR)
    x1 = x + tw + 4.0 * mm
    if right_edge - x1 > 4 * mm:
        c.rect(x1, y + 2.0, right_edge - x1, 0.5, stroke=0, fill=1)
    return tw


def wrap_para(c, x, y, text, font, size, leading, color, maxw):
    lines = wrap(text, font, size, maxw)
    for i, ln in enumerate(lines):
        c.setFont(font, size)
        c.setFillColor(color)
        c.drawString(x, y - i * leading, ln)
    return y - len(lines) * leading


# ---------------- background ----------------
BG = None


def background():
    global BG
    if BG is not None:
        return BG
    S = 3
    w, h = int(W * S), int(H * S)
    sw = int(SB * S)

    grad = PILImage.new('L', (1, h))
    for i in range(h):
        grad.putpixel((0, i), int(255 * i / h))
    grad = grad.resize((sw, h))
    panel = PILImage.composite(PILImage.new('RGB', (sw, h), NAVY_B),
                               PILImage.new('RGB', (sw, h), NAVY_T), grad)

    bloom = PILImage.new('RGBA', (sw, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bloom)
    bd.ellipse([-sw * 0.7, -h * 0.16, sw * 1.6, h * 0.34], fill=(110, 186, 200, 44))
    bd.ellipse([-sw * 0.5, h * 0.30, sw * 1.5, h * 1.10], fill=(8, 26, 40, 110))
    bloom = bloom.filter(ImageFilter.GaussianBlur(sw * 0.18))
    panel = PILImage.alpha_composite(panel.convert('RGBA'), bloom).convert('RGB')

    # ---- portrait, feathered into the panel ----
    # The cut-out has a bright suit, so a plain vertical fade leaves a milky halo.
    # A feathered ellipse mask plus a blurred dark backplate makes the figure sit
    # in the navy like a studio portrait rather than a pasted rectangle.
    port0 = PILImage.open(os.path.join(AS, 'ahmed', 'portrait.png')).convert('RGBA')
    tw = int(sw * 1.02)
    th = int(tw * port0.height / port0.width)
    port = port0.resize((tw, th), PILImage.LANCZOS)
    top = int(0.5 * mm * S)
    off = -int(sw * 0.01)

    mask = PILImage.new('L', (tw, th), 0)
    ImageDraw.Draw(mask).ellipse([tw * 0.00, th * 0.40 - th * 0.47,
                                  tw * 1.00, th * 0.40 + th * 0.47], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.12 * tw))

    arr = np.array(port).astype(float)
    arr[:, :, 3] = np.array(mask) * (arr[:, :, 3] / 255.0)
    sharp = PILImage.fromarray(np.clip(arr, 0, 255).astype('uint8'))

    halo = sharp.filter(ImageFilter.GaussianBlur(0.065 * tw))
    ha = np.array(halo).astype(float)
    ha[:, :, :3] *= 0.34
    halo = PILImage.fromarray(np.clip(ha, 0, 255).astype('uint8'))

    for layer in (halo, sharp):
        region = panel.crop((off, top, off + tw, top + th)).convert('RGBA')
        panel.paste(PILImage.alpha_composite(region, layer).convert('RGB'), (off, top))

    # a navy scrim over the chest, so the figure blends into the column and the
    # name reads cleanly on top of it
    y0, y1 = int(40 * mm * S), int(78 * mm * S)
    scrim = PILImage.new('RGBA', (sw, y1 - y0), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    n = y1 - y0
    for i in range(n):
        # smooth in and out — a flat ramp leaves a visible seam at both ends
        a = int(208 * (math.sin(math.pi * (i / n)) ** 0.8))
        sd.line([(0, i), (sw, i)], fill=NAVY_B + (a,))
    region = panel.crop((0, y0, sw, y1)).convert('RGBA')
    panel.paste(PILImage.alpha_composite(region, scrim).convert('RGB'), (0, y0))

    img = PILImage.new('RGB', (w, h), (255, 255, 255))
    img.paste(panel, (0, 0))

    # the column casts a soft shadow onto the white side — a quiet 3D cue
    sh_w = int(9 * mm * S)
    sh = PILImage.new('RGBA', (sh_w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for i in range(sh_w):
        sd.line([(i, 0), (i, h)], fill=(16, 44, 62, int(78 * (1 - i / sh_w) ** 2.1)))
    img.paste(PILImage.alpha_composite(
        img.crop((sw, 0, sw + sh_w, h)).convert('RGBA'), sh).convert('RGB'), (sw, 0))
    BG = '/tmp/ahmed_bg2.png'
    img.save(BG)
    return BG


# ---------------- icons ----------------
def icon(c, kind, x, y):
    """Small line icon; (x, y) is the centre of a ~3.2 mm box."""
    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.setLineWidth(0.75)
    if kind == 'loc':
        c.circle(x + 1.7, y + 1.7, 1.45, stroke=1, fill=0)
        c.circle(x + 1.7, y + 1.7, 0.5, stroke=0, fill=1)
    elif kind == 'tel':
        c.roundRect(x + 0.9, y + 0.2, 2.0, 3.1, 0.6, stroke=1, fill=0)
        c.line(x + 1.5, y + 2.6, x + 2.3, y + 2.6)
    else:
        c.rect(x + 0.2, y + 0.6, 3.0, 2.1, stroke=1, fill=0)
        c.line(x + 0.4, y + 2.5, x + 1.7, y + 1.35)
        c.line(x + 3.0, y + 2.5, x + 1.7, y + 1.35)


# =====================================================================
def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — Technical Support Biomedical Engineer — CV')
    c.setAuthor('Ahmed Lashin')
    c.setSubject('Curriculum Vitae')
    c.drawImage(background(), 0, 0, width=W, height=H)
    c.setFillColor(PANEL_EDGE)
    c.rect(SB - 0.8, 0, 0.8, H, stroke=0, fill=1)

    px = 11 * mm
    pw = SB - 2 * px
    Y = lambda t: (HM - t) * mm        # top-origin mm -> pdf points

    def rule(cc, t):
        cc.setFillColor(HexColor('#2B4759'))
        cc.rect(px, Y(t), pw, 0.5, stroke=0, fill=1)

    def label(cc, t, text):
        tracked(cc, px, Y(t), text.upper(), 'LatoBd', 7.1, TEAL, 0.7)

    # every block: (canvas, cursor_mm) -> new cursor_mm
    def blk_contact(cc, t):
        for kind, txt in CONTACT:
            lines = wrap(txt, 'LatoR', 7.6, pw - 6.4 * mm)
            icon(cc, kind, px, Y(t - 0.3))
            for i, ln in enumerate(lines):
                cc.setFont('LatoR', 7.6)
                cc.setFillColor(ON_DARK)
                cc.drawString(px + 6.4 * mm, Y(t) - i * 3.6 * mm, ln)
            t += 4.7 + (len(lines) - 1) * 3.6 + 2.9
        return t

    def blk_langs(cc, t):
        label(cc, t, 'Languages')
        t += 6.6
        for nm, lvl, n in LANGS:
            cc.setFont('LatoR', 8.0)
            cc.setFillColor(ON_DARK)
            cc.drawString(px, Y(t), nm)
            cc.setFont('LatoR', 7.0)
            cc.setFillColor(ON_DARK_MUTE)
            cc.drawRightString(SB - px, Y(t), lvl)
            for i in range(5):
                cc.setFillColor(TEAL if i < n else HexColor('#3A5768'))
                cc.roundRect(px + i * 3.4 * mm, Y(t + 2.9), 2.6 * mm, 1.05, 0.5, stroke=0, fill=1)
            t += 7.8
        return t - 1.0

    def blk_edu(cc, t):
        label(cc, t, 'Education')
        t += 6.6
        cc.setFont('LatoBd', 8.3)
        cc.setFillColor(ON_DARK)
        cc.drawString(px, Y(t), "Bachelor's Degree")
        t += 4.4
        cc.setFont('LatoR', 7.8)
        cc.drawString(px, Y(t), 'Systems & Bio-medical Engineering')
        t += 4.0
        cc.setFillColor(TEAL)
        cc.setFont('LatoR', 7.4)
        cc.drawString(px, Y(t), 'Cairo University   ·   2013')
        return t + 0.6

    def blk_focus(cc, t):
        label(cc, t, 'Focus Areas')
        t += 6.4
        for f in FOCUS:
            lines = wrap(f, 'LatoR', 7.5, pw - 3.4 * mm)
            cc.setFillColor(TEAL)
            cc.circle(px + 0.9, Y(t) + 1.3, 0.85, stroke=0, fill=1)
            for i, ln in enumerate(lines):
                cc.setFont('LatoR', 7.5)
                cc.setFillColor(ON_DARK)
                cc.drawString(px + 3.4 * mm, Y(t) - i * 3.5 * mm, ln)
            t += len(lines) * 3.5 + 2.2
        return t - 0.8

    def blk_training(cc, t):
        label(cc, t, 'Training')
        t += 6.4
        for title, where, when in TRAINING:
            lines = [(ln, 'LatoBd', 7.4, ON_DARK, 3.4)
                     for ln in wrap(title, 'LatoBd', 7.4, pw - 2)]
            if where:
                lines += [(ln, 'LatoR', 6.9, ON_DARK_MUTE, 3.2)
                          for ln in wrap(where, 'LatoR', 6.9, pw - 2)]
            lines.append((when, 'LatoR', 6.8, HexColor('#7FA3B4'), 3.0))
            for ln, fnt, sz, col, lead in lines:
                cc.setFont(fnt, sz)
                cc.setFillColor(col)
                cc.drawString(px, Y(t), ln)
                t += lead
            t += 2.4
        return t - 1.2

    def blk_devices(cc, t):
        label(cc, t, 'Platforms & Devices')
        t += 6.2
        cx = px
        for item in DEVICES:
            tw = pdfmetrics.stringWidth(item, 'LatoR', 6.8) + 4.4 * mm
            if cx + tw > SB - px + 0.5:
                cx = px
                t += 5.6
            cc.setStrokeColor(HexColor('#3B5768'))
            cc.setLineWidth(0.5)
            cc.roundRect(cx, Y(t + 4.6), tw, 4.6 * mm, 2.3 * mm, stroke=1, fill=0)
            cc.setFont('LatoR', 6.8)
            cc.setFillColor(ON_DARK)
            cc.drawString(cx + 2.2 * mm, Y(t + 1.6), item)
            cx += tw + 1.8 * mm
        return t + 4.6

    def blk_interests(cc, t):
        label(cc, t, 'Interests')
        t += 6.2
        cx = px
        for item in INTERESTS:
            tw = pdfmetrics.stringWidth(item, 'LatoR', 6.8) + 4.6 * mm
            if cx + tw > SB - px + 0.5:
                cx = px
                t += 5.6
            cc.setStrokeColor(HexColor('#3B5768'))
            cc.setLineWidth(0.5)
            cc.roundRect(cx, Y(t + 4.7), tw, 4.7 * mm, 2.35 * mm, stroke=1, fill=0)
            cc.setFont('LatoR', 6.8)
            cc.setFillColor(ON_DARK)
            cc.drawString(cx + 2.3 * mm, Y(t + 1.6), item)
            cx += tw + 1.9 * mm
        return t + 4.7

    blocks = [blk_contact, blk_langs, blk_edu, blk_focus, blk_devices, blk_interests]
    start_top = 96.0
    bottom_limit = 283.0

    # ---- measurement with a null canvas ----
    class Null:
        def __getattr__(self, item):
            return lambda *a, **k: 0

    null = Null()
    cur, cum = 0.0, []
    for b in blocks:
        cur = b(null, cur)
        cum.append(cur)
    heights = [cum[0]] + [cum[i] - cum[i - 1] for i in range(1, len(cum))]
    total = cum[-1]
    slack = (bottom_limit - start_top) - total
    extra = max(0.0, min(slack / (len(blocks) - 1), 15.6)) if slack > 0 else 0.0

    # ---- draw ----
    t = start_top
    for i, b in enumerate(blocks):
        if i:
            t += extra
            rule(c, t - 4.2)
        t = b(c, t)
    panel_end = t

    # ---- name (drawn after blocks so the photo never covers it) ----
    name_top = 62.0
    tracked(c, px, Y(name_top), NAME_FIRST, 'LatoBk', 21.0, WHITE, 2.2)
    tracked(c, px, Y(name_top + 9.0), NAME_LAST, 'LatoBk', 21.0, WHITE, 2.2)
    c.setFillColor(TEAL)
    c.rect(px, Y(name_top + 12.2), 14 * mm, 1.0, stroke=0, fill=1)
    c.setFont('LatoBd', 8.2)
    c.setFillColor(ON_DARK)
    c.drawString(px, Y(name_top + 18.4), ROLE)
    for i, ln in enumerate(wrap(ROLE2, 'LatoR', 7.4, pw)):
        c.setFont('LatoR', 7.4)
        c.setFillColor(ON_DARK_MUTE)
        c.drawString(px, Y(name_top + 23.8 + i * 3.9), ln)

    # ================= right column =================
    def right_column(cc, eg, draw_rail=True):
        rx = SB + 12.5 * mm
        rw = W - rx - 13 * mm
        ry = HM * mm - 13.2 * mm

        section(cc, rx, ry, 'Profile', rx + rw)
        ry = wrap_para(cc, rx, ry - 6.6 * mm, SUMMARY, 'LatoR', 9.0, 4.5 * mm, BODY, rw)

        ry -= (9.0 + eg) * mm
        section(cc, rx, ry, 'Professional Experience', rx + rw)
        rail_x = rx + 1.7
        rail_top = ry - 8.6 * mm
        ry -= 8.6 * mm

        for idx, job in enumerate(EXPERIENCE):
            if idx:
                ry -= (2.6 + eg * 0.7) * mm
            cc.setFillColor(HexColor('#FFFFFF'))
            cc.circle(rail_x, ry + 1.2, 2.6, stroke=0, fill=1)
            cc.setStrokeColor(HexColor('#B9CBD2') if idx else TEAL_D)
            cc.setLineWidth(1.0)
            cc.circle(rail_x, ry + 1.2, 2.6, stroke=1, fill=0)
            if idx == 0:
                cc.setFillColor(TEAL_D)
                cc.circle(rail_x, ry + 1.2, 1.2, stroke=0, fill=1)

            tx = rx + 8.4 * mm
            tw_ = rw - 8.4 * mm
            cc.setFont('LatoBd', 10.0)
            cc.setFillColor(INK)
            cc.drawString(tx, ry, job['role'])
            cc.setFont('LatoBd', 7.2)
            cc.setFillColor(TEAL_D)
            cc.drawRightString(rx + rw, ry + 0.5, job['date'].upper())

            ry -= 4.7 * mm
            cc.setFont('LatoR', 8.4)
            cc.setFillColor(SUB)
            cc.drawString(tx, ry, job['org'])
            ry -= 3.8 * mm
            cc.setFont('LatoR', 7.8)
            cc.setFillColor(MUTE)
            cc.drawString(tx, ry, job['place'])
            ry -= 5.2 * mm

            for b in job['bullets']:
                lines = wrap(b, 'LatoR', 8.9, tw_ - 5.0 * mm)
                cc.setFillColor(TEAL)
                cc.circle(tx + 1.2, ry + 1.0, 1.2, stroke=0, fill=1)
                for i, ln in enumerate(lines):
                    cc.setFont('LatoR', 8.9)
                    cc.setFillColor(BODY)
                    cc.drawString(tx + 4.8 * mm, ry - i * 4.25 * mm, ln)
                ry -= len(lines) * 4.25 * mm + 1.2 * mm

        if draw_rail:
            cc.setStrokeColor(HexColor('#DCE4E7'))
            cc.setLineWidth(0.9)
            cc.line(rail_x, rail_top, rail_x, ry + 6.0 * mm)

        # ---- training ----
        ry -= (7.8 + eg) * mm
        section(cc, rx, ry, 'Training & Certification', rx + rw)
        t_top = ry - 7.0 * mm
        ry -= 7.0 * mm
        for idx, (title, where, when) in enumerate(TRAINING):
            if draw_rail:
                cc.setFillColor(HexColor('#FFFFFF'))
                cc.circle(rail_x, ry + 1.2, 2.2, stroke=0, fill=1)
                cc.setStrokeColor(HexColor('#B9CBD2'))
                cc.setLineWidth(0.9)
                cc.circle(rail_x, ry + 1.2, 2.2, stroke=1, fill=0)
            tx2 = rx + 8.4 * mm
            cc.setFont('LatoBd', 8.8)
            cc.setFillColor(INK)
            cc.drawString(tx2, ry, title)
            cc.setFont('LatoBd', 7.0)
            cc.setFillColor(GOLD)
            cc.drawRightString(rx + rw, ry + 0.3, when.upper())
            ry -= 3.9 * mm
            if where:
                cc.setFont('LatoR', 7.9)
                cc.setFillColor(MUTE)
                cc.drawString(tx2, ry, where)
                ry -= 3.5 * mm
            ry -= (2.0 + eg * 0.5) * mm
        if draw_rail:
            cc.setStrokeColor(HexColor('#E3EAEC'))
            cc.setLineWidth(0.8)
            cc.line(rail_x, t_top, rail_x, ry + 3.2 * mm)

        # ---- skills ----
        ry -= (5.6 + eg) * mm
        section(cc, rx, ry, 'Core Skills', rx + rw)
        ry -= 6.4 * mm
        colw = (rw - 5 * mm) / 2
        half = (len(SKILLS) + 1) // 2
        for i, sk in enumerate(SKILLS):
            col, row = i // half, i % half
            bx = rx + col * (colw + 5 * mm)
            byy = ry - row * (5.6 + eg * 0.35) * mm
            cc.setFillColor(GOLD)
            cc.circle(bx + 1.0, byy + 1.1, 1.0, stroke=0, fill=1)
            cc.setFont('LatoR', 8.2)
            cc.setFillColor(BODY)
            cc.drawString(bx + 3.9 * mm, byy, sk)
        return ry - (half - 1) * (5.6 + eg * 0.35) * mm, half

    # measure the right column, then stretch its gaps to fill the page
    class NullC:
        def __getattr__(self, item):
            return lambda *a, **k: 0

    nc = NullC()
    target = 19.0 * mm              # the skills grid should finish ~19 mm above the bottom edge
    e0, half = right_column(nc, 0.0, draw_rail=False)
    e1, _ = right_column(nc, 3.0, draw_rail=False)
    slope = (e1 - e0) / 3.0         # points of page travel per unit of extra gap
    eg = 0.0
    if slope < -1e-6:
        eg = max(0.0, min(3.0, (e0 - target) / -slope))
    e2, half = right_column(nc, eg, draw_rail=False)
    if slope < -1e-6 and abs(e2 - target) > 0.8 * mm:
        eg = max(0.0, min(3.0, eg + (e2 - target) / -slope))

    ry, half = right_column(c, eg)

    c.setFont('LatoR', 6.8)
    c.setFillColor(HexColor('#A6B1B8'))
    c.drawRightString(W - 13 * mm, 8.6 * mm,
                      'Ahmed Lashin  ·  Curriculum Vitae  ·  References available on request')

    print('panel ends %.1f mm · right column ends %.1f mm · extra gap %.2f mm'
          % (panel_end, HM - ry / mm, eg))

    c.showPage()
    c.save()


if __name__ == '__main__':
    out = os.path.join(BASE, 'Ahmed_Lashin_CV.pdf')
    build(out)
    print('built', out)
