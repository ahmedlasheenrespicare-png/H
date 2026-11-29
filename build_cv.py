from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DARK = RGBColor(0x1A, 0x1A, 0x1A)
ACCENT = RGBColor(0x1F, 0x4E, 0x3D)   # deep agri green
GREY = RGBColor(0x55, 0x55, 0x55)

doc = Document()

# ---------- page setup ----------
sec = doc.sections[0]
sec.top_margin = Inches(0.5)
sec.bottom_margin = Inches(0.45)
sec.left_margin = Inches(0.62)
sec.right_margin = Inches(0.62)

# ---------- base style ----------
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10)
st.font.color.rgb = DARK
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
pf = st.paragraph_format
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.line_spacing = 1.0

def para(space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line
    p.alignment = align
    return p

def run(p, text, size=10, bold=False, italic=False, color=DARK, caps=False, spacing=None):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    if caps:
        r.font.all_caps = True
    if spacing:
        rPr = r._element.get_or_add_rPr()
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(spacing))
        rPr.append(sp)
    return r

def bottom_border(p, color='1F4E3D', size=6):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(size))
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), color)
    pbdr.append(bottom)
    pPr.append(pbdr)

def heading(text):
    p = para(space_before=9, space_after=3)
    run(p, text, size=10.5, bold=True, color=ACCENT, caps=True, spacing=24)
    bottom_border(p)

def bullet(text, bold_prefix=None, size=10):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.16)
    p.paragraph_format.first_line_indent = Inches(-0.16)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.0
    run(p, '•  ', size=size, color=ACCENT, bold=True)
    if bold_prefix:
        run(p, bold_prefix, size=size, bold=True)
    run(p, text, size=size)
    return p

# ---------- header ----------
p = para(space_after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
run(p, 'HAGAR MAHMOUD', size=21, bold=True, color=DARK, caps=True, spacing=40)

p = para(space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
run(p, 'Regulatory Affairs & Registration Specialist  |  Agricultural Pesticides & Fertilizers',
    size=10.5, bold=False, color=ACCENT)

p = para(space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
run(p, 'Giza, Egypt   ·   +20 101 993 1627   ·   eng.hagar4444@gmail.com',
    size=9.5, color=GREY)
p2 = para(space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
run(p2, 'linkedin.com/in/your-profile', size=9.5, color=GREY)
bottom_border(p2, size=12)

# ---------- summary ----------
heading('Professional Summary')
p = para(space_before=1, space_after=0, line=1.05)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
run(p, 'Agriculture graduate with 2+ years of hands-on experience in regulatory affairs and product '
       'registration for agricultural pesticides and fertilizers. Acts as an appointed representative of '
       'client companies before the Agricultural Pesticides Committee, and prepares, reviews and submits '
       'complete technical and administrative dossiers for imported and locally manufactured products. '
       'Known for accurate documentation, clear coordination with authorities, suppliers and clients, and '
       'keeping registrations on track from submission to approval.', size=10)

# ---------- competencies ----------
heading('Core Competencies')

def comp_line(label, items):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Inches(0.0)
    r = p.add_run(label + '   ')
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = ACCENT
    r2 = p.add_run(items)
    r2.font.size = Pt(10)
    r2.font.color.rgb = DARK

comp_line('Registration:', 'Pesticide Registration  ·  Fertilizer Registration  ·  Imported & Locally Manufactured Products')
comp_line('Dossiers & Submissions:', 'Dossier Preparation, Review & Submission  ·  Technical & Administrative Files')
comp_line('Regulatory Practice:', 'Committee Representation  ·  Regulatory Compliance  ·  Submissions Follow-up')
comp_line('Documentation & Tools:', 'Document Control & Records  ·  Registration Logs  ·  MS Excel  ·  MS Word')

# ---------- experience ----------
heading('Professional Experience')

p = para(space_before=2, space_after=0)
p.paragraph_format.tab_stops.add_tab_stop(Inches(7.02), WD_TAB_ALIGNMENT.RIGHT)
run(p, 'Regulatory Affairs & Registration Specialist', size=10.5, bold=True)
run(p, '\t2023 – Present', size=9.5, color=GREY)

p = para(space_after=3)
run(p, 'El Saad Office for Fertilizer & Pesticide Registration', size=10, italic=True, color=ACCENT)
run(p, ' — Registration consultancy representing agricultural companies before the Egyptian authorities',
    size=9.5, color=GREY)

bullet('Represent multiple client companies in all regulatory affairs and registration matters for '
       'agricultural pesticides and fertilizers.', bold_prefix='Client representation — ')
bullet('Act as the official representative of clients before the Agricultural Pesticides Committee, '
       'handling submissions, follow-ups, inquiries and regulatory alignment.', bold_prefix='Committee representation — ')
bullet('Prepare, review and submit complete technical and administrative registration dossiers in line '
       'with national regulatory requirements, and correct files before submission to avoid rejections.',
       bold_prefix='Dossier management — ')
bullet('Manage end-to-end registration procedures for imported and locally manufactured pesticide '
       'products, from file opening to final approval.', bold_prefix='End-to-end registration — ')
bullet('Coordinate with regulatory authorities, international and local suppliers, and clients to close '
       'out submission requirements and resolve outstanding technical inquiries.', bold_prefix='Stakeholder coordination — ')
bullet('Track the status of every ongoing registration and maintain accurate regulatory records, document '
       'control logs and renewal dates so no file lapses or expires.', bold_prefix='Records & follow-up — ')

# ---------- education ----------
heading('Education')
p = para(space_before=1, space_after=0)
p.paragraph_format.tab_stops.add_tab_stop(Inches(7.02), WD_TAB_ALIGNMENT.RIGHT)
run(p, 'Bachelor of Agriculture', size=10.5, bold=True)
run(p, '\tGraduated 2023', size=9.5, color=GREY)
p = para(space_after=2)
run(p, 'Faculty of Agriculture, Ain Shams University, Egypt', size=10, italic=True, color=ACCENT)

# ---------- languages ----------
heading('Languages')
p = para(space_before=1, space_after=0)
run(p, 'Arabic', size=10, bold=True); run(p, ' — Native        ', size=10)
run(p, 'English', size=10, bold=True); run(p, ' — Intermediate (professional working proficiency in regulatory correspondence and documentation)', size=10)

doc.save('/home/user/H/Hagar_Mahmoud_CV_Improved.docx')
print('ok')
