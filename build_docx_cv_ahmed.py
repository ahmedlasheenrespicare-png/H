"""
Editable Word version of Ahmed Lashin's CV, following design D (minimal).

Design D's language — ink text, rust section labels, a date line above every
role, thin rules — but written as one flat column with NO tables, NO text
boxes and NO images that carry information, so it stays friendly to applicant
tracking systems and is easy to edit.

Output: Ahmed_Lashin_CV_D_ATS.docx  (A4, one page)
"""
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))

INK = RGBColor(0x15, 0x20, 0x2B)
BODY = RGBColor(0x44, 0x51, 0x5C)
RUST = RGBColor(0xA9, 0x50, 0x2F)
MUTE = RGBColor(0x8B, 0x97, 0xA1)
RULE = 'C9CFD4'
HAIR = 'E2E6E9'

FONT = 'Calibri'

# ---------------- content ----------------
NAME = 'Ahmed Lashin'
ROLE = 'TECHNICAL SUPPORT BIOMEDICAL ENGINEER'
ROLE2 = 'Patient Support  ·  Device Education  ·  Technical Sales'
CONTACT = ('Egypt & Saudi Arabia  ·  Saudi iqama — transferable  ·  '
           '+20 107 033 0835  ·  +966 59 397 8698  ·  ahmedlasheenrespicare@gmail.com')

SUMMARY = ('Biomedical engineer with 10+ years in patient-facing medical device work — patient enrolment and education after cochlear implantation, case documentation through the warranty and repair cycle, and field coverage plus branch logistics across five branches. Trains new staff, patients and clinicians; now seeking patient support and medical device sales roles.')
EXPERIENCE = [
    ('2020 — 2024', 'Senior Engineer — Service & Repair',
     'Attieh Medico · MED-EL agency', 'Riyadh head office', [
         'Hand over MED-EL sound processors after cochlear implantation to hundreds of patients across five branches — coaching each one through the parts, how they assemble, and how to keep the device in use and in storage.',
         "Diagnose returned RONDO, RONDO 2, RONDO 3, SONNET, SONNET 2 and OPUS 2 processors, replace the failed part and settle warranty status per device — charged or covered per the manufacturer's record.",
         "Collect failed parts from all patients, file the manufacturer's service sheet for each, and keep loan devices and parts in stock so no patient goes without a working processor while repairs run (up to three months).",
         "Load the fitting/programming file onto new and repaired processors using MED-EL's MAESTRO fitting software.",
         "Trained five new engineers on the MED-EL processor range — fitting software, repair workflow and warranty handling.",
         "Ran branch logistics for the Riyadh head office and the Jeddah, Abha, Khobar and Buraidah branches — daily contact with all five to cover their needs, device and spare-part distribution, order taking, and demand forecasting from each branch's sales and implant surgery volumes.",
     ]),
    ('2015 — 2019', 'Technical Support Engineer',
     'Respicare · Resmed & Philips devices', 'Sheraton, Cairo', [
         "Installed and commissioned CPAP, BiPAP and home-care ventilation in patients' homes, hospital wards and intensive care, plus portable oxygen units — then trained patients, nurses and physicians on set-up and alarms, following each case until the device was in safe home use.",
         "Presented the company's sleep and critical-care ventilation range to doctors at in-service workshops and hospital visits.",
         'Supported stepping patients down from ICU to a standard room once stable, freeing critical-care beds; also covered the Alexandria branch for six months.',
     ]),
    ('2013 — 2015', 'Technical Support Engineer',
     'Egycare · Resmed agency', 'Nasr City, Cairo', [
         'Installed, set up and serviced respiratory-care equipment in homes and hospitals, including ICU installations.',
         'Ran preventive maintenance visits and reported every fault and product complaint to the manufacturer with the device record, keeping the installed fleet working in Cairo.',
     ]),
    ('2019 — 2020  ·  2024 — PRESENT', 'Freelance & Self-employment',
     'Own business', 'Egypt', [
         'Stream Master Store — built and now run the website of my own online store, selling digital products.',
         'Handle 450 orders a month — buying the stock, setting the prices, writing the listings and running customer support.',
         'Separately, after leaving Respicare, bought home oxygen concentrators and rented them to patients with chronic low blood oxygen — delivery, set-up and user training, with units serviced and faulty ones swapped.',
     ]),
]

TRAINING = [
    ('OCT 2023', 'MED-EL Technical Online Training', 'Remote'),
    ('JUNE 2022', 'MED-EL Technical Training', 'MED-EL Middle East · Dubai, UAE'),
    ('JAN 2021', 'CI Audiology Workshop', 'Mövenpick Hotel · Jeddah'),
]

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

EDU = ('EDUCATION', ["Bachelor's Degree — 2013",
                     'Systems & Bio-medical Engineering, Cairo University'])
LANGS = ('LANGUAGES', ['Arabic — Excellent   ·   English — Excellent'])
MILITARY = ('MILITARY SERVICE', ['Egyptian Armed Forces — one year of service, completed'])
REGISTRATION = ('REGISTRATION', ['Egyptian Engineers Syndicate — member   ·   '
                                 'Saudi Council of Engineers — member while in Riyadh'])
DEVICES = ('DEVICES WORKED ON', ['MED-EL (RONDO, RONDO 2, SONNET, OPUS 2)  ·  ResMed  ·  Philips  ·  CPAP, BiPAP, ICU ventilation  ·  oxygen concentrators'])


# ---------------- helpers ----------------
def set_font(run, size=10, bold=False, color=BODY, caps=False, spacing=None, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.all_caps = caps
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rfonts.set(qn(attr), FONT)
    if spacing:
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(int(spacing * 20)))
        rpr.append(sp)


def spacing_after(p, mm):
    p.paragraph_format.space_after = Mm(mm)
    p.paragraph_format.space_before = Mm(0)


def para(doc, before=0.0, after=0.0, align=None, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Mm(before)
    pf.space_after = Mm(after)
    pf.line_spacing = 1.0
    if align is not None:
        p.alignment = align
    if keep:
        pf.keep_with_next = True
    return p


def bottom_border(p, color=HAIR, size=6, space=2):
    ppr = p._p.get_or_add_pPr()
    borders = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(size))
    bottom.set(qn('w:space'), str(space))
    bottom.set(qn('w:color'), color)
    borders.append(bottom)
    ppr.append(borders)


def section_label(doc, text, before=4.0, after=1.3, top_rule=False):
    p = para(doc, before=before, after=after, keep=True)
    set_font(p.add_run(text), size=8, bold=True, color=RUST, spacing=0.9)
    bottom_border(p, color=RULE if top_rule else HAIR, size=6, space=3)
    return p


def add_tab_right(p, pos_mm):
    p.paragraph_format.tab_stops.add_tab_stop(Mm(pos_mm), WD_TAB_ALIGNMENT.RIGHT)


# =====================================================================
def build(path):
    doc = Document()

    # page: A4, 15 mm margins
    s = doc.sections[0]
    s.page_width = Mm(210)
    s.page_height = Mm(297)
    for attr in ('top_margin', 'bottom_margin'):
        setattr(s, attr, Mm(13))
    for attr in ('left_margin', 'right_margin'):
        setattr(s, attr, Mm(15))

    style = doc.styles['Normal']
    style.font.name = FONT
    style.font.size = Pt(10)
    style.paragraph_format.space_after = Mm(0)

    # ---------- header ----------
    p = para(doc, after=1.0)
    set_font(p.add_run(NAME), size=21, bold=True, color=INK)

    p = para(doc, after=0.8)
    set_font(p.add_run(ROLE), size=8.5, bold=True, color=RUST, spacing=1.3)

    p = para(doc, after=1.4)
    set_font(p.add_run(ROLE2), size=9, color=MUTE)

    p = para(doc, after=4.0)
    set_font(p.add_run(CONTACT), size=9, color=BODY)
    bottom_border(p, color=RULE, size=8, space=5)

    # ---------- summary ----------
    p = para(doc, before=2.0, after=0)
    set_font(p.add_run(SUMMARY), size=9.2, color=BODY)

    # ---------- experience ----------
    section_label(doc, 'EXPERIENCE', before=3.4)
    for i, (date, role, org, place, bullets) in enumerate(EXPERIENCE):
        if i:
            p = para(doc, before=2.2, after=0.5)
        else:
            p = para(doc, before=1.4, after=0.6)
        set_font(p.add_run(date), size=8, bold=True, color=RUST, spacing=0.8)

        p = para(doc, after=0.2, keep=True)
        set_font(p.add_run(role), size=11.2, bold=True, color=INK)

        p = para(doc, after=1.0, keep=True)
        add_tab_right(p, 180)
        set_font(p.add_run(org), size=9, color=BODY)
        if place:
            set_font(p.add_run('\t' + place), size=8.3, color=MUTE)

        for j, b in enumerate(bullets):
            p = para(doc, after=0.45)
            p.paragraph_format.left_indent = Mm(4.0)
            p.paragraph_format.first_line_indent = Mm(-4.0)
            set_font(p.add_run('•    ' + b), size=9.2, color=BODY)

    # ---------- training ----------
    section_label(doc, 'TRAINING', before=3.6)
    for date, title, where in TRAINING:
        p = para(doc, before=0.6, after=0.1, keep=True)
        add_tab_right(p, 180)
        set_font(p.add_run(title), size=9.8, color=INK)
        set_font(p.add_run('\t' + date), size=8, bold=True, color=RUST, spacing=0.8)
        p = para(doc, after=0.2, keep=True)
        set_font(p.add_run(where), size=8.4, color=MUTE)

    # ---------- skills: two per line via a tab stop, no table ----------
    section_label(doc, 'CORE SKILLS', before=3.6)
    half = (len(SKILLS) + 1) // 2
    for row in range(half):
        left = SKILLS[row]
        right = SKILLS[row + half] if row + half < len(SKILLS) else ''
        p = para(doc, after=0.5)
        p.paragraph_format.tab_stops.add_tab_stop(Mm(92), WD_TAB_ALIGNMENT.LEFT)
        set_font(p.add_run('•    ' + left), size=9.3, color=BODY)
        if right:
            set_font(p.add_run('\t' + '•    ' + right), size=9.3, color=BODY)

    # ---------- education / languages / interests ----------
    for head, lines in (EDU, LANGS, DEVICES, REGISTRATION, MILITARY):
        section_label(doc, head, before=3.4)
        for k, line in enumerate(lines):
            p = para(doc, after=0.6)
            set_font(p.add_run(line), size=9.5, color=BODY if k == 0 else MUTE)

    # ---------- footer line ----------
    p = para(doc, before=4.0, after=0)
    set_font(p.add_run('Ahmed Lashin  ·  Curriculum Vitae  ·  References available on request'),
             size=8, color=MUTE)

    doc.core_properties.title = 'Ahmed Lashin — Technical Support Biomedical Engineer — CV'
    doc.core_properties.author = 'Ahmed Lashin'
    doc.core_properties.subject = 'Curriculum Vitae'

    doc.save(path)
    print('saved', path)


if __name__ == '__main__':
    build(os.path.join(BASE, 'Ahmed_Lashin_CV_D_ATS.docx'))
