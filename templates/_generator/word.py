"""Render named filing content as editable Word paragraphs and tables."""
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as Vertical
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt

from .locations import runs


def new_document(title):
    document = Document()
    document.core_properties.title = title
    document.core_properties.author = ""
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin, section.right_margin = Pt(68), Pt(47)
    section.top_margin, section.bottom_margin = Pt(45), Pt(39)
    section.header_distance = Pt(18)
    normal = document.styles["Normal"]
    normal.font.name, normal.font.size = "Arial", Pt(11)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = Pt(15)
    normal.paragraph_format.widow_control = False
    header = section.header.paragraphs[0]
    header.alignment = Align.RIGHT
    counter = OxmlElement("w:fldSimple")
    counter.set(qn("w:instr"), " PAGE ")
    number = header.add_run("1")
    number.bold, number.font.size = True, Pt(14)
    counter.append(number._r)
    header._p.append(counter)
    return document


def write_word(path, title, pages, questions):
    document = new_document(title)

    def para(value="", size=11, align=Align.LEFT, gap=0, lead=None, *,
             underline=False, bold=True, cell=None):
        par = document.add_paragraph() if cell is None else cell.paragraphs[0]
        par.alignment = align
        par.paragraph_format.space_before = Pt(gap)
        par.paragraph_format.line_spacing = Pt(lead or size + 4)
        for script, part in runs(value) if value else [(None, "")]:
            run = par.add_run(part)
            run.bold, run.underline, run.font.size = bold, underline, Pt(size)
            if script:
                run.font.name = f"Noto Sans {script}"
                run.font.cs_bold = bold
                props = run._r.get_or_add_rPr()
                props.rFonts.set(qn("w:cs"), run.font.name)
                cs_size = OxmlElement("w:szCs")
                cs_size.set(qn("w:val"), str(int(size * 2)))
                props.append(cs_size)
        return par

    def space(height):
        return para(size=1, lead=height)

    def table(widths, heights, grid=False):
        t = document.add_table(rows=len(heights), cols=len(widths))
        t.autofit = False
        if grid:
            t.style = "Table Grid"
        for column, width in zip(t.columns, widths):
            column.width = Pt(width)
            for cell in column.cells:
                cell.width = Pt(width)
                cell.vertical_alignment = Vertical.CENTER
        for row, height in zip(t.rows, heights):
            row.height = Pt(height)
        return t

    def area(height):
        cell = table([480], [height]).cell(0, 0)
        cell.vertical_alignment = Vertical.TOP
        para(cell=cell, bold=False)

    def block(key, separator=" "):
        return separator.join(content.pop(key))

    def date_lines():
        return block("place") + "\n" + block("Date")

    def sign(gap, place):
        para(block("signature", "\n"), 11, Align.RIGHT, gap, 16)
        para(date_lines(), gap=place, lead=16)

    def heading(party_gap):
        para(block("court", "\n"), 13, Align.CENTER, lead=19)
        para(block("Complaint number"), 14, Align.CENTER, 18, 19)
        if party_gap:
            para(block("complainant") + "  ", 14, gap=party_gap)
            para(block("versus"), 14, Align.CENTER, 5)
            para(block("opponent") + "  ", 14)

    def labels(widths):
        cells = table(widths, [27]).rows[0].cells
        for cell, label in zip(cells, content.pop("columns"), strict=True):
            para(label, 13, Align.CENTER, cell=cell)

    def index():
        para(block("title"), 18, Align.CENTER, 22, underline=True)
        space(37)
        widths = [64, 346, 70]
        labels(widths)
        space(10)
        t = table(widths, [43, 25, 19, 22, 28, 31, 31], True)
        for i, row in enumerate(t.rows):
            para(f"{i+1}.", bold=False, cell=row.cells[0])
            para(block(f"entry_{i}", "\n"), cell=row.cells[1])
        sign(34, 25)

    def proforma():
        para(block("title"), 12, Align.CENTER, underline=True)
        space(6)
        t = table([288, 192], [39, 36, 18, 40, 18, 18, 18, 131, 82, 60, 51, 96, 80], True)
        para(block("Complaint number"), 14, Align.CENTER, cell=t.cell(0, 0).merge(t.cell(0, 1)))
        para(block("contact_heading"), cell=t.cell(1, 0))
        for i, label in zip(range(2, 7), content.pop("contacts"), strict=True):
            para(label, cell=t.cell(i, 0))
            para(cell=t.cell(i, 1), bold=False)
        para(block("consideration"), cell=t.cell(7, 0))
        currency, page_label, paragraph = content.pop("amount_fields")
        para(f"{block('amount_heading')}\n\n{currency} _______________\n\n"
             f"{page_label} _______\n{paragraph} _______", cell=t.cell(7, 1))
        prompts = [block("category", "\n"), block("project", "\n\n"), block("housing_relief"),
                   block("sections", "\n"), block("pending")]
        for i, value in enumerate(prompts, 8):
            para(value, cell=t.cell(i, 0))
        para("\n\n______________", bold=False, cell=t.cell(9, 1))

    def continuation():
        t = table([282, 198], [19, 70, 39, 66, 81, 48, 48, 64, 51], True)
        for i, question in enumerate(questions, 1):
            para(block(question), cell=t.cell(i, 0))
        para(block("title"), 12, Align.CENTER, 20, underline=True)
        para(" ".join(block("verification").split()), 11.5, Align.JUSTIFY, 17, 19)
        para(block("signature", "\n"), 11, Align.RIGHT, 28, 16)

    def listing(widths, gap, spacing):
        para(block("title"), 16, Align.CENTER, gap, underline=True)
        space(spacing)
        labels(widths)
        space(2)
        for i, row in enumerate(table(widths, [25]*5).rows, 1):
            para(f"{i}.", 11, Align.CENTER, bold=False, cell=row.cells[0])
            for cell in row.cells[1:]:
                border = OxmlElement("w:tcBorders")
                line = OxmlElement("w:bottom")
                line.set(qn("w:val"), "dotted")
                line.set(qn("w:sz"), "6")
                border.append(line)
                cell._tc.get_or_add_tcPr().append(border)
        sign(53, 30)

    def parties(gap, complainant_height, opponent_height):
        para(block("complainant"), 12, gap=gap)
        area(complainant_height)
        para(block("versus"), 12)
        para(block("opponent"), 12, underline=True)
        area(opponent_height)

    def memo():
        para(block("title"), 14, Align.CENTER, 40)
        parties(35, 112, 128)
        sign(23, 38)

    def complaint():
        parties(10, 74, 85)
        para(block("title", "\n"), 12, Align.CENTER, 4, underline=True)
        para(block("salutation"), 12)
        for key, height in (("introduction", 63), ("facts", 142), ("jurisdiction", 69)):
            para(block(key), 12)
            area(height)

    def relief():
        para(block("relief"), 12)
        area(160)
        para(block("prayer"), 12)
        area(30)
        para(" ".join(block("prayer_text").split()), 11.5, lead=17)
        area(38)
        para(block("complainant_signature"), 11, Align.RIGHT, 18)
        para(block("advocate"), gap=11)
        para(date_lines(), gap=33)
        para(block("title"), 12, Align.CENTER, 37, underline=True)
        para(block("verification"), 11.5, Align.JUSTIFY, 18, 23)
        para(block("verified_on"), 11.5, gap=9)
        para(block("verification_signature"), 11, Align.RIGHT, 40)

    def affidavit():
        para(block("title"), 15, Align.CENTER, 32, underline=True)
        para(block("deponent_intro") + " " + block("Deponent") + "\n" + block("oath"),
             12, gap=34, lead=17)
        for i, key in enumerate(("competence", "paragraphs", "annexures"), 1):
            par = para(f"{i}.  " + " ".join(block(key).split()), 12, Align.JUSTIFY, 25, 18)
            par.paragraph_format.left_indent = Pt(18)
            par.paragraph_format.first_line_indent = Pt(-18)
        para(block("identified"), 12, gap=36)
        para(block("advocate"), 12, gap=28)
        space(29)
        t = table([264, 216], [37])
        para(date_lines(), cell=t.cell(0, 0))
        para(block("signature"), cell=t.cell(0, 1))

    # Top spacing, party gap (None: no court heading; 0: heading only), body.
    layouts = [
        (63, 55, index),
        (20, None, proforma),
        (25, None, continuation),
        (39, 49, lambda: listing([75, 105, 300], 17, 33)),
        (0, 0, memo),
        (0, 0, complaint),
        (23, None, relief),
        (24, 39, affidavit),
        (6, 37, lambda: listing([75, 330, 75], 29, 13)),
    ]
    for n, (offset, party_gap, layout) in enumerate(layouts, 1):
        content = pages[n].copy()
        first = len(document.paragraphs)
        if offset:
            space(offset)
        if party_gap is not None:
            heading(party_gap)
        layout()
        document.paragraphs[first].paragraph_format.page_break_before = n > 1
        if content:
            raise ValueError(f"Unplaced Word blocks on page {n}: {list(content)}")
    document.save(path)
