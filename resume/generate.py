"""Generate the public résumé PDF and editable DOCX from resume.json."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate

ROOT = Path(__file__).resolve().parent
SOURCE = json.loads((ROOT / 'resume.json').read_text(encoding='utf-8'))
OUTPUT = ROOT.parent / 'public' / 'JC_Santos_Resume'
INK = '#182535'

# Page two starts with the project work so each role stays together.
def sections():
    yield 'name', SOURCE['name']
    yield 'headline', SOURCE['headline']
    yield 'body', SOURCE['contact']
    yield 'section', 'Professional Summary'
    yield 'body', SOURCE['summary']
    yield 'section', 'Technical Skills'
    for label, description in SOURCE['skills']:
        yield 'skill', (label, description)
    yield 'section', 'Professional Experience'
    for index, role in enumerate(SOURCE['roles']):
        if index == 2:
            yield 'break', ''
            yield 'section', 'Professional Experience (continued)'
        yield 'role', role
    yield 'section', 'Selected Project'
    yield 'body', SOURCE['project']
    yield 'section', 'Education & Certifications'
    for line in SOURCE['education']:
        yield 'body', line


STYLE = {
    'name': (22, 26, 3, True),
    'headline': (11, 14, 4, True),
    'section': (12, 15, 5, True),
    'role': (10.5, 14, 5, True),
    'body': (10.5, 15, 5, False),
    'skill': (10.5, 15, 5, False),
    'bullet': (10.5, 15, 4, False),
}


def write_pdf():
    styles = {}
    for key, (size, leading, after, bold) in STYLE.items():
        styles[key] = ParagraphStyle(
            key, fontName='Helvetica-Bold' if bold else 'Helvetica',
            fontSize=size, leading=leading, spaceAfter=after,
            spaceBefore=9 if key == 'section' else 0,
            textColor=colors.HexColor(INK),
            leftIndent=9 if key == 'bullet' else 0,
        )
    content = []
    for kind, value in sections():
        if kind == 'break':
            content.append(PageBreak())
        elif kind == 'role':
            paragraphs = [Paragraph(escape(value['heading']), styles[kind])]
            paragraphs.extend(Paragraph(escape(bullet), styles['bullet'], bulletText='•') for bullet in value['bullets'])
            content.append(KeepTogether(paragraphs))
        elif kind == 'skill':
            label, description = value
            content.append(Paragraph(f'<b>{escape(label)}</b> — {escape(description)}', styles[kind]))
        else:
            content.append(Paragraph(escape(value), styles[kind]))
    SimpleDocTemplate(
        str(OUTPUT.with_suffix('.pdf')), pagesize=(612, 792), title=SOURCE['name'] + ' — Résumé',
        author=SOURCE['name'], leftMargin=42, rightMargin=42, topMargin=38, bottomMargin=38,
    ).build(content)


def write_docx():
    document = Document()
    page = document.sections[0]
    page.top_margin = page.bottom_margin = Inches(.53)
    page.left_margin = page.right_margin = Inches(.58)
    document.core_properties.title = SOURCE['name'] + ' — Résumé'
    document.core_properties.author = SOURCE['name']

    def paragraph(kind, text='', style=None, keep_next=False):
        size, leading, after, bold = STYLE[kind]
        item = document.add_paragraph(style=style)
        item.paragraph_format.line_spacing = Pt(leading)
        item.paragraph_format.space_before = Pt(9 if kind == 'section' else 0)
        item.paragraph_format.space_after = Pt(after)
        item.paragraph_format.keep_with_next = keep_next
        item.paragraph_format.keep_together = True
        run = item.add_run(text)
        run.bold = bold
        run.font.name = 'Arial'
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(INK[1:])
        return item, run

    for kind, value in sections():
        if kind == 'break':
            document.add_page_break()
        elif kind == 'section':
            paragraph(kind, value, 'Heading 1', keep_next=True)
        elif kind == 'role':
            paragraph(kind, value['heading'], keep_next=True)
            for index, bullet in enumerate(value['bullets']):
                paragraph('bullet', bullet, 'List Bullet', keep_next=index + 1 < len(value['bullets']))
        elif kind == 'skill':
            item, run = paragraph(kind, value[0])
            run.bold = True
            description = item.add_run(' — ' + value[1])
            description.font.name = 'Arial'
            description.font.size = Pt(STYLE[kind][0])
            description.font.color.rgb = RGBColor.from_string(INK[1:])
        else:
            paragraph(kind, value)
    document.save(OUTPUT.with_suffix('.docx'))


if __name__ == '__main__':
    write_pdf()
    write_docx()
