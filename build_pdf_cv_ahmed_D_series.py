"""
Five photo-forward variations of design D (Ahmed Lashin, one page A4).

All five keep D's language — ink text, rust section labels, hairline rules,
dates in small tracked caps above every role — but each solves the portrait
differently:

  D1 — portrait beside the name (header row)
  D2 — dark side rail holding the portrait, contact and skills
  D3 — large centred portrait, name and contact stacked under it
  D4 — soft grey header band, square portrait inside it
  D5 — ink header with a ringed portrait + dates in a left gutter

Output: Ahmed_Lashin_CV_D1.pdf ... Ahmed_Lashin_CV_D5.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from PIL import Image as PILImage, ImageDraw

import build_pdf_cv_ahmed_variants as V
from build_pdf_cv_ahmed_variants import (
    W, H, wrap, tracked, rule, photosq, tw_tracked,
    NAME, ROLE, ROLE2, CONTACT, SUMMARY, EXPERIENCE, TRAINING, SKILLS,
    EDU, LANGS, INTERESTS, FOCUS, DEVICES,
)

ROLE2 = 'Patient Support  ·  Device Education  ·  Technical Sales'

LANG_LINE = 'Arabic — Excellent   ·   English — Excellent'
REG_LINE = ('Egyptian Engineers Syndicate — member   ·   '
            'Saudi Council of Engineers — member while in Riyadh')
MIL_LINE = 'Military service — completed one year (Egypt)'
LOC_LINE = 'Egypt & Saudi Arabia  ·  Saudi iqama — transferable'

BASE = os.path.dirname(os.path.abspath(__file__))

INK = HexColor('#15202B')
BODY = HexColor('#44515C')
RUST = HexColor('#A9502F')
MUTE = HexColor('#8B97A1')
RULE = HexColor('#C9CFD4')
HAIR = HexColor('#E2E6E9')
PAPER = HexColor('#FFFFFF')
CREAM = HexColor('#F2F1EC')

# ---------------- content: enriched with the hands-on work ----------------
SUMMARY = ('Biomedical engineer with 10+ years in patient-facing medical device work — patient enrolment and education after cochlear implantation, case documentation through the warranty and repair cycle, and field coverage plus branch logistics across five branches. Trains new staff, patients and clinicians; now seeking patient support and medical device sales roles.')
SKILLS = [
    'Installation & commissioning — home, ward, ICU',
    'Troubleshooting, alarm explanation & fault handling',
    'Sleep & home-care devices — CPAP, BiPAP, ventilation, O2 concentrators',
    'Patient & clinician education — set-up, alarms, home use',
    'Training new engineers, patients and clinicians on the device range',
    'Multi-branch field service & branch logistics',
    'Device programming — MED-EL MAESTRO',
    'Patient case follow-up, warranty & spare parts',
    'Online store — listings, pricing, order fulfilment',
    'Complaint & fault reporting with the device record',
]

EXPERIENCE = [
    dict(role='Senior Engineer — Service & Repair',
         org='Attieh Medico · MED-EL agency', place='Riyadh head office',
         date='2020 — 2024',
         bullets=[
             'Hand over MED-EL sound processors after cochlear implantation to hundreds of patients across five branches — coaching each one through the parts, how they assemble, and how to keep the device in use and in storage.',
             "Diagnose returned RONDO, RONDO 2, RONDO 3, SONNET, SONNET 2 and OPUS 2 processors, replace the failed part and settle warranty status per device — charged or covered per the manufacturer's record.",
             "Collect failed parts from all patients, file the manufacturer's service sheet for each, and keep loan devices and parts in stock so no patient goes without a working processor while repairs run (up to three months).",
             "Load the fitting/programming file onto new and repaired processors using MED-EL's MAESTRO fitting software.",
             "Trained five new engineers on the MED-EL processor range — fitting software, repair workflow and warranty handling.",
             "Ran branch logistics for the Riyadh head office and the Jeddah, Abha, Khobar and Buraidah branches — daily contact with all five to cover their needs, device and spare-part distribution, order taking, and demand forecasting from each branch's sales and implant surgery volumes.",
         ]),
    dict(role='Technical Support Engineer',
         org='Respicare · Resmed & Philips devices', place='Sheraton, Cairo',
         date='2015 — 2019',
         bullets=[
             "Installed and commissioned CPAP, BiPAP and home-care ventilation in patients' homes, hospital wards and intensive care, plus portable oxygen units — then trained patients, nurses and physicians on set-up and alarms, following each case until the device was in safe home use.",
             "Presented the company's sleep and critical-care ventilation range to doctors at in-service workshops and hospital visits.",
             'Supported stepping patients down from ICU to a standard room once stable, freeing critical-care beds; also covered the Alexandria branch for six months.',
         ]),
    dict(role='Technical Support Engineer',
         org='Egycare · Resmed agency', place='Nasr City, Cairo',
         date='2013 — 2015',
         bullets=[
             'Installed, set up and serviced respiratory-care equipment in homes and hospitals, including ICU installations.',
             'Ran preventive maintenance visits and reported every fault and product complaint to the manufacturer with the device record, keeping the installed fleet working in Cairo.',
         ]),
    dict(role='Freelance & Self-employment',
         org='Own business', place='Egypt',
         date='2019 — 2020  ·  2024 — Present',
         bullets=[
             'Stream Master Store — built and now run the website of my own online store, selling digital products.',
             'Handle 450 orders a month — buying the stock, setting the prices, writing the listings and running customer support.',
             'Separately, after leaving Respicare, bought home oxygen concentrators and rented them to patients with chronic low blood oxygen — delivery, set-up and user training, with units serviced and faulty ones swapped.',
         ]),
]

CONTACT = ['Cairo, Egypt', '+20 107 033 0835', '+966 59 397 8698',
           'ahmedlasheenrespicare@gmail.com']

LICENCE = 'Driving licence'
DEVICES_LINE = ('MED-EL (RONDO, RONDO 2, SONNET, OPUS 2)  ·  ResMed  ·  Philips  ·  CPAP, BiPAP, ICU ventilation  ·  oxygen concentrators')

M = 15 * mm
CW = W - 2 * M
BOTTOM_LIMIT = 283 * mm


# ---------------------------------------------------------------- helpers
def rgba(col, a=255):
    if isinstance(col, (tuple, list)):
        return tuple(col) if len(col) == 4 else tuple(col) + (a,)
    if hasattr(col, 'red'):
        return (int(col.red * 255), int(col.green * 255), int(col.blue * 255),
                int(getattr(col, 'alpha', 1) * 255))
    raise TypeError(col)


def photo_rect(c, x, y_top, side, radius=2.0 * mm, ring=None, ring_w=1.2,
               shadow=None, crop=(0.485, 0.44, 0.88)):
    """Square crop of the portrait, optionally rounded / ringed / shadowed."""
    S = 4
    box = int(side + 2 * 6 * mm)
    im = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
    pad = 6 * mm * S

    if shadow:
        dx, dy, blur, col = shadow
        col = rgba(col)
        sh = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [pad + dx * S, pad + dy * S, pad + side * S + dx * S, pad + side * S + dy * S],
            radius=radius * S, fill=col)
        from PIL import ImageFilter
        im = PILImage.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur * S * 0.5)))

    if ring is not None:
        ring = rgba(ring)
        rg = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
        ImageDraw.Draw(rg).rounded_rectangle(
            [pad - ring_w * S, pad - ring_w * S,
             pad + side * S + ring_w * S, pad + side * S + ring_w * S],
            radius=(radius + ring_w) * S, fill=ring)
        im = PILImage.alpha_composite(im, rg)

    src = photosq(*crop).resize((int(side * S), int(side * S)), PILImage.LANCZOS)
    mask = PILImage.new('L', (int(side * S), int(side * S)), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, side * S - 1, side * S - 1],
                                           radius=radius * S, fill=255)
    layer = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
    layer.paste(src, (int(pad), int(pad)), mask)
    im = PILImage.alpha_composite(im, layer)

    path = '/tmp/dv_ph_%d_%d_%d.png' % (int(side), int(x), int(radius))
    im.save(path)
    c.drawImage(path, x - 6 * mm, y_top - side - 6 * mm, width=box, height=box, mask='auto')


def photo_img(c, x, y_top, w, h, radius=2.0 * mm, ring=None, ring_w=1.2,
              shadow=None, src='source_photo.png', matte=0.0, matte_color=None):
    """The WHOLE portrait (suit, shoulders, background) inside a w x h frame.

    The source is 912x1152, so a frame near that aspect shows the full photo
    with no crop at all — used for the photo-forward D series.
    """
    S = 4
    pad = 6 * mm
    box = int(max(w, h) + 2 * pad)
    im = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
    pd = int(pad * S)

    fx, fy, fw, fh = pd, pd + (box - 2 * pad) * S - h * S, w * S, h * S
    fx, fy = pd, pd + int((box - 2 * pad) * S) - int(h * S)

    if shadow:
        dx, dy, blur, col = shadow
        sh = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [fx + dx * S, fy + dy * S, fx + fw + dx * S, fy + fh + dy * S],
            radius=radius * S, fill=rgba(col))
        from PIL import ImageFilter
        im = PILImage.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur * S * 0.5)))

    if ring is not None:
        rg = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
        ImageDraw.Draw(rg).rounded_rectangle(
            [fx - ring_w * S, fy - ring_w * S, fx + fw + ring_w * S, fy + fh + ring_w * S],
            radius=(radius + ring_w) * S, fill=rgba(ring))
        im = PILImage.alpha_composite(im, rg)

    src_im = PILImage.open(os.path.join(V.AS, 'ahmed', src)).convert('RGBA')
    sw, sh_ = src_im.size
    target = w / h
    if sw / sh_ > target:                       # too wide -> crop sides
        nw = int(sh_ * target)
        src_im = src_im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh_))
    else:                                       # too tall -> crop top/bottom
        nh = int(sw / target)
        src_im = src_im.crop((0, 0, sw, nh))
    src_im = src_im.resize((int(fw), int(fh)), PILImage.LANCZOS)

    mask = PILImage.new('L', (int(fw), int(fh)), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, int(fw) - 1, int(fh) - 1],
                                           radius=radius * S, fill=255)
    layer = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
    layer.paste(src_im, (int(fx), int(fy)), mask)
    im = PILImage.alpha_composite(im, layer)

    if matte:
        # white mount around the photo: the print sits inside a card, so the
        # subject reads smaller (and the photo keeps its own aspect ratio)
        mc = rgba(matte_color or (255, 255, 255, 255))
        mt = int(matte * S)
        card = PILImage.new('RGBA', (int(fw) + 2 * mt, int(fh) + 2 * mt), (0, 0, 0, 0))
        ImageDraw.Draw(card).rounded_rectangle(
            [0, 0, card.width - 1, card.height - 1], radius=int(radius * S) + mt // 2, fill=mc)
        crop = im.crop((int(fx), int(fy), int(fx + fw), int(fy + fh)))
        card.paste(crop, (mt, mt), crop)
        im = PILImage.new('RGBA', (box * S, box * S), (0, 0, 0, 0))
        im.paste(card, (int(fx) - mt, int(fy) - mt), card)

    path = '/tmp/whole_ph_%d_%d_%d.png' % (int(w), int(h), int(x))
    im.save(path)
    c.drawImage(path, x - pad, y_top - box + pad, width=box, height=box, mask='auto')


def photo_circle_at(c, cx, cy, r, ring=None, ring_w=1.8, shadow=(0, 3, 8, (15, 25, 35, 80))):
    V.photo_circle(c, cx, cy, r, ring=ring, ring_w=ring_w, shadow=shadow)


def label(c, x, y, text, color=RUST, size=7.6, tracking=1.1):
    tracked(c, x, y, text, 'LatoBd', size, color, tracking)


def label_r(c, xr, y, text, color=RUST, size=7.5, tracking=1.0):
    t = text.upper()
    tracked(c, xr - tw_tracked(t, 'LatoBd', size, tracking), y, t, 'LatoBd', size, color, tracking)


def sect(c, x, y, text, width, before=0.0, color=RUST, line=HAIR, size=7.6):
    y -= before
    label(c, x, y, text, color, size)
    rule(c, x, y - 1.7 * mm, x + width, line, 0.55)
    return y - 5.1 * mm


def body_text(c, x, y, width, text, size=8.8, lead=4.15 * mm, color=BODY, after=0.0):
    for ln in wrap(text, 'LatoR', size, width):
        c.setFont('LatoR', size)
        c.setFillColor(color)
        c.drawString(x, y, ln)
        y -= lead
    return y - after


def bullet_list(c, x, y, width, items, size=8.6, lead=4.1 * mm, gap=1.0 * mm,
                color=BODY, dot=RUST, indent=4.2 * mm):
    for b in items:
        c.setFillColor(dot)
        c.circle(x + 1.1, y + 1.0, 0.95, stroke=0, fill=1)
        for i, ln in enumerate(wrap(b, 'LatoR', size, width - indent)):
            c.setFont('LatoR', size)
            c.setFillColor(color)
            c.drawString(x + indent, y - i * lead, ln)
        y -= len(wrap(b, 'LatoR', size, width - indent)) * lead + gap
    return y


def role_head(c, x, y, width, job, date_color=RUST, role=11.0, org=8.8, place=8.2,
              after_date=4.4 * mm, after_role=4.3 * mm, after_org=3.6 * mm):
    label(c, x, y, job['date'].upper(), date_color, 7.4, 1.0)
    y -= after_date
    c.setFont('LatoBd', role)
    c.setFillColor(INK)
    c.drawString(x, y, job['role'])
    y -= after_role
    c.setFont('LatoR', org)
    c.setFillColor(BODY)
    c.drawString(x, y, job['org'])
    if job['place']:
        c.setFont('LatoR', place)
        c.setFillColor(MUTE)
        c.drawRightString(x + width, y, job['place'])
    return y - after_org


def finish(c, y, path, title, x=None):
    c.setFont('LatoR', 7.6)
    c.setFillColor(MUTE)
    c.drawString(M if x is None else x, 9.5 * mm, 'Ahmed Lashin  ·  Curriculum Vitae  ·  References available on request')
    end = (H - y) / mm
    print('%-26s content ends %6.1f mm from top   %s' % (os.path.basename(path), end,
                                                         'OK' if end <= 283 else 'OVERFLOW'))
    c.showPage()
    c.save()


def skills_two_col(c, x, y, width, size=8.6, lead=4.1 * mm, gapx=None):
    half = (len(SKILLS) + 1) // 2
    colw = width / 2.0
    # keep the longest column readable: shrink only if a line would overrun the gutter
    widest = max(pdfmetrics.stringWidth(sk, 'LatoR', size) for sk in SKILLS)
    avail = colw - 6.4 * mm
    if widest > avail:
        size = size * avail / widest
        lead = 3.5 * mm
    else:
        lead = min(lead, 3.5 * mm) if size < 8.6 else lead
    for r in range(half):
        c.setFont('LatoR', size)
        c.setFillColor(BODY)
        c.drawString(x + 4.2 * mm, y, SKILLS[r])
        c.setFillColor(RUST)
        c.circle(x + 1.1, y + 1.0, 0.95, stroke=0, fill=1)
        if r + half < len(SKILLS):
            c.setFont('LatoR', size)
            c.setFillColor(BODY)
            c.drawString(x + colw + 4.2 * mm, y, SKILLS[r + half])
            c.setFillColor(RUST)
            c.circle(x + colw + 1.1, y + 1.0, 0.95, stroke=0, fill=1)
        y -= lead
    return y


# =====================================================================
#  D1 — portrait beside the name
# =====================================================================
def build_D1(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (D1, portrait header)')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    top = H - 14 * mm
    ph_w, ph_h = 27.0 * mm, 34.1 * mm          # the source photo's own 912x1152 ratio
    MATTE = 3.4 * mm
    photo_img(c, M + MATTE, top - MATTE, ph_w, ph_h, radius=0.6 * mm,
              shadow=(0, 2, 5, (20, 30, 40, 45)), matte=MATTE, src='source_photo.png')

    nx = M + ph_w + 2 * MATTE + 9 * mm
    c.setFont('LatoBk', 24)
    c.setFillColor(INK)
    c.drawString(nx, top - 10.5 * mm, NAME)

    tracked(c, nx, top - 16.5 * mm, ROLE.upper(), 'LatoBd', 8.0, RUST, 1.2)
    c.setFont('LatoR', 8.4)
    c.setFillColor(MUTE)
    c.drawString(nx, top - 21.5 * mm, ROLE2)
    c.setFont('LatoR', 8.4)
    c.setFillColor(BODY)
    c.drawString(nx, top - 26.4 * mm, LOC_LINE)
    c.drawString(nx, top - 30.8 * mm, CONTACT[1] + '  ·  ' + CONTACT[2] + '  ·  ' + LICENCE)
    c.drawString(nx, top - 35.2 * mm, CONTACT[3])

    y = top - ph_h - 2 * MATTE - 4.2 * mm
    rule(c, M, y, M + CW, RULE, 0.9)

    y -= 2.6 * mm
    y = body_text(c, M, y, CW, SUMMARY, size=8.5, lead=3.9 * mm, after=0.0 * mm)

    y = sect(c, M, y, 'EXPERIENCE', CW, before=2.4 * mm)
    for i, job in enumerate(EXPERIENCE):
        if i:
            y -= 0.3 * mm
        y = role_head(c, M, y, CW, job, role=10.2, after_date=3.5 * mm, after_role=3.4 * mm,
                      after_org=3.1 * mm)
        y = bullet_list(c, M, y, CW, job['bullets'], size=7.8, lead=3.35 * mm, gap=0.15 * mm)

    y = sect(c, M, y, 'TRAINING', CW, before=1.6 * mm)
    for title, where, when in TRAINING:
        c.setFont('LatoR', 9.6)
        c.setFillColor(INK)
        c.drawString(M, y, title)
        label_r(c, M + CW, y, when, RUST, 7.6, 1.0)
        y -= 3.9 * mm
        c.setFont('LatoR', 8.4)
        c.setFillColor(MUTE)
        c.drawString(M, y, where)
        y -= 3.6 * mm

    y = sect(c, M, y, 'CORE SKILLS', CW, before=1.2 * mm)
    y = skills_two_col(c, M, y, CW, size=8.3, lead=3.8 * mm)

    y = sect(c, M, y, 'EDUCATION', CW, before=1.4 * mm)
    c.setFont('LatoR', 9.6)
    c.setFillColor(INK)
    c.drawString(M, y, "%s — %s" % (EDU[0], EDU[3]))
    y -= 3.9 * mm
    c.setFont('LatoR', 8.8)
    c.setFillColor(MUTE)
    c.drawString(M, y, '%s, %s' % (EDU[1], EDU[2]))
    y -= 3.6 * mm

    y = sect(c, M, y, 'LANGUAGES  ·  DEVICES', CW, before=1.6 * mm)
    c.setFont('LatoR', 8.8)
    c.setFillColor(BODY)
    c.drawString(M, y, LANG_LINE)
    y -= 3.7 * mm
    c.setFont('LatoR', 7.4)
    c.drawString(M, y, DEVICES_LINE)
    c.setFont('LatoR', 8.8)
    y -= 3.7 * mm
    c.drawString(M, y, REG_LINE)
    y -= 3.7 * mm
    c.drawString(M, y, MIL_LINE)
    finish(c, y, path, 'D1')


# =====================================================================
#  D2 — dark side rail
# =====================================================================
def build_D2(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (D2, dark rail)')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    RAIL = 66 * mm
    c.setFillColor(INK)
    c.rect(0, 0, RAIL, H, stroke=0, fill=1)

    ph_w, ph_h = 44.0 * mm, 52.0 * mm
    px = (RAIL - ph_w) / 2
    photo_img(c, px, H - 16 * mm, ph_w, ph_h, radius=2.2 * mm,
              ring=(255, 255, 255, 255), ring_w=1.2, shadow=(0, 4, 8, (0, 0, 0, 140)))

    rx = 8 * mm
    rw = RAIL - 2 * rx
    y = H - 16 * mm - ph_h - 9 * mm

    def rail_label(yy, text):
        tracked(c, rx, yy, text, 'LatoBd', 7.4, HexColor('#D08B6E'), 1.1)
        rule(c, rx, yy - 1.7 * mm, rx + rw, Color(1, 1, 1, alpha=0.16), 0.5)
        return yy - 5.0 * mm

    def rail_line(yy, text, size=8.6, color=Color(1, 1, 1, alpha=0.86), lead=4.1 * mm, indent=0):
        for ln in wrap(text, 'LatoR', size, rw - indent):
            c.setFont('LatoR', size)
            c.setFillColor(color)
            c.drawString(rx + indent, yy, ln)
            yy -= lead
        return yy

    y = rail_label(y, 'CONTACT')
    y = rail_line(y, CONTACT[0], 8.6)
    y = rail_line(y, CONTACT[1], 8.6)
    y = rail_line(y, CONTACT[2], 8.4, lead=3.9 * mm)
    y = rail_line(y, CONTACT[3], 7.6, lead=3.9 * mm)
    y = rail_line(y, LICENCE, 7.6, lead=3.9 * mm)
    y -= 3.4 * mm

    y = rail_label(y, 'CORE SKILLS')
    for sk in SKILLS:
        c.setFillColor(HexColor('#D08B6E'))
        c.circle(rx + 1.0, y + 1.05, 0.9, stroke=0, fill=1)
        y = rail_line(y, sk, 8.2, lead=4.5 * mm, indent=3.8 * mm)
    y -= 2.3 * mm

    y = rail_label(y, 'LANGUAGES')
    for lang, lvl, _ in LANGS:
        c.setFont('LatoR', 8.6)
        c.setFillColor(Color(1, 1, 1, alpha=0.86))
        c.drawString(rx, y, lang)
        c.setFont('LatoR', 8.2)
        c.setFillColor(Color(1, 1, 1, alpha=0.55))
        c.drawRightString(rx + rw, y, lvl)
        y -= 4.6 * mm
    y -= 2.4 * mm

    y = rail_label(y, 'DEVICES')
    y = rail_line(y, 'MED-EL (RONDO, SONNET, OPUS 2)  ·  ResMed  ·  Philips', 7.8, lead=3.6 * mm)
    y = rail_line(y, 'CPAP, BiPAP and home ventilation  ·  ICU ventilators', 7.8, lead=3.6 * mm)
    y = rail_line(y, 'Oxygen concentrators', 7.8, lead=3.6 * mm)
    y -= 2.0 * mm

    y = rail_label(y, 'REGISTRATION')
    y = rail_line(y, 'Egyptian Engineers Syndicate', 7.8, lead=3.6 * mm)
    y = rail_line(y, 'Saudi Council of Engineers — while in Riyadh', 7.8, lead=3.6 * mm)
    y = rail_line(y, 'Military service — one year (Egypt)', 7.8, lead=3.6 * mm)

    # ---- main column
    x = RAIL + 12 * mm
    wid = W - x - M
    y = H - 19 * mm

    c.setFont('LatoBk', 24)
    c.setFillColor(INK)
    c.drawString(x, y, NAME)
    y -= 5.8 * mm
    tracked(c, x, y, ROLE.upper(), 'LatoBd', 7.9, RUST, 1.2)
    y -= 4.8 * mm
    c.setFont('LatoR', 8.5)
    c.setFillColor(MUTE)
    c.drawString(x, y, ROLE2)
    y -= 2.8 * mm
    rule(c, x, y, x + wid, RULE, 0.9)
    y -= 5.6 * mm

    y = body_text(c, x, y, wid, SUMMARY, size=8.4, lead=3.9 * mm, after=0.1 * mm)

    y = sect(c, x, y, 'EXPERIENCE', wid, before=3.4 * mm)
    for i, job in enumerate(EXPERIENCE):
        if i:
            y -= 1.2 * mm
        y = role_head(c, x, y, wid, job, role=10.4, org=8.6, place=7.9,
                      after_date=3.4 * mm, after_role=3.3 * mm, after_org=2.8 * mm)
        y = bullet_list(c, x, y, wid, job['bullets'], size=7.9, lead=3.5 * mm, gap=0.15 * mm)

    y = sect(c, x, y, 'TRAINING', wid, before=3.0 * mm)
    for title, where, when in TRAINING:
        c.setFont('LatoR', 9.4)
        c.setFillColor(INK)
        c.drawString(x, y, title)
        label_r(c, x + wid, y, when, RUST, 7.4, 1.0)
        y -= 4.3 * mm
        c.setFont('LatoR', 8.4)
        c.setFillColor(MUTE)
        c.drawString(x, y, where)
        y -= 3.8 * mm

    y = sect(c, x, y, 'EDUCATION', wid, before=2.2 * mm)
    c.setFont('LatoR', 9.4)
    c.setFillColor(INK)
    c.drawString(x, y, "%s — %s" % (EDU[0], EDU[3]))
    y -= 4.1 * mm
    c.setFont('LatoR', 8.4)
    c.setFillColor(MUTE)
    c.drawString(x, y, '%s, %s' % (EDU[1], EDU[2]))
    finish(c, y, path, 'D2', x=x)


# =====================================================================
#  D3 — centred portrait
# =====================================================================
def build_D3(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (D3, centred portrait)')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    cx = W / 2.0
    top = H - 10 * mm
    ph_w, ph_h = 23.0 * mm, 29.0 * mm
    photo_img(c, cx - ph_w / 2, top, ph_w, ph_h, radius=1.6 * mm,
              ring=(255, 255, 255, 255), ring_w=1.2, shadow=(0, 3, 8, (20, 30, 40, 60)))

    c.setFont('LatoBk', 24)
    c.setFillColor(INK)
    tw = pdfmetrics.stringWidth(NAME, 'LatoBk', 24)
    c.drawString(cx - tw / 2, top - ph_h - 7.0 * mm, NAME)

    y = top - ph_h - 12.6 * mm
    tr = ROLE.upper()
    tw = sum(pdfmetrics.stringWidth(ch, 'LatoBd', 8.2) + 1.3 for ch in tr) - 1.3
    tracked(c, cx - tw / 2, y, tr, 'LatoBd', 8.2, RUST, 1.3)

    y -= 5.2 * mm
    c.setFillColor(BODY)
    for k, txt, sz in ((0, ROLE2, 8.5),
                       (1, LOC_LINE, 8.6),
                       (2, CONTACT[1] + '   ·   ' + CONTACT[2] + '   ·   ' + LICENCE, 8.6)):
        c.setFont('LatoR', sz)
        tw = pdfmetrics.stringWidth(txt, 'LatoR', sz)
        c.drawString(cx - tw / 2, y - k * 4.2 * mm, txt)

    y -= 12.0 * mm
    rule(c, M, y, M + CW, RULE, 0.9)

    y -= 4.0 * mm
    y = body_text(c, M, y, CW, SUMMARY, size=8.4, lead=3.9 * mm, after=0.0 * mm)

    y = sect(c, M, y, 'EXPERIENCE', CW, before=2.3 * mm)
    for i, job in enumerate(EXPERIENCE):
        if i:
            y -= 0.3 * mm
        y = role_head(c, M, y, CW, job, role=9.7, after_date=2.8 * mm, after_role=2.7 * mm, after_org=2.7 * mm)
        y = bullet_list(c, M, y, CW, job['bullets'], size=7.6, lead=3.25 * mm, gap=0.1 * mm)

    y = sect(c, M, y, 'TRAINING', CW, before=1.5 * mm)
    for title, where, when in TRAINING:
        c.setFont('LatoR', 9.6)
        c.setFillColor(INK)
        c.drawString(M, y, title)
        label_r(c, M + CW, y, when, RUST, 7.6, 1.0)
        y -= 4.2 * mm
        c.setFont('LatoR', 8.4)
        c.setFillColor(MUTE)
        c.drawString(M, y, where)
        y -= 3.9 * mm

    y = sect(c, M, y, 'CORE SKILLS', CW, before=1.0 * mm)
    y = skills_two_col(c, M, y, CW, size=8.2, lead=3.7 * mm)

    y = sect(c, M, y, 'EDUCATION', CW, before=2.1 * mm)
    c.setFont('LatoR', 9.6)
    c.setFillColor(INK)
    c.drawString(M, y, "%s — %s   ·   %s, %s" % (EDU[0], EDU[3], EDU[1], EDU[2]))
    y -= 4.4 * mm

    y = sect(c, M, y, 'LANGUAGES  ·  DEVICES', CW, before=1.8 * mm)
    c.setFont('LatoR', 8.8)
    c.setFillColor(BODY)
    c.drawString(M, y, LANG_LINE)
    y -= 3.7 * mm
    c.setFont('LatoR', 7.4)
    c.drawString(M, y, DEVICES_LINE)
    c.setFont('LatoR', 8.8)
    y -= 3.7 * mm
    c.drawString(M, y, REG_LINE)
    y -= 3.7 * mm
    c.drawString(M, y, MIL_LINE)
    finish(c, y, path, 'D3')


# =====================================================================
#  D4 — soft grey band with a square portrait
# =====================================================================
def build_D4(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (D4, grey band)')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    BH = 43 * mm
    c.setFillColor(CREAM)
    c.rect(0, H - BH, W, BH, stroke=0, fill=1)

    ph_w, ph_h = 25.0 * mm, 30.0 * mm
    px = M + 2 * mm
    photo_img(c, px, H - 6.0 * mm, ph_w, ph_h, radius=1.6 * mm,
              ring=PAPER, ring_w=1.6, shadow=(0, 2, 6, (20, 30, 40, 55)))

    nx = px + ph_w + 9 * mm
    c.setFont('LatoBk', 25)
    c.setFillColor(INK)
    c.drawString(nx, H - 15.8 * mm, NAME)
    tracked(c, nx, H - 21.4 * mm, ROLE.upper(), 'LatoBd', 8.0, RUST, 1.2)
    c.setFont('LatoR', 8.5)
    c.setFillColor(MUTE)
    c.drawString(nx, H - 26.2 * mm, ROLE2)

    c.setFont('LatoR', 8.2)
    c.setFillColor(BODY)
    c.drawRightString(M + CW, H - 15.8 * mm, '  ·  '.join(CONTACT[:1]))
    c.drawRightString(M + CW, H - 26.2 * mm, 'Driving licence')
    c.drawRightString(M + CW, H - 30.8 * mm, '  ·  '.join(CONTACT[1:3]))

    c.setFillColor(RUST)
    c.rect(0, H - BH - 1.0 * mm, W, 1.0 * mm, stroke=0, fill=1)

    y = H - BH - 7.0 * mm
    y = body_text(c, M, y, CW, SUMMARY, size=8.4, lead=3.9 * mm, after=0.0 * mm)

    y = sect(c, M, y, 'EXPERIENCE', CW, before=2.4 * mm)
    for i, job in enumerate(EXPERIENCE):
        if i:
            y -= 1.4 * mm
        y = role_head(c, M, y, CW, job, role=10.1, after_date=3.4 * mm, after_role=3.3 * mm,
                      after_org=2.9 * mm)
        y = bullet_list(c, M, y, CW, job['bullets'], size=7.9, lead=3.45 * mm, gap=0.2 * mm)

    y = sect(c, M, y, 'TRAINING', CW, before=2.0 * mm)
    for title, where, when in TRAINING:
        c.setFont('LatoR', 9.6)
        c.setFillColor(INK)
        c.drawString(M, y, title)
        label_r(c, M + CW, y, when, RUST, 7.6, 1.0)
        y -= 4.0 * mm
        c.setFont('LatoR', 8.4)
        c.setFillColor(MUTE)
        c.drawString(M, y, where)
        y -= 4.2 * mm

    y = sect(c, M, y, 'CORE SKILLS', CW, before=1.4 * mm)
    y = skills_two_col(c, M, y, CW, size=8.3, lead=3.8 * mm)

    y = sect(c, M, y, 'EDUCATION', CW, before=1.7 * mm)
    c.setFont('LatoR', 9.6)
    c.setFillColor(INK)
    c.drawString(M, y, "%s — %s" % (EDU[0], EDU[3]))
    y -= 4.2 * mm
    c.setFont('LatoR', 8.6)
    c.setFillColor(MUTE)
    c.drawString(M, y, '%s, %s' % (EDU[1], EDU[2]))
    y -= 4.0 * mm

    y = sect(c, M, y, 'LANGUAGES  ·  DEVICES', CW, before=1.5 * mm)
    c.setFont('LatoR', 8.8)
    c.setFillColor(BODY)
    c.drawString(M, y, LANG_LINE)
    y -= 3.7 * mm
    c.setFont('LatoR', 7.4)
    c.drawString(M, y, DEVICES_LINE)
    c.setFont('LatoR', 8.8)
    y -= 3.7 * mm
    c.drawString(M, y, REG_LINE)
    y -= 3.7 * mm
    c.drawString(M, y, MIL_LINE)
    finish(c, y, path, 'D4')


# =====================================================================
#  D5 — ink header, ringed portrait, dates in a left gutter
# =====================================================================
def build_D5(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — CV (D5, ink header + date gutter)')
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    BH = 54 * mm
    c.setFillColor(INK)
    c.rect(0, H - BH, W, BH, stroke=0, fill=1)
    c.setFillColor(RUST)
    c.rect(0, H - BH - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)

    ph_w, ph_h = 30.0 * mm, 36.0 * mm
    photo_img(c, M + 2 * mm, H - (BH - ph_h) / 2.0, ph_w, ph_h,
              radius=1.8 * mm, ring=(255, 255, 255, 255), ring_w=1.4,
              shadow=(0, 4, 8, (0, 0, 0, 130)))

    nx = M + 2 * mm + ph_w + 9 * mm
    c.setFont('LatoBk', 26)
    c.setFillColor(PAPER)
    c.drawString(nx, H - 20.5 * mm, NAME)
    tracked(c, nx, H - 26.6 * mm, ROLE.upper(), 'LatoBd', 8.1, HexColor('#E09578'), 1.2)
    c.setFont('LatoR', 8.6)
    c.setFillColor(Color(1, 1, 1, alpha=0.72))
    c.drawString(nx, H - 31.8 * mm, ROLE2)

    c.setFont('LatoR', 8.2)
    c.setFillColor(Color(1, 1, 1, alpha=0.82))
    c.drawString(nx, H - 36.6 * mm, LOC_LINE)
    c.drawString(nx, H - 41.4 * mm, CONTACT[1] + '  ·  ' + CONTACT[2] + '  ·  ' + LICENCE)
    c.setFont('LatoR', 8.2)
    c.setFillColor(Color(1, 1, 1, alpha=0.58))
    c.drawRightString(M + CW, H - 31.4 * mm, 'Arabic — Excellent  ·  English — Excellent')

    # ---- body with a date gutter
    GUT = 27 * mm
    x = M + GUT + 6 * mm
    wid = M + CW - x
    gutter_x = M + GUT - 3 * mm

    y = H - BH - 8.5 * mm
    y = body_text(c, M, y, CW, SUMMARY, size=8.3, lead=3.8 * mm, after=0.0 * mm)

    y = sect(c, M, y, 'EXPERIENCE', CW, before=2.2 * mm)
    for i, job in enumerate(EXPERIENCE):
        if i:
            y -= 0.8 * mm
        start = y
        dates = '\n'.join(job['date'].split('  ·  '))
        for k, chunk in enumerate(dates.split('\n')):
            tracked(c, M, y - k * 3.4 * mm, chunk.upper(), 'LatoBd', 7.5, RUST, 1.0)
        c.setFont('LatoBd', 11.2)
        c.setFillColor(INK)
        c.drawString(x, y, job['role'])
        y -= 3.6 * mm
        c.setFont('LatoR', 8.9)
        c.setFillColor(BODY)
        c.drawString(x, y, job['org'])
        if job['place']:
            c.setFont('LatoR', 8.3)
            c.setFillColor(MUTE)
            c.drawRightString(x + wid, y, job['place'])
        y -= 3.6 * mm
        y = bullet_list(c, x, y, wid, job['bullets'], size=7.9, lead=3.45 * mm, gap=0.2 * mm)
        c.setStrokeColor(HAIR)
        c.setLineWidth(0.6)
        c.line(gutter_x, start + 1.8 * mm, gutter_x, y + 1.4 * mm)

    y = sect(c, M, y, 'TRAINING', CW, before=2.0 * mm)
    for title, where, when in TRAINING:
        tracked(c, M, y, when.upper(), 'LatoBd', 7.5, RUST, 1.0)
        c.setFont('LatoR', 9.2)
        c.setFillColor(INK)
        c.drawString(x, y, title)
        c.setFont('LatoR', 8.3)
        c.setFillColor(MUTE)
        c.drawRightString(x + wid, y, where)
        y -= 5.0 * mm

    y = sect(c, M, y, 'CORE SKILLS', CW, before=1.6 * mm)
    y = skills_two_col(c, M, y, CW, size=8.2, lead=3.7 * mm)

    y = sect(c, M, y, 'EDUCATION', CW, before=1.5 * mm)
    tracked(c, M, y, EDU[3], 'LatoBd', 7.5, RUST, 1.0)
    c.setFont('LatoR', 9.3)
    c.setFillColor(INK)
    c.drawString(x, y, "%s — %s, %s" % (EDU[0], EDU[1], EDU[2]))
    y -= 3.8 * mm

    y = sect(c, M, y, 'REGISTRATION', CW, before=1.8 * mm)
    c.setFont('LatoR', 8.5)
    c.setFillColor(BODY)
    c.drawString(M, y, 'Egyptian Engineers Syndicate  ·  Saudi Council of Engineers — while in Riyadh')
    y -= 3.8 * mm
    c.drawString(M, y, MIL_LINE)
    y -= 3.8 * mm

    y = sect(c, M, y, 'DEVICES WORKED ON', CW, before=1.8 * mm)
    c.setFont('LatoR', 8.4)
    c.setFillColor(BODY)
    c.drawString(M, y, DEVICES_LINE)
    finish(c, y, path, 'D5')


BUILDERS = [('D1', build_D1), ('D2', build_D2), ('D3', build_D3), ('D4', build_D4), ('D5', build_D5)]

if __name__ == '__main__':
    for tag, fn in BUILDERS:
        fn(os.path.join(BASE, 'Ahmed_Lashin_CV_%s.pdf' % tag))
