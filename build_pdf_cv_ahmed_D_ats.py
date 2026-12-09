"""
Design D as a clean single-column ATS PDF (export of the Word file's layout).

One flat column, real text, standard section names, no tables and no images that
carry information — the same content as Ahmed_Lashin_CV_D_ATS.docx.

Output: Ahmed_Lashin_CV_D_ATS.pdf  (A4, one page)
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import build_docx_cv_ahmed as C

BASE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(BASE, 'assets', 'fonts')
pdfmetrics.registerFont(TTFont('R', os.path.join(F, 'Lato-400.ttf')))
pdfmetrics.registerFont(TTFont('B', os.path.join(F, 'Lato-700.ttf')))

W, H = A4
INK = HexColor('#15202B')
BODY = HexColor('#44515C')
RUST = HexColor('#A9502F')
MUTE = HexColor('#8B97A1')
RULE = HexColor('#C9CFD4')
HAIR = HexColor('#E2E6E9')

ML = 15 * mm
MR = 15 * mm
MT = 13 * mm
CW = W - ML - MR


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


def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Ahmed Lashin — Technical Support Biomedical Engineer — CV')
    c.setAuthor('Ahmed Lashin')
    c.setSubject('Curriculum Vitae')
    c.setFillColorRGB(1, 1, 1)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    y = H - MT

    def label(text, gap_before=4.4 * mm):
        nonlocal y
        y -= gap_before
        c.setFont('B', 8)
        c.setFillColor(RUST)
        c.drawString(ML, y, text)
        c.setStrokeColor(HAIR)
        c.setLineWidth(0.5)
        c.line(ML, y - 1.8 * mm, ML + CW, y - 1.8 * mm)
        y -= 4.8 * mm

    def line(text, font='R', size=9.2, color=BODY, lead=4.35 * mm, after=0.0):
        nonlocal y
        for ln in wrap(text, font, size, CW):
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawString(ML, y, ln)
            y -= lead
        y -= after

    # ---------- header ----------
    c.setFont('B', 22)
    c.setFillColor(INK)
    c.drawString(ML, y - 7.4 * mm, C.NAME)
    y -= 13.2 * mm

    c.saveState()
    t = c.beginText(ML, y)
    t.setFont('B', 8.6)
    t.setCharSpace(1.0)
    t.setFillColor(RUST)
    t.textOut(C.ROLE)
    c.drawText(t)
    c.restoreState()
    y -= 5.4 * mm

    c.setFont('R', 8.8)
    c.setFillColor(MUTE)
    c.drawString(ML, y, C.ROLE2)
    y -= 5.0 * mm

    c.setFont('R', 8.0)
    c.setFillColor(BODY)
    c.drawString(ML, y, C.CONTACT + '  ·  Driving licence')
    y -= 5.2 * mm
    c.setStrokeColor(RULE)
    c.setLineWidth(0.8)
    c.line(ML, y, ML + CW, y)
    y -= 3.0 * mm

    # ---------- summary ----------
    line(C.SUMMARY, size=7.9, lead=3.5 * mm, after=0.2 * mm)

    # ---------- experience ----------
    label('EXPERIENCE', gap_before=1.5 * mm)
    for i, (date, role, org, place, bullets) in enumerate(C.EXPERIENCE):
        if i:
            y -= 1.2 * mm

        c.saveState()
        t = c.beginText(ML, y)
        t.setFont('B', 8)
        t.setCharSpace(0.7)
        t.setFillColor(RUST)
        t.textOut(date)
        c.drawText(t)
        c.restoreState()
        y -= 3.4 * mm

        c.setFont('B', 9.8)
        c.setFillColor(INK)
        c.drawString(ML, y, role)
        y -= 3.2 * mm

        c.setFont('R', 9.0)
        c.setFillColor(BODY)
        c.drawString(ML, y, org)
        c.setFont('R', 8.3)
        c.setFillColor(MUTE)
        c.drawRightString(ML + CW, y, place)
        y -= 3.8 * mm

        for b in bullets:
            lines = wrap(b, 'R', 7.9, CW - 3.7 * mm)
            c.setFont('R', 7.9)
            c.setFillColor(BODY)
            c.drawString(ML, y, '•')
            for k, ln in enumerate(lines):
                c.drawString(ML + 3.7 * mm, y - k * 3.45 * mm, ln)
            y -= len(lines) * 3.45 * mm + 0.3 * mm

    # ---------- training ----------
    label('TRAINING', gap_before=1.6 * mm)
    for date, title, where in C.TRAINING:
        c.setFont('R', 10.0)
        c.setFillColor(INK)
        c.drawString(ML, y, title)
        c.setFont('B', 8)
        c.setFillColor(RUST)
        c.drawRightString(ML + CW, y, date)
        y -= 3.9 * mm
        c.setFont('R', 8.4)
        c.setFillColor(MUTE)
        c.drawString(ML, y, where)
        y -= 4.3 * mm

    # ---------- skills, two per row ----------
    label('CORE SKILLS', gap_before=1.5 * mm)
    half = (len(C.SKILLS) + 1) // 2
    colw = CW / 2.0
    ssz = 9.4
    widest = max(pdfmetrics.stringWidth(sk, 'R', ssz) for sk in C.SKILLS)
    if widest > colw - 6 * mm:
        ssz = ssz * (colw - 6 * mm) / widest
    for row in range(half):
        c.setFont('R', ssz)
        c.setFillColor(BODY)
        c.drawString(ML, y, '•  ' + C.SKILLS[row])
        if row + half < len(C.SKILLS):
            c.drawString(ML + colw, y, '•  ' + C.SKILLS[row + half])
        y -= 3.9 * mm

    # ---------- education / languages / interests ----------
    for head, lines in (C.EDU, C.LANGS, C.DEVICES, C.REGISTRATION, C.MILITARY):
        label(head, gap_before=1.2 * mm)
        for k, ln in enumerate(lines):
            c.setFont('R', 9.4 if k == 0 else 8.8)
            c.setFillColor(BODY if k == 0 else MUTE)
            c.drawString(ML, y, ln)
            y -= 2.6 * mm

    # ---------- footer ----------
    y -= 2.2 * mm
    c.setFont('R', 8)
    c.setFillColor(MUTE)
    c.drawString(ML, y, 'Ahmed Lashin  ·  Curriculum Vitae  ·  References available on request')

    print('D-ATS content ends at %.1f mm from the top' % (H - y) if False else
          'D-ATS content ends %.1f mm from top (page 297)' % ((H - y) / mm))
    c.showPage()
    c.save()


if __name__ == '__main__':
    out = os.path.join(BASE, 'Ahmed_Lashin_CV_D_ATS.pdf')
    build(out)
    print('built', out)
