"""Build the revised operation manual DOCX from the approved draft text."""
from pathlib import Path
import re

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BUILD = Path(__file__).resolve().parent          # .../V1.0/build/manual
ROOT = BUILD.parents[1]                          # .../V1.0
SRC = BUILD / "manual_content.md"
FIGURES = ROOT / "internal/simulation-figures"
OUT = ROOT / "deliverables"
OUT.mkdir(parents=True, exist_ok=True)
TITLE = "机器人安全导航强化学习训练平台 V1.0"

doc = Document()
doc.core_properties.title = TITLE + " 操作手册"
doc.core_properties.subject = "Go2 可达规避安全导航训练与评测"
doc.core_properties.author = ""
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = section.right_margin = Cm(2.55)
section.top_margin = Cm(2.25)
section.bottom_margin = Cm(2.0)
section.header_distance = Cm(1.1)
section.footer_distance = Cm(0.95)


def font(style, size, bold=False, east="宋体", latin="Calibri"):
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor.from_string("000000")
    style.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east)


def spacing(style, line, before=0, after=0):
    pf = style.paragraph_format
    pf.line_spacing = Pt(line)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)


normal = doc.styles["Normal"]
font(normal, 11.5)
spacing(normal, 17.5, 0, 6)
normal.paragraph_format.first_line_indent = Cm(0.74)
for name, size, line, before, after in [
    ("Title", 18, 26, 0, 10), ("Subtitle", 12, 17, 0, 8),
    ("Heading 1", 15, 24, 12, 8), ("Heading 2", 12.5, 20, 8, 4),
    ("Heading 3", 11.5, 18, 6, 3),
]:
    s = doc.styles[name]
    # Use SimSun for headings: this machine's Microsoft YaHei lacks the glyph
    # for 径 and Word falls back to the traditional form 徑 in the PDF.
    font(s, size, name != "Subtitle", "宋体")
    spacing(s, line, before, after)
    s.paragraph_format.first_line_indent = Cm(0)
    s.paragraph_format.keep_with_next = True
    props = s.element.get_or_add_pPr()
    for border in props.findall(qn("w:pBdr")):
        props.remove(border)
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "nil")
    border.append(bottom)
    props.append(border)

for name, size, line, latin, east in [
    ("TOC", 10.5, 13, "Calibri", "宋体"),
    ("FigureNote", 9.5, 13, "Calibri", "宋体"),
    ("TableText", 9.5, 13, "Calibri", "宋体"),
]:
    s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    s.base_style = normal
    font(s, size, latin=latin, east=east)
    spacing(s, line, 0, 4)
    s.paragraph_format.first_line_indent = Cm(0)

for name in ["Header", "Footer"]:
    # Align header/footer with the TOC/body fonts: SimSun for CJK, Calibri for Latin.
    font(doc.styles[name], 9, east="宋体")
    spacing(doc.styles[name], 13)
    doc.styles[name].paragraph_format.first_line_indent = Cm(0)

# Final safety net: force every style to the same CJK/Latin font pair as the TOC,
# so no style (including built-ins we did not touch) can render with a different face.
for _style in doc.styles:
    try:
        _rPr = _style.element.get_or_add_rPr()
        _rf = _rPr.find(qn("w:rFonts"))
        if _rf is None:
            _rf = OxmlElement("w:rFonts")
            _rPr.insert(0, _rf)
        for _attr in ("w:eastAsia", "w:ascii", "w:hAnsi", "w:cs"):
            _rf.set(qn(_attr), "宋体" if _attr == "w:eastAsia" else "Calibri")
    except Exception:
        pass

# Header: software name + version on the left, page number fixed at top right.
# A borderless two-cell table is used because Word collapses tab stops on header
# conversion to PDF.
header_part = section.header
first_para = header_part.paragraphs[0]
first_para.text = ""
htbl = header_part.add_table(rows=1, cols=2, width=Cm(15.9))
htbl.autofit = False
left_cell, right_cell = htbl.cell(0, 0), htbl.cell(0, 1)
left_cell.width, right_cell.width = Cm(12.4), Cm(3.5)
lp = left_cell.paragraphs[0]
lp.style = doc.styles["Header"]
lp.paragraph_format.first_line_indent = Cm(0)
lp.add_run(TITLE)
rp = right_cell.paragraphs[0]
rp.style = doc.styles["Header"]
rp.paragraph_format.first_line_indent = Cm(0)
rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
rp.add_run("第 ")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
rp._p.append(field)
rp.add_run(" 页")
# Remove the empty leading header paragraph so the table sits at the top margin.
first_para._element.getparent().remove(first_para._element)
for row in htbl.rows:
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:val"), "nil")
            borders.append(el)
        tcPr.append(borders)
# No copyright owner in footer: official rules do not require it.
footer = section.footer.paragraphs[0]
footer.text = ""


# Only the one mathematical formula in this manual uses LaTeX-style markers.
# Configuration field names (g_target, g_distance_scale, go2_high_level, ...) and
# filenames must be left untouched, so matching is restricted to that exact line.
MATH_LINE = "Q_t = max( h_t , min( g_t , γ V_{t+1} ) )"
_MATH_RE = re.compile(r"(V_\{t\+1\}|Q_t|h_t|g_t)")


def _add_math_runs(p, text):
    pos = 0
    for m in _MATH_RE.finditer(text):
        if m.start() > pos:
            p.add_run(text[pos:m.start()])
        tok = m.group()
        if tok.startswith("V_"):
            p.add_run("V")
            sub = p.add_run("t+1")
        else:
            p.add_run(tok[0])
            sub = p.add_run(tok[2])
        sub.font.subscript = True
        pos = m.end()
    if pos < len(text):
        p.add_run(text[pos:])


def add_body(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74)
    if text.strip() == MATH_LINE:
        _add_math_runs(p, text.strip())
    else:
        p.add_run(text)


def add_bullet(text):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0.9)


def add_table(rows):
    if not rows:
        return
    widths = [Cm(2.2), Cm(4.6), Cm(3.6), Cm(5.4)] if len(rows[0]) == 4 else [Cm(4.0), Cm(3.0), Cm(8.8)]
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.autofit = False
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            c = t.cell(i, j)
            c.width = widths[j] if j < len(widths) else Cm(3.0)
            para = c.paragraphs[0]
            para.style = doc.styles["TableText"]
            para.add_run(cell)
            if i == 0:
                for run in para.runs:
                    run.bold = True


def add_figure(marker):
    m = re.search(r"文件 ([^\[\]]+\.png)", marker)
    if not m:
        return
    path = FIGURES / m.group(1)
    if not path.is_file():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    # Console screenshots are wide; keep them a bit narrower so each fits
    # alongside its caption on the operation-flow page (no text-only short page).
    # Console screenshots fit beside the flow text when slightly narrower;
    # other figures keep full width for legibility.
    width = Cm(11.0) if path.name.startswith("console-") else Cm(13.5)
    p.add_run().add_picture(str(path), width=width)


lines = SRC.read_text(encoding="utf-8").splitlines()
i = 0
pending_table = []
while i < len(lines):
    raw = lines[i]
    line = raw.strip()
    i += 1
    if not line:
        if pending_table:
            add_table(pending_table)
            pending_table = []
        continue
    if line.startswith("|"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        pending_table.append(cells)
        continue
    else:
        if pending_table:
            add_table(pending_table)
            pending_table = []
    if line.startswith("[图"):
        add_figure(line)
        continue
    if line.startswith("# 目录"):
        t = doc.add_paragraph("操作手册", "Title")
        t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        t.paragraph_format.space_after = Pt(2)
        p = doc.add_paragraph("目录", "Heading 1")
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        continue
    if line.startswith("# 第"):
        chapter = doc.add_paragraph(line[2:], "Heading 1")
        if line.startswith("# 第1章"):
            chapter.paragraph_format.page_break_before = True
        continue
    if line.startswith("## "):
        doc.add_paragraph(line[3:], "Heading 2")
        continue
    if line.startswith("### "):
        doc.add_paragraph(line[4:], "Heading 3")
        continue
    if line.startswith("- "):
        add_bullet(line[2:])
        continue
    if re.match(r"^第\d+章 |^\d+\.\d+ ", line):
        p = doc.add_paragraph(line, "TOC")
        p.paragraph_format.space_after = Pt(0)
        if re.match(r"^第\d+章 ", line):
            p.paragraph_format.space_before = Pt(6)
        continue
    if re.match(r"^表 \d+-\d+", line):
        p = doc.add_paragraph(line, "FigureNote")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        continue
    add_body(line)

if pending_table:
    add_table(pending_table)

out_docx = OUT / "操作手册.docx"
doc.save(out_docx)
print("saved", out_docx, "paragraphs", len(doc.paragraphs), "tables", len(doc.tables))
