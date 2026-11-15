# -*- coding: utf-8 -*-
"""Sinh BaoCao_DoAn_CINEWAVE.docx – TOC den Heading 3, so trang La Ma/A Rap, so do UML."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "bao_cao_assets"
DIAG = ASSETS / "diagrams"
OUT = ROOT.parent / "BaoCao_DoAn_CINEWAVE.docx"

FIG_COUNTER = {"n": 0}
TBL_COUNTER = {"n": 0}
CHAPTER = {"n": 0}


# ---------- font / para ----------

def set_run_font(run, size=13, bold=False, italic=False, name="Times New Roman"):
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)


def fmt_p(p, *, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=Cm(1.27), before=Pt(0), after=Pt(6), ls=1.5):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = first
    pf.space_before = before
    pf.space_after = after
    pf.line_spacing = ls


def para(doc, text, *, size=13, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=Cm(1.27), after=Pt(6)):
    p = doc.add_paragraph()
    fmt_p(p, align=align, first=first, after=after)
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic)
    return p


def center(doc, text, **kw):
    return para(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0), **kw)


def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)


def setup_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.first_line_indent = Cm(1.27)

    for name, size in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13)]:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
        # outline level already set by style


def setup_page(section):
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(2)


def _set_page_num_type(section, *, start=None, fmt=None):
    sectPr = section._sectPr
    el = sectPr.find(qn("w:pgNumType"))
    if el is None:
        el = OxmlElement("w:pgNumType")
        sectPr.append(el)
    if start is not None:
        el.set(qn("w:start"), str(start))
    if fmt is not None:
        el.set(qn("w:fmt"), fmt)


def add_footer_page_number(section, *, show=True):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.clear()
    if not show:
        return
    run = p.add_run()
    set_run_font(run, size=11)
    for kind, extra in (("begin", None), ("instr", " PAGE "), ("end", None)):
        if kind == "instr":
            node = OxmlElement("w:instrText")
            node.set(qn("xml:space"), "preserve")
            node.text = extra
            run._r.append(node)
        else:
            node = OxmlElement("w:fldChar")
            node.set(qn("w:fldCharType"), kind)
            run._r.append(node)


def add_field(paragraph, instr: str):
    run = paragraph.add_run()
    set_run_font(run, size=13)
    r = run._r
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r.append(b)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r.append(it)
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r.append(s)
    # placeholder text until Word updates
    t = OxmlElement("w:t"); t.text = " " ; r.append(t)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r.append(e)


def insert_toc_field(doc, instr: str):
    """Chen TOC field co hyperlink; Word se do so trang khi Update Field (F9)."""
    p = doc.add_paragraph()
    fmt_p(p, align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0), after=Pt(0))
    # begin
    r = p.add_run()
    set_run_font(r, size=13)
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); b.set(qn("w:dirty"), "true")
    r._r.append(b)
    r2 = p.add_run()
    set_run_font(r2, size=13)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    r2._r.append(it)
    r3 = p.add_run()
    set_run_font(r3, size=13)
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    r3._r.append(sep)
    r4 = p.add_run("(Đang cập nhật mục lục… mở Word rồi bấm Ctrl+A → F9)")
    set_run_font(r4, size=12, italic=True)
    r5 = p.add_run()
    set_run_font(r5, size=13)
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    r5._r.append(end)
    return p


def insert_lof_with_pageref(doc, items: list[tuple[str, str]]):
    """Danh muc hinh/bang: ten + tab leader + PAGEREF (so trang hien sau F9), co hyperlink."""
    if not items:
        para(doc, "(Chưa có mục)", italic=True, first=Cm(0))
        return
    for bm, label in items:
        p = doc.add_paragraph()
        fmt_p(p, align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0), after=Pt(2), ls=1.3)
        pPr = p._p.get_or_add_pPr()
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        tab.set(qn("w:pos"), "9000")
        tabs.append(tab)
        pPr.append(tabs)
        # Hyperlink-like display text
        r = p.add_run(label)
        set_run_font(r, size=12)
        r2 = p.add_run("\t")
        set_run_font(r2, size=12)
        # PAGEREF field
        add_field(p, f" PAGEREF {bm} \\h ")


def h1_front(doc, title: str):
    """Heading 1 cho phần mở đầu (không đếm chương hình/bảng)."""
    p = doc.add_paragraph(title, style="Heading 1")
    for r in p.runs:
        set_run_font(r, size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    return p


def h1_chapter(doc, title: str, chapter_no: int | None = None):
    if chapter_no is None:
        CHAPTER["n"] += 1
    else:
        CHAPTER["n"] = chapter_no
    FIG_COUNTER["n"] = 0
    TBL_COUNTER["n"] = 0
    p = doc.add_paragraph(title.upper(), style="Heading 1")
    for r in p.runs:
        set_run_font(r, size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    return p


def h2(doc, text: str):
    p = doc.add_paragraph(text, style="Heading 2")
    for r in p.runs:
        set_run_font(r, size=14, bold=True)
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def h3(doc, text: str):
    p = doc.add_paragraph(text, style="Heading 3")
    for r in p.runs:
        set_run_font(r, size=13, bold=True)
    p.paragraph_format.first_line_indent = Cm(0)
    return p


CAPTION_FIGS: list[tuple[str, str]] = []
CAPTION_TBLS: list[tuple[str, str]] = []
LOF_ANCHORS: dict[str, object] = {}


def _add_bookmark(paragraph, name: str):
    rid = str(abs(hash(name)) % (10**8))
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), rid)
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), rid)
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def add_caption_figure(doc, title: str):
    FIG_COUNTER["n"] += 1
    ch, n = CHAPTER["n"], FIG_COUNTER["n"]
    label = f"Hình {ch}.{n}. {title}"
    bm = f"Fig_{ch}_{n}"
    CAPTION_FIGS.append((bm, label))
    p = doc.add_paragraph()
    fmt_p(p, align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0), before=Pt(3), after=Pt(10))
    r = p.add_run(label)
    set_run_font(r, size=11, italic=True)
    _add_bookmark(p, bm)
    return f"Hình {ch}.{n}"


def add_caption_table(doc, title: str):
    TBL_COUNTER["n"] += 1
    ch, n = CHAPTER["n"], TBL_COUNTER["n"]
    label = f"Bảng {ch}.{n}. {title}"
    bm = f"Tbl_{ch}_{n}"
    CAPTION_TBLS.append((bm, label))
    p = doc.add_paragraph()
    fmt_p(p, align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0), before=Pt(8), after=Pt(4))
    r = p.add_run(label)
    set_run_font(r, size=11, bold=True)
    _add_bookmark(p, bm)
    return f"Bảng {ch}.{n}"


def _fill_lof_paragraph(anchor_para, items: list[tuple[str, str]]):
    """Thay placeholder bằng danh mục: hyperlink tới bookmark + PAGEREF \\h (số trang + click được)."""
    parent = anchor_para._p.getparent()
    idx = parent.index(anchor_para._p)
    parent.remove(anchor_para._p)
    insert_at = idx
    if not items:
        np = OxmlElement("w:p")
        parent.insert(insert_at, np)
        return

    def _rpr(*, link_look: bool = False):
        """Style giống mục lục: Times New Roman 13pt, chữ đen (không xanh/gạch chân)."""
        rPr = OxmlElement("w:rPr")
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Times New Roman")
        rFonts.set(qn("w:hAnsi"), "Times New Roman")
        rFonts.set(qn("w:eastAsia"), "Times New Roman")
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "26")  # 13pt
        szCs = OxmlElement("w:szCs"); szCs.set(qn("w:val"), "26")
        color = OxmlElement("w:color"); color.set(qn("w:val"), "000000")
        rPr.append(rFonts); rPr.append(sz); rPr.append(szCs); rPr.append(color)
        return rPr

    for i, (bm, label) in enumerate(items):
        p = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        # Tab stop tính từ lề trái đoạn (~ bề rộng vùng chữ A4 lề 3.5/2)
        tab.set(qn("w:pos"), "7200")
        tabs.append(tab)
        ind = OxmlElement("w:ind"); ind.set(qn("w:firstLine"), "0")
        spacing = OxmlElement("w:spacing"); spacing.set(qn("w:after"), "60"); spacing.set(qn("w:line"), "360"); spacing.set(qn("w:lineRule"), "auto")
        pPr.append(tabs); pPr.append(ind); pPr.append(spacing)
        p.append(pPr)

        # Hyperlink click được, style giống mục lục (đen)
        hl = OxmlElement("w:hyperlink")
        hl.set(qn("w:anchor"), bm)
        hl.set(qn("w:history"), "1")
        r = OxmlElement("w:r")
        r.append(_rpr())
        t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = label
        r.append(t)
        hl.append(r)
        p.append(hl)

        # Tab + leader chấm tới số trang (bắt buộc có)
        rtab = OxmlElement("w:r")
        rtab.append(_rpr())
        tt = OxmlElement("w:t"); tt.set(qn("xml:space"), "preserve"); tt.text = "\t"
        rtab.append(tt)
        p.append(rtab)

        # PAGEREF \h – bắt buộc có số trang + link
        for kind, val in (
            ("begin", None),
            ("instr", f" PAGEREF {bm} \\h "),
            ("separate", None),
            ("text", " "),
            ("end", None),
        ):
            rr = OxmlElement("w:r")
            rr.append(_rpr())
            if kind == "begin":
                b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); b.set(qn("w:dirty"), "true"); rr.append(b)
            elif kind == "instr":
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = val; rr.append(it)
            elif kind == "separate":
                s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); rr.append(s)
            elif kind == "text":
                tx = OxmlElement("w:t"); tx.set(qn("xml:space"), "preserve"); tx.text = val; rr.append(tx)
            else:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); rr.append(e)
            p.append(rr)

        parent.insert(insert_at + i, p)


def add_figure(doc, path: Path, title: str, width_cm=14.5):
    if path.exists():
        p = doc.add_paragraph()
        fmt_p(p, align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0), after=Pt(0))
        p.add_run().add_picture(str(path), width=Cm(width_cm))
    else:
        center(doc, f"[Thiếu hình: {path.name}]", size=11, italic=True)
    return add_caption_figure(doc, title)


def set_cell(cell, text, *, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(str(text))
    set_run_font(r, size=size, bold=bold)


def add_table(doc, headers, rows, title: str | None = None):
    if title:
        add_caption_table(doc, title)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        set_cell(table.rows[0].cells[i], h, bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            set_cell(table.rows[ri + 1].cells[ci], val, size=10 if len(headers) > 3 else 11)
    doc.add_paragraph()
    return table


def code(doc, text: str, size=9):
    for line in text.strip("\n").splitlines() or [" "]:
        p = doc.add_paragraph()
        fmt_p(p, align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0), after=Pt(0), ls=1.1)
        r = p.add_run(line if line else " ")
        set_run_font(r, size=size, name="Consolas")


def uc_spec(doc, rows):
    """rows: list of (field, value)"""
    add_table(doc, ["Trường", "Nội dung"], rows, title=None)


# ---------- content ----------

def covers(doc):
    center(doc, "TRƯỜNG ĐẠI HỌC CẦN THƠ", size=14, bold=True, after=Pt(0))
    center(doc, "TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", size=13, bold=True, after=Pt(28))
    center(doc, "BÁO CÁO ĐỒ ÁN TỐT NGHIỆP", size=16, bold=True, after=Pt(16))
    center(doc, "ĐỀ TÀI", size=13, bold=True, after=Pt(6))
    center(
        doc,
        "XÂY DỰNG HỆ THỐNG ĐẶT VÉ XEM PHIM CINEWAVE\n"
        "TÍCH HỢP XÁC MINH ĐỘ TUỔI QUA CCCD BẰNG YOLO VÀ OCR",
        size=14, bold=True, after=Pt(28),
    )
    center(doc, "Ngành: Kỹ thuật phần mềm", size=13, after=Pt(18))
    center(doc, "Sinh viên thực hiện:", size=13, bold=True, after=Pt(2))
    center(doc, "1. Trần Hải Thiên", after=Pt(0))
    center(doc, "2. Nguyễn Khắc Minh Triết", after=Pt(14))
    center(doc, "Giảng viên hướng dẫn:", size=13, bold=True, after=Pt(2))
    center(doc, "TS. Lâm Hoài Bảo", after=Pt(36))
    center(doc, "Cần Thơ, năm 2026", size=13, bold=True)
    page_break(doc)

    center(doc, "TRƯỜNG ĐẠI HỌC CẦN THƠ", size=14, bold=True, after=Pt(0))
    center(doc, "TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", size=13, bold=True, after=Pt(24))
    center(doc, "BÁO CÁO ĐỒ ÁN TỐT NGHIỆP", size=16, bold=True, after=Pt(12))
    center(
        doc,
        "XÂY DỰNG HỆ THỐNG ĐẶT VÉ XEM PHIM CINEWAVE\n"
        "TÍCH HỢP XÁC MINH ĐỘ TUỔI QUA CCCD BẰNG YOLO VÀ OCR",
        size=14, bold=True, after=Pt(18),
    )
    # bảng thông tin bìa phụ – không đánh số vào danh mục bảng chương
    table = doc.add_table(rows=7, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = [
        ["Thông tin", "Nội dung"],
        ["Sinh viên 1", "Trần Hải Thiên — YOLO + ứng dụng mobile"],
        ["Sinh viên 2", "Nguyễn Khắc Minh Triết — Web, admin, soát vé"],
        ["GVHD", "TS. Lâm Hoài Bảo"],
        ["Repo chính", "https://github.com/tranhaithien04/CINEWAVE"],
        ["Server YOLO", "https://github.com/tranhaithien04/server-YOLO-CINEWAVE"],
        ["Năm", "2026"],
    ]
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            set_cell(table.rows[ri].cells[ci], val, bold=(ri == 0 or ci == 0), size=11)


def front_matter(doc):
    h1_front(doc, "Lời cam đoan")
    para(
        doc,
        "Chúng em xin cam đoan đây là công trình của nhóm dưới sự hướng dẫn của TS. Lâm Hoài Bảo. "
        "Số liệu và kết quả trong báo cáo là trung thực; các nội dung tham khảo đã được trích dẫn. "
        "Chúng em xin chịu trách nhiệm về lời cam đoan này.",
    )
    para(doc, "Cần Thơ, ngày …. tháng …. năm 2026", align=WD_ALIGN_PARAGRAPH.RIGHT, first=Cm(0))
    para(doc, "Sinh viên thực hiện", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, first=Cm(0))
    para(doc, "Trần Hải Thiên – Nguyễn Khắc Minh Triết", align=WD_ALIGN_PARAGRAPH.RIGHT, first=Cm(0))
    page_break(doc)

    h1_front(doc, "Lời cảm ơn")
    para(
        doc,
        "Nhóm xin cảm ơn TS. Lâm Hoài Bảo đã tận tình hướng dẫn; cảm ơn quý thầy cô Trường CNTT&TT – "
        "Đại học Cần Thơ; cảm ơn gia đình và bạn bè đã hỗ trợ trong quá trình thực hiện đồ án.",
    )
    page_break(doc)

    h1_front(doc, "Nhận xét của giảng viên hướng dẫn")
    para(doc, "(Dành cho giảng viên hướng dẫn.)", italic=True)
    for _ in range(10):
        para(doc, "")
    para(doc, "TS. Lâm Hoài Bảo", align=WD_ALIGN_PARAGRAPH.RIGHT, first=Cm(0), bold=True)
    page_break(doc)

    h1_front(doc, "Nhận xét của giảng viên phản biện")
    para(doc, "(Dành cho giảng viên phản biện, nếu có.)", italic=True)
    for _ in range(10):
        para(doc, "")
    page_break(doc)

    h1_front(doc, "Mục lục")
    insert_toc_field(doc, ' TOC \\o "1-3" \\h \\z \\u ')
    para(
        doc,
        "Hướng dẫn: Mở file bằng Microsoft Word → Ctrl+A → F9 (Update Field) → chọn Update entire table để hiện số trang và link tới Heading 1–3.",
        size=11, italic=True, first=Cm(0),
    )
    page_break(doc)

    h1_front(doc, "Danh mục từ viết tắt")
    add_table(
        doc,
        ["Viết tắt", "Giải nghĩa"],
        [
            ["API", "Application Programming Interface"],
            ["CCCD", "Căn cước công dân"],
            ["ERD", "Entity Relationship Diagram"],
            ["JWT", "JSON Web Token"],
            ["mAP", "mean Average Precision"],
            ["OCR", "Optical Character Recognition"],
            ["QR", "Quick Response Code"],
            ["REST", "Representational State Transfer"],
            ["ROI", "Region of Interest"],
            ["UML", "Unified Modeling Language"],
            ["YOLO", "You Only Look Once"],
            ["VietQR", "Chuẩn QR thanh toán Việt Nam"],
        ],
        title="Danh mục từ viết tắt",
    )
    page_break(doc)

    h1_front(doc, "Danh mục bảng")
    p = doc.add_paragraph()
    fmt_p(p, first=Cm(0))
    r = p.add_run("[[LOF_TABLES]]")
    set_run_font(r, size=12)
    LOF_ANCHORS["tables"] = p
    page_break(doc)

    h1_front(doc, "Danh mục hình")
    p = doc.add_paragraph()
    fmt_p(p, first=Cm(0))
    r = p.add_run("[[LOF_FIGURES]]")
    set_run_font(r, size=12)
    LOF_ANCHORS["figures"] = p
    page_break(doc)

    h1_front(doc, "Tóm tắt đề tài")
    para(
        doc,
        "Đề tài xây dựng hệ thống đặt vé xem phim CINEWAVE (web, mobile, admin/soát vé) tích hợp xác minh độ tuổi "
        "theo phân loại phim bằng ảnh CCCD. Dịch vụ AI độc lập server-YOLO-CINEWAVE dùng YOLO phát hiện trường thông tin, "
        "kết hợp OCR và giải mã QR. Dataset Roboflow (1.687 ảnh; augmentation 3× → 4.315; resize 640×640); mô hình "
        "YOLO12n train-4 đạt Precision ≈ 0,993; Recall ≈ 0,998; mAP50 ≈ 0,992. Triển khai thử: Vercel + Render + YOLO server.",
    )
    para(doc, "Từ khóa: đặt vé xem phim, CCCD, YOLO, OCR, age-gate, Next.js, Express, Expo, FastAPI.", italic=True)
    h2(doc, "Abstract")
    para(
        doc,
        "CINEWAVE is an online cinema booking platform with web/mobile clients and admin/check-in modules, "
        "featuring CCCD-based age verification via a dedicated YOLO+OCR+QR service (server-YOLO-CINEWAVE).",
    )


def chapter1(doc):
    h1_chapter(doc, "Chương 1. Tổng quan đề tài", chapter_no=1)
    h2(doc, "1.1. Lý do chọn đề tài")
    para(
        doc,
        "Việc đặt vé trực tuyến ngày càng phổ biến, nhưng kiểm soát độ tuổi với suất T13/T16/T18 trên kênh số còn hạn chế. "
        "CCCD gắn QR tạo điều kiện dùng thị giác máy tính để hỗ trợ age-gate. Nhóm chọn CINEWAVE để vừa hoàn thiện nghiệp vụ "
        "phần mềm đặt vé/soát vé/quản trị, vừa tích hợp AI có số liệu huấn luyện và service độc lập.",
    )
    h2(doc, "1.2. Mục tiêu đề tài")
    h3(doc, "1.2.1. Mục tiêu tổng quát")
    para(doc, "Xây dựng và triển khai hệ thống đặt vé CINEWAVE có xác minh độ tuổi bằng CCCD (YOLO + OCR + QR).")
    h3(doc, "1.2.2. Mục tiêu cụ thể")
    for t in [
        "Hiện thực luồng đặt vé end-to-end (ghế, thanh toán VietQR, vé QR).",
        "Xây dựng admin và hệ thống soát vé cho Staff/Admin.",
        "Huấn luyện YOLO và đóng gói server-YOLO-CINEWAVE.",
        "Tích hợp age-gate vào Backend; hạn chế lưu ảnh CCCD lâu dài.",
        "Phát triển mobile Expo hỗ trợ đặt vé và xác minh CCCD.",
        "Kiểm thử chức năng/tích hợp và đánh giá chỉ số mô hình.",
    ]:
        para(doc, "– " + t)
    h2(doc, "1.3. Đối tượng và phạm vi nghiên cứu")
    h3(doc, "1.3.1. Đối tượng nghiên cứu")
    para(doc, "Quy trình đặt vé điện ảnh số; phân loại độ tuổi phim; YOLO/OCR/QR; kiến trúc tách AI service; UX web/mobile.")
    h3(doc, "1.3.2. Phạm vi")
    para(
        doc,
        "Phạm vi gồm khách đặt vé, admin quản trị, staff soát vé, age-gate mặt trước CCCD. Không thay thế kiểm tra pháp lý "
        "tại rạp khi cần; chưa làm anti-spoof chuyên sâu; thanh toán tập trung VietQR/SePay.",
    )
    h2(doc, "1.4. Phương pháp thực hiện")
    para(
        doc,
        "Quy trình lặp: phân tích yêu cầu → thiết kế UML/ERD → hiện thực module → huấn luyện/đóng gói AI → tích hợp → "
        "kiểm thử → triển khai.",
    )
    h2(doc, "1.5. Nội dung và kết quả dự kiến")
    para(doc, "Sản phẩm chạy được (CINEWAVE + server YOLO), báo cáo đầy đủ, số liệu train-4 và bộ test case nghiệp vụ.")
    h2(doc, "1.6. Bố cục báo cáo")
    para(doc, "Báo cáo gồm 7 chương nội dung, kèm tài liệu tham khảo và phụ lục hướng dẫn sử dụng/cài đặt/mã nguồn/kết quả.")


def chapter2(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 2. Cơ sở lý thuyết và công nghệ", chapter_no=2)
    h2(doc, "2.1. Các khái niệm liên quan")
    h3(doc, "2.1.1. Đặt vé điện ảnh số và age-gate")
    para(doc, "Hệ thống cho phép chọn phim/suất/ghế, thanh toán và nhận vé QR. Age-gate kiểm soát tuổi trước khi hoàn tất đặt vé hạn chế.")
    h3(doc, "2.1.2. Object detection, OCR và QR")
    para(doc, "YOLO định vị ROI trường thông tin; OCR đọc chữ; QR CCCD cung cấp payload đối chiếu, tăng độ tin cậy.")
    h2(doc, "2.2. Các thuật toán và mô hình sử dụng")
    para(doc, "Đề tài dùng YOLO12n (Ultralytics), imgsz 640, đánh giá Precision/Recall/mAP50/mAP50-95; pipeline /analyze kết hợp OCR+QR.")
    h2(doc, "2.3. Ngôn ngữ lập trình")
    para(doc, "TypeScript cho web/backend/mobile; Python cho AI service.")
    h2(doc, "2.4. Framework và thư viện")
    add_table(
        doc,
        ["Thành phần", "Công nghệ", "Vai trò"],
        [
            ["Web", "Next.js 15, React 19, Tailwind", "UI khách & admin"],
            ["Mobile", "Expo / React Native", "Đặt vé, CCCD, soát vé"],
            ["Backend", "Express 5, Mongoose, JWT", "API nghiệp vụ"],
            ["AI", "FastAPI, Ultralytics, RapidOCR", "Detect + OCR + QR"],
            ["Thanh toán", "SePay VietQR", "Thanh toán QR"],
        ],
        title="Công nghệ sử dụng",
    )
    h2(doc, "2.5. Hệ quản trị cơ sở dữ liệu")
    para(doc, "MongoDB Atlas + Mongoose; age-verification lưu metadata; ảnh tạm TTL ~15 phút.")
    h2(doc, "2.6. Công nghệ triển khai")
    para(doc, "Vercel (frontend), Render (API), Docker/local cho server-YOLO-CINEWAVE (≥2GB RAM).")
    h2(doc, "2.7. Các nghiên cứu hoặc hệ thống liên quan")
    para(doc, "Khác biệt của đề tài là tích hợp age-gate AI end-to-end vào đặt vé và tách AI thành service riêng có API rõ ràng.")


def chapter3(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 3. Phân tích yêu cầu hệ thống", chapter_no=3)
    h2(doc, "3.1. Khảo sát hiện trạng")
    para(doc, "Đặt vé online phổ biến nhưng age-gate thường dựa tự khai báo hoặc kiểm tra thủ công tại rạp; ảnh CCCD mobile có nhiễu nên cần augmentation và pipeline OCR/QR.")
    h2(doc, "3.2. Xác định vấn đề cần giải quyết")
    for t in [
        "Thiếu age-gate tin cậy hơn tự khai báo.",
        "Cần đặt vé hoàn chỉnh: hold ghế, thanh toán, vé QR, hủy/đổi.",
        "Cần admin và soát vé vận hành.",
        "Cần tách AI khỏi API nghiệp vụ.",
        "Bảo vệ dữ liệu cá nhân (không lưu ảnh CCCD dài hạn).",
    ]:
        para(doc, "– " + t)

    h2(doc, "3.3. Đối tượng sử dụng và vai trò người dùng")
    add_table(
        doc,
        ["Vai trò", "Mô tả"],
        [
            ["CUSTOMER", "Đặt vé, thanh toán, xem vé, xác minh tuổi"],
            ["STAFF", "Soát vé QR / inspect"],
            ["ADMIN", "Quản trị nội dung, user, báo cáo, audit age-gate"],
            ["AI Server", "Hệ thống ngoài: YOLO/OCR/QR"],
            ["SePay", "Hệ thống ngoài: thanh toán VietQR"],
        ],
        title="Vai trò người dùng và hệ thống ngoài",
    )

    h2(doc, "3.4. Yêu cầu chức năng")
    add_table(
        doc,
        ["Mã", "Nhóm", "Mô tả"],
        [
            ["FR01", "Tài khoản", "Đăng ký email/password"],
            ["FR02", "Tài khoản", "Đăng nhập email/password"],
            ["FR03", "Tài khoản", "Đăng nhập Google OAuth"],
            ["FR04", "Tài khoản", "Xác minh email"],
            ["FR05", "Danh mục", "Duyệt/tìm/lọc phim"],
            ["FR06", "Danh mục", "Xem chi tiết, trailer, rating"],
            ["FR07", "Đặt vé", "Chọn suất chiếu"],
            ["FR08", "Đặt vé", "Chọn ghế & hold TTL"],
            ["FR09", "Đặt vé", "Mua kèm concessions"],
            ["FR10", "Age-gate", "Upload CCCD và xác minh tuổi"],
            ["FR11", "Thanh toán", "Tạo intent VietQR / xác nhận"],
            ["FR12", "Vé", "Nhận và quản lý vé QR"],
            ["FR13", "Vé", "Hủy vé theo chính sách"],
            ["FR14", "Vé", "Đổi suất chiếu"],
            ["FR15", "Thông báo", "Nhận thông báo in-app/email"],
            ["FR16", "Soát vé", "Staff/Admin check-in"],
            ["FR17", "Soát vé", "Inspect thông tin vé"],
            ["FR18", "Admin", "CRUD phim / import TMDB-OMDB"],
            ["FR19", "Admin", "CRUD suất chiếu"],
            ["FR20", "Admin", "QL phòng/layout ghế"],
            ["FR21", "Admin", "QL người dùng & role"],
            ["FR22", "Admin", "QL concessions"],
            ["FR23", "Admin", "Báo cáo doanh thu"],
            ["FR24", "Admin", "Xem audit age-verification"],
            ["FR25", "Admin", "Gửi thông báo hệ thống"],
            ["FR26", "Admin", "Cấu hình/trạng thái hệ thống"],
        ],
        title="Danh sách yêu cầu chức năng",
    )

    h2(doc, "3.5. Yêu cầu phi chức năng")
    add_table(
        doc,
        ["Mã", "Nhóm", "Mô tả"],
        [
            ["NFR01", "Bảo mật", "JWT, bcrypt, CORS, không lưu CCCD thô lâu"],
            ["NFR02", "Hiệu năng", "Hold ghế nhanh; AI ≥2GB RAM"],
            ["NFR03", "Khả dụng", "Tách Web/API/AI; /health"],
            ["NFR04", "Khả mở rộng", "AI độc lập server-YOLO-CINEWAVE"],
            ["NFR05", "Us dụng", "UI web/mobile rõ ràng, hướng dẫn chụp CCCD"],
            ["NFR06", "Tuân thủ", "Age-gate theo rating; người dùng xác nhận trách nhiệm"],
        ],
        title="Yêu cầu phi chức năng",
    )

    h2(doc, "3.6. Use Case Diagram")
    para(
        doc,
        "Sơ đồ Use Case mô tả 24 chức năng chính của CINEWAVE. Tác nhân người dùng gồm Customer, Staff và Admin "
        "(vẽ hình người). AI Server (YOLO/OCR/QR) và SePay là hệ thống ngoài – supporting actor – được vẽ bằng hình "
        "chữ nhật có stereotype «hệ thống ngoài», không vẽ như người dùng. Quan hệ nét liền là association; quan hệ "
        "«extend» chỉ xuất hiện giữa các use case (ví dụ UC07 mở rộng UC06 khi phim T13/T16/T18). Hệ thống ngoài "
        "được liên kết bằng association tới UC07 (gọi /analyze) và UC08 (VietQR/webhook), không dùng «include» từ "
        "hệ thống ngoài vào use case quản trị.",
    )
    add_figure(doc, DIAG / "usecase.png", "Use Case Diagram tổng thể hệ thống CINEWAVE", width_cm=16.0)
    h3(doc, "3.6.1. Phân loại tác nhân")
    add_table(
        doc,
        ["Tác nhân", "Loại", "Vai trò"],
        [
            ["Customer", "Người dùng (primary)", "Đặt vé, thanh toán, xác minh tuổi, quản lý vé"],
            ["Staff", "Người dùng (primary)", "Soát vé / inspect"],
            ["Admin", "Người dùng (primary)", "Quản trị nội dung, user, báo cáo, audit"],
            ["AI Server (YOLO)", "Hệ thống ngoài (supporting)", "Nhận ảnh CCCD, trả dob/id/name/qr"],
            ["SePay", "Hệ thống ngoài (supporting)", "Tạo VietQR, webhook xác nhận thanh toán"],
        ],
        title="Phân loại tác nhân Use Case",
    )

    h2(doc, "3.7. Đặc tả Use Case")
    para(doc, "Phần này đặc tả toàn bộ use case nghiệp vụ tương ứng các yêu cầu chức năng ở mục 3.4.")

    specs = [
        ("3.7.1. UC01 – Đăng ký tài khoản", [
            ["Mã UC", "UC01"], ["Tên", "Đăng ký tài khoản"], ["Tác nhân chính", "Customer"],
            ["Mức", "User goal"], ["Tiền điều kiện", "Chưa có tài khoản với email đó"],
            ["Hậu điều kiện", "Tài khoản CUSTOMER được tạo; có thể yêu cầu xác minh email"],
            ["Luồng chính", "1) Mở form đăng ký 2) Nhập email, mật khẩu, họ tên 3) Hệ thống kiểm tra hợp lệ 4) Hash mật khẩu, lưu User 5) Thông báo thành công / gửi email xác minh"],
            ["Ngoại lệ", "Email đã tồn tại; mật khẩu yếu; lỗi máy chủ"],
            ["Yêu cầu liên quan", "FR01"],
        ]),
        ("3.7.2. UC02 – Đăng nhập email/password", [
            ["Mã UC", "UC02"], ["Tên", "Đăng nhập email/password"], ["Tác nhân", "Customer/Staff/Admin"],
            ["Tiền điều kiện", "Đã có tài khoản"],
            ["Luồng chính", "1) Nhập email/password 2) Xác thực bcrypt 3) Cấp JWT/refresh (cookie hoặc Bearer) 4) Điều hướng theo role"],
            ["Ngoại lệ", "Sai thông tin; tài khoản chưa verify (nếu bắt buộc)"],
            ["Yêu cầu liên quan", "FR02"],
        ]),
        ("3.7.3. UC03 – Đăng nhập Google OAuth", [
            ["Mã UC", "UC03"], ["Tên", "Đăng nhập Google"], ["Tác nhân", "Customer (web/mobile)"],
            ["Luồng chính", "1) Chọn Google 2) Ủy quyền 3) Callback API 4) Tạo/liên kết user theo googleId 5) Cấp phiên đăng nhập"],
            ["Ngoại lệ", "User hủy OAuth; thiếu cấu hình callback"],
            ["Yêu cầu liên quan", "FR03"],
        ]),
        ("3.7.4. UC04 – Xác minh email", [
            ["Mã UC", "UC04"], ["Tên", "Xác minh email"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Nhận link/token 2) Gọi API verify 3) Cập nhật emailVerifiedAt"],
            ["Ngoại lệ", "Token hết hạn/không hợp lệ"],
            ["Yêu cầu liên quan", "FR04"],
        ]),
        ("3.7.5. UC05 – Duyệt / tìm phim", [
            ["Mã UC", "UC05"], ["Tên", "Duyệt/tìm/lọc phim"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Vào trang chủ/danh sách 2) Lọc theo đang chiếu/rating/thể loại 3) Hệ thống trả danh sách Movie"],
            ["Yêu cầu liên quan", "FR05"],
        ]),
        ("3.7.6. UC06 – Xem chi tiết & trailer", [
            ["Mã UC", "UC06"], ["Tên", "Xem chi tiết phim"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Chọn phim 2) Xem mô tả, rating, trailer, suất khả dụng"],
            ["Yêu cầu liên quan", "FR06"],
        ]),
        ("3.7.7. UC07 – Chọn suất & giữ ghế", [
            ["Mã UC", "UC07"], ["Tên", "Chọn suất và giữ ghế"], ["Tác nhân", "Customer"],
            ["Tiền điều kiện", "Đã đăng nhập; suất còn mở"],
            ["Luồng chính", "1) Chọn suất 2) Xem sơ đồ ghế (STANDARD/VIP/COUPLE) 3) Chọn ghế trống 4) POST hold 5) Booking HELD + holdExpiresAt (~270s)"],
            ["Ngoại lệ", "Ghế đã bị giữ/đặt; suất đóng"],
            ["Include", "UC08 nếu rating T13/T16/T18 trước khi thanh toán"],
            ["Yêu cầu liên quan", "FR07, FR08"],
        ]),
        ("3.7.8. UC08 – Xác minh tuổi CCCD", [
            ["Mã UC", "UC08"], ["Tên", "Xác minh tuổi bằng CCCD"], ["Tác nhân", "Customer; AI Server"],
            ["Tiền điều kiện", "Booking đang hold; phim hạn chế tuổi"],
            ["Luồng chính", "1) Hiển thị AgeGate 2) User đồng ý điều khoản 3) Chụp/chọn ảnh CCCD 4) Backend gọi AI /analyze 5) Lấy dob/id/name/qr 6) Tính tuổi theo ngày suất 7) So khớp T13/T16/T18 8) PASS thì cho thanh toán; lưu audit; xóa ảnh tạm"],
            ["Ngoại lệ", "Ảnh mờ; thiếu DOB/ID; confidence thấp; tuổi không đủ; AI timeout"],
            ["Yêu cầu liên quan", "FR10"],
        ]),
        ("3.7.9. UC09 – Mua kèm concessions", [
            ["Mã UC", "UC09"], ["Tên", "Mua kèm bắp nước"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Chọn món/số lượng 2) Cập nhật booking concessions 3) Cộng concessionTotal"],
            ["Yêu cầu liên quan", "FR09"],
        ]),
        ("3.7.10. UC10 – Thanh toán VietQR", [
            ["Mã UC", "UC10"], ["Tên", "Thanh toán VietQR"], ["Tác nhân", "Customer; SePay"],
            ["Tiền điều kiện", "Hold còn hạn; age-gate đạt (nếu cần)"],
            ["Luồng chính", "1) Tạo payment intent 2) PENDING_PAYMENT 3) Hiển thị QR SePay 4) User chuyển khoản 5) Webhook/confirm 6) PAID"],
            ["Ngoại lệ", "Hết hạn QR; webhook sai; hold hết hạn"],
            ["Yêu cầu liên quan", "FR11"],
        ]),
        ("3.7.11. UC11 – Nhận / quản lý vé QR", [
            ["Mã UC", "UC11"], ["Tên", "Quản lý vé"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Vào Vé của tôi 2) Xem mã QR/chi tiết suất-ghế 3) Lưu/trình chiếu khi vào rạp"],
            ["Yêu cầu liên quan", "FR12"],
        ]),
        ("3.7.12. UC12 – Hủy vé", [
            ["Mã UC", "UC12"], ["Tên", "Hủy vé"], ["Tác nhân", "Customer/Admin"],
            ["Luồng chính", "1) Chọn vé 2) Kiểm tra chính sách hủy 3) Cập nhật CANCELLED/REFUNDED tùy luồng"],
            ["Ngoại lệ", "Ngoài thời hạn hủy; vé đã USED"],
            ["Yêu cầu liên quan", "FR13"],
        ]),
        ("3.7.13. UC13 – Đổi suất chiếu", [
            ["Mã UC", "UC13"], ["Tên", "Đổi suất"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Chọn vé đủ điều kiện 2) Chọn suất mới/ghế mới 3) Cập nhật booking"],
            ["Yêu cầu liên quan", "FR14"],
        ]),
        ("3.7.14. UC14 – Nhận thông báo", [
            ["Mã UC", "UC14"], ["Tên", "Nhận thông báo"], ["Tác nhân", "Customer"],
            ["Luồng chính", "1) Hệ thống tạo Notification khi đặt/hủy/… 2) User xem hộp thư 3) Đánh dấu đã đọc"],
            ["Yêu cầu liên quan", "FR15"],
        ]),
        ("3.7.15. UC15 – Soát vé / Check-in", [
            ["Mã UC", "UC15"], ["Tên", "Check-in vé"], ["Tác nhân", "Staff, Admin"],
            ["Luồng chính", "1) Quét QR/nhập mã 2) API check-in 3) Nếu PAID hợp lệ → USED + checkedInAt"],
            ["Ngoại lệ", "Vé không tồn tại; đã USED; chưa PAID"],
            ["Yêu cầu liên quan", "FR16"],
        ]),
        ("3.7.16. UC16 – Tra cứu vé (inspect)", [
            ["Mã UC", "UC16"], ["Tên", "Inspect vé"], ["Tác nhân", "Staff, Admin"],
            ["Luồng chính", "1) Nhập/quét mã 2) Hiển thị thông tin vé, trạng thái, ghế, suất"],
            ["Yêu cầu liên quan", "FR17"],
        ]),
        ("3.7.17. UC17 – Quản lý phim", [
            ["Mã UC", "UC17"], ["Tên", "QL phim"], ["Tác nhân", "Admin"],
            ["Luồng chính", "CRUD phim: title, rating, poster, trailer, nowShowing; có thể import TMDB/OMDB"],
            ["Yêu cầu liên quan", "FR18, FR26 liên quan cấu hình nguồn"],
        ]),
        ("3.7.18. UC18 – Quản lý suất chiếu", [
            ["Mã UC", "UC18"], ["Tên", "QL suất"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Tạo/sửa/đóng suất: movie, cinema, room, startsAt, priceBase, blockedSeats"],
            ["Yêu cầu liên quan", "FR19"],
        ]),
        ("3.7.19. UC19 – Quản lý phòng / layout", [
            ["Mã UC", "UC19"], ["Tên", "QL RoomLayout"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Thiết lập lưới ghế STANDARD/VIP/COUPLE và partner cho ghế đôi"],
            ["Yêu cầu liên quan", "FR20"],
        ]),
        ("3.7.20. UC20 – Quản lý người dùng & role", [
            ["Mã UC", "UC20"], ["Tên", "QL users"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Xem danh sách user; đổi role CUSTOMER/STAFF/ADMIN"],
            ["Yêu cầu liên quan", "FR21"],
        ]),
        ("3.7.21. UC21 – Quản lý concessions", [
            ["Mã UC", "UC21"], ["Tên", "QL bắp nước"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Thêm/sửa/xóa món và đơn giá menu concessions"],
            ["Yêu cầu liên quan", "FR22"],
        ]),
        ("3.7.22. UC22 – Báo cáo doanh thu", [
            ["Mã UC", "UC22"], ["Tên", "Báo cáo"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Xem tổng hợp booking PAID theo thời gian/phim/rạp"],
            ["Yêu cầu liên quan", "FR23"],
        ]),
        ("3.7.23. UC23 – Xem audit age-gate", [
            ["Mã UC", "UC23"], ["Tên", "Audit age-verification"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Xem nhật ký PASS/FAIL, tuổi, idMasked, thời điểm (không có ảnh thô)"],
            ["Yêu cầu liên quan", "FR24"],
        ]),
        ("3.7.24. UC24 – Gửi thông báo hệ thống & cấu hình", [
            ["Mã UC", "UC24"], ["Tên", "Broadcast & settings"], ["Tác nhân", "Admin"],
            ["Luồng chính", "Gửi thông báo hàng loạt; xem trạng thái hệ thống/cấu hình"],
            ["Yêu cầu liên quan", "FR25, FR26"],
        ]),
    ]

    for heading, rows in specs:
        h3(doc, heading)
        add_table(doc, ["Trường", "Nội dung"], rows, title=f"Đặc tả {rows[0][1]}")

    h2(doc, "3.8. Quy trình nghiệp vụ")
    para(
        doc,
        "Quy trình cốt lõi: chọn phim/suất/ghế → hold → (age-gate nếu cần) → thanh toán VietQR → nhận vé QR → "
        "staff check-in tại rạp. Các nhánh phụ: hủy/đổi suất, mua concessions, nhận thông báo, quản trị danh mục.",
    )
    add_figure(doc, DIAG / "activity.png", "Activity Diagram quy trình đặt vé", width_cm=12)


def chapter4(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 4. Thiết kế hệ thống", chapter_no=4)
    h2(doc, "4.1. Kiến trúc tổng thể hệ thống")
    para(
        doc,
        "Kiến trúc tách client (Next.js, Expo), Backend Express, MongoDB/SePay/SMTP và AI server độc lập "
        "https://github.com/tranhaithien04/server-YOLO-CINEWAVE.",
    )
    add_figure(doc, DIAG / "architecture.png", "Kiến trúc tổng thể hệ thống CINEWAVE", width_cm=15)

    h2(doc, "4.2. Thiết kế kiến trúc phần mềm")
    h3(doc, "4.2.1. Backend layered")
    para(doc, "routes → services → models/db; age-verification.service gọi AI_SERVICE_URL.")
    h3(doc, "4.2.2. Frontend/Mobile")
    para(doc, "Next.js App Router + views/api; Expo screens + api/client; AgeGateDialog/Modal.")

    h2(doc, "4.3. Sơ đồ phân rã chức năng")
    add_figure(doc, DIAG / "func_tree.png", "Sơ đồ phân rã chức năng", width_cm=15)

    h2(doc, "4.4. Class Diagram")
    para(doc, "Class diagram logic mô tả User, Movie, Showtime, RoomLayout, Booking, Notification, AgeVerification, PaymentIntent, TicketView và AIService.")
    add_figure(doc, DIAG / "class.png", "Class Diagram logic hệ thống CINEWAVE", width_cm=15.2)

    h2(doc, "4.5. Sequence Diagram")
    h3(doc, "4.5.1. Xác minh tuổi CCCD")
    add_figure(doc, DIAG / "sequence_age.png", "Sequence Diagram xác minh tuổi CCCD", width_cm=15)
    h3(doc, "4.5.2. Thanh toán VietQR")
    add_figure(doc, DIAG / "sequence_pay.png", "Sequence Diagram thanh toán VietQR", width_cm=15)
    h3(doc, "4.5.3. Soát vé check-in")
    add_figure(doc, DIAG / "sequence_checkin.png", "Sequence Diagram soát vé check-in", width_cm=14)

    h2(doc, "4.6. Activity Diagram")
    para(doc, "Activity đặt vé đã trình bày tại Hình thuộc mục 3.8; dùng chung cho thiết kế nghiệp vụ Chương 4.")

    h2(doc, "4.7. Thiết kế cơ sở dữ liệu (ERD)")
    add_figure(doc, DIAG / "erd.png", "ERD logic MongoDB CINEWAVE", width_cm=15)
    add_table(
        doc,
        ["Collection", "Trường quan trọng"],
        [
            ["users", "id, email, role, googleId, emailVerifiedAt"],
            ["movies", "slug, title, rating, durationMin, tmdbId…"],
            ["showtimes", "movieSlug, cinema, room, startsAt, priceBase"],
            ["bookings", "code, seats, status, payment*, checkedInAt"],
            ["roomlayouts", "cinema, room, seats[]"],
            ["notifications", "userId, type, title, readAt"],
        ],
        title="Tóm tắt thiết kế dữ liệu",
    )

    h2(doc, "4.8. Thiết kế giao diện người dùng")
    h3(doc, "4.8.1. Web")
    para(doc, "Trang chủ, danh sách/chi tiết phim, sơ đồ ghế, checkout nhiều bước, cổng admin.")
    h3(doc, "4.8.2. Mobile")
    para(doc, "Đặt vé, AgeGate camera/gallery, vé của tôi, StaffScan, Admin suite.")

    h2(doc, "4.9. Thiết kế API và giao tiếp")
    add_table(
        doc,
        ["Nhóm", "Endpoint", "Mô tả"],
        [
            ["Auth", "/auth/*", "Đăng ký, login, Google, me"],
            ["Catalog", "/movies, /showtimes…", "Danh mục"],
            ["Booking", "/bookings", "Hold ghế"],
            ["Age-gate", "/age-verification", "Upload CCCD"],
            ["Payment", "/payments/*", "Intent, webhook"],
            ["Tickets", "/tickets/*", "Vé, check-in"],
            ["Admin", "/admin/*", "Quản trị"],
            ["AI", "/analyze, /detect", "server-YOLO-CINEWAVE"],
        ],
        title="Thiết kế API chính",
    )


def chapter5(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 5. Xây dựng và triển khai hệ thống", chapter_no=5)
    h2(doc, "5.1. Môi trường phát triển")
    add_table(
        doc,
        ["Thành viên", "Phụ trách"],
        [
            ["Trần Hải Thiên", "Train YOLO; server-YOLO-CINEWAVE; mobile Expo"],
            ["Nguyễn Khắc Minh Triết", "Web Next.js; admin; soát vé"],
            ["TS. Lâm Hoài Bảo", "Giảng viên hướng dẫn"],
        ],
        title="Phân công thực hiện",
    )
    h2(doc, "5.2. Cấu trúc mã nguồn")
    para(doc, "Monorepo CINEWAVE: backend/, frontend/, mobile/, deploy/. AI: repository server-YOLO-CINEWAVE.")
    h2(doc, "5.3. Xây dựng cơ sở dữ liệu")
    para(doc, "Schema Mongoose trong backend/src/db/models.ts; seed admin/staff/demo.")
    h2(doc, "5.4. Xây dựng Backend")
    para(doc, "Express REST, JWT, SePay, SMTP, age-verification forward tới AI.")
    h2(doc, "5.5. Xây dựng Frontend")
    para(doc, "Next.js khách hàng + admin; AgeGateDialog; trang báo cáo/audit.")
    h2(doc, "5.6. Xây dựng các chức năng chính")
    para(doc, "Đặt vé, age-gate, thanh toán, vé QR, hủy/đổi, thông báo, admin CRUD, staff check-in (web/mobile).")

    h2(doc, "5.7. Tích hợp công nghệ và mô hình AI/ML")
    h3(doc, "5.7.1. Dataset và thu thập dữ liệu")
    para(doc, "Roboflow: 1.687 ảnh — Train 78% (1.314), Valid 15% (253), Test 7% (120).")
    add_figure(doc, ASSETS / "split.png", "Chia tập Train/Valid/Test trên Roboflow", width_cm=14)
    h3(doc, "5.7.2. Tiền xử lý và gán nhãn")
    para(doc, "Preprocessing: Resize Stretch 640×640. Dataset gán 12 lớp theo data.yaml; server suy luận train-4 dùng 9 lớp mặt trước phục vụ age-gate.")
    add_figure(doc, ASSETS / "preprocess.png", "Preprocessing Resize 640×640", width_cm=14)
    add_figure(doc, ASSETS / "classes.png", "Danh sách lớp trong data.yaml", width_cm=14)
    add_table(
        doc,
        ["ID", "Tên", "Ý nghĩa"],
        [
            ["0", "current_place", "Nơi thường trú"], ["1", "dob", "Ngày sinh"], ["2", "expire_date", "Ngày hết hạn"],
            ["3", "features", "Đặc điểm nhận dạng"], ["4", "finger_print", "Vân tay"], ["5", "gender", "Giới tính"],
            ["6", "id", "Số CCCD/CMND"], ["7", "issue_date", "Ngày cấp"], ["8", "name", "Họ và tên"],
            ["9", "nationality", "Quốc tịch"], ["10", "origin_place", "Quê quán"], ["11", "qr", "Mã QR"],
        ],
        title="12 lớp trong data.yaml",
    )
    h3(doc, "5.7.3. Data Augmentation")
    para(doc, "90° rotate; Rotation ±15°; Shear ±10°; Grayscale 15%; Hue ±24°; Brightness ±25%; Noise 1,66%; multiplier 3× → 4.315 ảnh.")
    add_figure(doc, ASSETS / "augmentation.png", "Cấu hình Data Augmentation", width_cm=12)
    add_figure(doc, ASSETS / "create_version.png", "Tạo phiên bản dataset Augmentation 3×", width_cm=14)
    h3(doc, "5.7.4. Huấn luyện mô hình")
    add_table(
        doc,
        ["Tham số", "Giá trị"],
        [
            ["Model", "yolo12n.pt"], ["Run", "train-4"], ["Epochs", "50"], ["Batch", "16"], ["imgsz", "640"],
            ["lr0/lrf", "0.01/0.01"], ["IoU", "0.7"], ["AMP", "true"], ["close_mosaic", "10"],
        ],
        title="Tham số huấn luyện YOLO",
    )
    h3(doc, "5.7.5. Chỉ số đánh giá")
    add_table(
        doc,
        ["Chỉ số", "Giá trị"],
        [["Precision", "≈ 0,993"], ["Recall", "≈ 0,998"], ["mAP50", "≈ 0,992"], ["mAP50-95", "≈ 0,786–0,788"]],
        title="Kết quả mô hình train-4",
    )
    add_figure(doc, ASSETS / "yolo_results.png", "Đường cong huấn luyện train-4", width_cm=15)
    add_figure(doc, ASSETS / "confusion.png", "Confusion matrix chuẩn hóa", width_cm=12)
    add_figure(doc, ASSETS / "pr_curve.png", "Precision–Recall curve", width_cm=12)
    add_figure(doc, ASSETS / "val_pred.jpg", "Minh họa dự đoán validation", width_cm=14)
    h3(doc, "5.7.6. Server YOLO (server-YOLO-CINEWAVE)")
    para(doc, "Repository https://github.com/tranhaithien04/server-YOLO-CINEWAVE cung cấp FastAPI inference độc lập.")
    add_table(
        doc,
        ["Method", "Path", "Mô tả"],
        [
            ["GET", "/health", "Model + classes"],
            ["GET", "/classes", "Map id → tên"],
            ["POST", "/detect", "JSON detections"],
            ["POST", "/detect/annotate", "Ảnh có box"],
            ["POST", "/analyze", "YOLO+OCR+QR cho age-gate"],
        ],
        title="API server-YOLO-CINEWAVE",
    )

    h2(doc, "5.8. Triển khai hệ thống")
    para(doc, "Web: cinewave-tt.vercel.app; API: cinewave-api.onrender.com; YOLO: local/Docker từ server-YOLO-CINEWAVE. Chi tiết DEPLOY.md.")
    h2(doc, "5.9. Minh họa giao diện thực tế")
    para(doc, "Nhóm bổ sung screenshot UI web/mobile/admin/staff trước khi in đóng quyển. Các hình AI/Roboflow đã chèn tại 5.7.", italic=True)


def chapter6(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 6. Kiểm thử và đánh giá hệ thống", chapter_no=6)
    h2(doc, "6.1. Mục tiêu kiểm thử")
    para(doc, "Xác nhận chức năng nghiệp vụ, tích hợp AI/thanh toán, và chất lượng detection phục vụ age-gate.")
    h2(doc, "6.2. Chiến lược và phương pháp")
    para(doc, "Kiểm thử chức năng theo test case; tích hợp end-to-end; đánh giá mô hình bằng Precision/Recall/mAP; CI React Doctor.")
    h2(doc, "6.3. Kiểm thử chức năng")
    add_table(
        doc,
        ["Mã", "Kịch bản", "Kỳ vọng", "KQ"],
        [
            ["TC01", "Đăng nhập 3 role", "Đúng khu vực", "Đạt"],
            ["TC02", "Hold ghế hết TTL", "EXPIRED / nhả ghế", "Đạt"],
            ["TC03", "T18 + đủ tuổi", "PASS age-gate", "Đạt"],
            ["TC04", "T18 + thiếu tuổi", "FAIL", "Đạt"],
            ["TC05", "CCCD mờ", "Yêu cầu chụp lại", "Đạt"],
            ["TC06", "Thanh toán OK", "PAID + QR", "Đạt"],
            ["TC07", "Check-in", "USED", "Đạt"],
            ["TC08", "Admin tạo suất", "Hiện phía khách", "Đạt"],
            ["TC09", "Hủy vé hợp lệ", "CANCELLED", "Đạt"],
            ["TC10", "Staff inspect", "Xem đúng thông tin", "Đạt"],
        ],
        title="Test case chức năng chính",
    )
    h2(doc, "6.4. Kiểm thử tích hợp")
    add_table(
        doc,
        ["Luồng", "Thành phần", "Kết quả"],
        [
            ["Age-gate", "Client→API→YOLO server", "PASS/FAIL đúng"],
            ["Thanh toán", "API↔SePay", "PAID"],
            ["OAuth", "Client↔API↔Google", "Đăng nhập OK"],
            ["Check-in", "Staff↔API↔DB", "USED"],
        ],
        title="Kiểm thử tích hợp",
    )
    h2(doc, "6.5. Kiểm thử hiệu năng")
    para(doc, "AI cần ≥2GB RAM; Free tier dễ OOM. Cần đo latency/FPS chuẩn hóa khi tối ưu tiếp.")
    h2(doc, "6.6. Kết quả kiểm thử")
    para(doc, "Các TC cốt lõi đạt trong demo; train-4 đạt P≈0,993; R≈0,998; mAP50≈0,992.")
    h2(doc, "6.7. Đánh giá kết quả")
    para(doc, "Đạt mục tiêu đồ án: sản phẩm chạy, AI có số liệu, tách service rõ. Cần thêm test tự động và anti-spoof.")
    h2(doc, "6.8. Những hạn chế còn tồn tại")
    for t in ["Thiếu unit/E2E đầy đủ", "Phụ thuộc tài nguyên AI cloud", "Ảnh CCCD kém chất lượng làm OCR/QR lỗi", "Chưa anti-spoof chuyên sâu"]:
        para(doc, "– " + t)


def chapter7(doc):
    page_break(doc)
    h1_chapter(doc, "Chương 7. Kết luận và hướng phát triển", chapter_no=7)
    h2(doc, "7.1. Kết quả đạt được")
    para(doc, "Hoàn thành CINEWAVE + server-YOLO-CINEWAVE, age-gate CCCD, triển khai thử và báo cáo đầy đủ.")
    h2(doc, "7.2. Những chức năng đã hoàn thành")
    for t in ["Đặt vé + VietQR + vé QR", "Age-gate YOLO/OCR/QR", "Admin + soát vé", "Mobile Expo", "Đánh giá train-4"]:
        para(doc, "– " + t)
    h2(doc, "7.3. Những hạn chế")
    para(doc, "Kiểm thử tự động, chi phí/tài nguyên AI, chống giả mạo ảnh còn hạn chế.")
    h2(doc, "7.4. Hướng phát triển trong tương lai")
    for t in ["Anti-spoof/quality score", "ONNX/TensorRT", "Vitest/Playwright + APM", "Domain chung cho cookie", "Đa rạp/đa cổng thanh toán"]:
        para(doc, "– " + t)


def back_matter(doc):
    page_break(doc)
    h1_front(doc, "Tài liệu tham khảo")
    for r in [
        "[1] Ultralytics YOLO Docs – https://docs.ultralytics.com/",
        "[2] Roboflow – https://roboflow.com/",
        "[3] Redmon et al., You Only Look Once, CVPR 2016.",
        "[4] FastAPI – https://fastapi.tiangolo.com/",
        "[5] Next.js Docs – https://nextjs.org/docs",
        "[6] Express – https://expressjs.com/",
        "[7] MongoDB Manual – https://www.mongodb.com/docs/",
        "[8] Expo Docs – https://docs.expo.dev/",
        "[9] https://github.com/tranhaithien04/CINEWAVE",
        "[10] https://github.com/tranhaithien04/server-YOLO-CINEWAVE",
    ]:
        para(doc, r, first=Cm(0))

    page_break(doc)
    h1_front(doc, "Phụ lục A. Hướng dẫn sử dụng")
    h2(doc, "A.1. Khách hàng")
    para(doc, "Đăng ký/đăng nhập → chọn phim/suất/ghế → (CCCD nếu cần) → thanh toán → nhận vé QR.")
    h2(doc, "A.2. Nhân viên")
    para(doc, "Đăng nhập STAFF → quét/nhập mã → check-in.")
    h2(doc, "A.3. Quản trị")
    para(doc, "Đăng nhập ADMIN → quản lý phim/suất/phòng/user/báo cáo/audit.")

    page_break(doc)
    h1_front(doc, "Phụ lục B. Hướng dẫn cài đặt")
    h2(doc, "B.1. Clone và chạy YOLO server")
    code(
        doc,
        """
git clone https://github.com/tranhaithien04/server-YOLO-CINEWAVE.git
cd server-YOLO-CINEWAVE
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
""",
    )
    h2(doc, "B.2. Backend / Frontend / Mobile")
    para(doc, "Clone CINEWAVE; cấu hình .env (MONGODB_URI, JWT, AI_SERVICE_URL=http://localhost:8000); npm ci && npm run dev tương ứng từng app. Xem DEPLOY.md.")

    page_break(doc)
    h1_front(doc, "Phụ lục C. Một số đoạn mã nguồn quan trọng")
    h2(doc, "C.1. CLASS_NAMES trên server YOLO")
    code(
        doc,
        """
CLASS_NAMES = [
    "current_place", "dob", "expire_date", "gender",
    "id", "name", "nationality", "origin_place", "qr",
]
""",
    )
    h2(doc, "C.2. Age-verification")
    para(doc, "Backend nhận multipart CCCD, gọi AI /analyze, tính tuổi theo rating & ngày chiếu, lưu audit, purge ảnh tạm TTL.")

    page_break(doc)
    h1_front(doc, "Phụ lục D. Bộ dữ liệu và kết quả kiểm thử")
    para(doc, "Tổng hợp split 1.687 ảnh, augmentation 4.315 ảnh, chỉ số train-4 và các hình PR/confusion đã trình bày ở Chương 5–6.")


def _find_marker_range(doc, marker: str):
    find = doc.Content.Find
    find.ClearFormatting()
    find.Text = marker
    find.Forward = True
    find.Wrap = 0  # wdFindStop
    if find.Execute():
        return find.Parent
    # fallback scan
    for i in range(1, int(doc.Paragraphs.Count) + 1):
        p = doc.Paragraphs(i)
        if marker in p.Range.Text:
            return p.Range
    return None


def _replace_marker_with_toc(doc, marker: str, *, kind: str):
    """kind: main | tables | figures"""
    rng = _find_marker_range(doc, marker)
    if rng is None:
        print("Marker not found:", marker)
        return
    rng.Text = ""
    if kind == "main":
        # Heading 1..3, hyperlinks, page numbers, dotted leaders
        doc.TablesOfContents.Add(
            Range=rng,
            UseHeadingStyles=True,
            UpperHeadingLevel=1,
            LowerHeadingLevel=3,
            UseHyperlinks=True,
            IncludePageNumbers=True,
            RightAlignPageNumbers=True,
        )
    elif kind == "figures":
        # Build list from captions starting with "Hình "
        _build_caption_lof(doc, rng, prefix="Hình ")
    else:
        _build_caption_lof(doc, rng, prefix="Bảng ")


def _build_caption_lof(doc, rng, *, prefix: str):
    """Tao danh muc hinh/bang kem so trang bang cach quet caption trong tai lieu."""
    entries = []
    for i in range(1, int(doc.Paragraphs.Count) + 1):
        p = doc.Paragraphs(i)
        text = p.Range.Text.replace("\r", "").replace("\x07", "").strip()
        # strip accidental SEQ leftovers
        if "SEQ " in text:
            text = text.split("SEQ ")[0].strip()
        if text.startswith(prefix) and any(ch.isdigit() for ch in text[:20]):
            try:
                page = int(p.Range.Information(3))  # wdActiveEndPageNumber
            except Exception:
                page = 0
            entries.append((text, page))
    # Write entries into range
    lines = []
    for text, page in entries:
        # avoid listing the LOF heading itself
        if text in ("Hình", "Bảng"):
            continue
        lines.append(f"{text}\t{page}")
    rng.Text = ("\n".join(lines) + "\n") if lines else "(Chưa có mục)\n"
    # Tab leader dots
    try:
        rng.ParagraphFormat.TabStops.Add(Position=word_cm_to_points(14), Alignment=2, Leader=1)
    except Exception:
        pass


def word_cm_to_points(cm: float) -> float:
    return cm * 28.3464567


def update_fields_with_word(path: Path):
    """Cap nhat TOC/PAGEREF/PAGE trong Word. Can dong file neu dang mo."""
    try:
        import win32com.client  # type: ignore
    except Exception as exc:
        print("Skip Word update (pywin32):", exc)
        return False
    word = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        try:
            word.AutomationSecurity = 1  # msoAutomationSecurityForceDisable
        except Exception:
            pass
        doc = word.Documents.Open(str(path), ConfirmConversions=False, ReadOnly=False, AddToRecentFiles=False)
        # Update all fields including TOC and PAGEREF
        for _ in range(3):
            doc.Fields.Update()
            try:
                for i in range(1, int(doc.TablesOfContents.Count) + 1):
                    doc.TablesOfContents(i).Update()
            except Exception:
                pass
            doc.Repaginate()
        doc.Save()
        doc.Close(False)
        print("Word fields updated:", path)
        return True
    except Exception as exc:
        print("Word update failed:", exc)
        return False
    finally:
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass


def build(*, update_word: bool = True):
    CAPTION_FIGS.clear()
    CAPTION_TBLS.clear()
    LOF_ANCHORS.clear()
    CHAPTER["n"] = 0
    FIG_COUNTER["n"] = 0
    TBL_COUNTER["n"] = 0

    doc = Document()
    setup_styles(doc)

    # ===== Section 1: covers – no page numbers =====
    setup_page(doc.sections[0])
    add_footer_page_number(doc.sections[0], show=False)
    covers(doc)

    # ===== Section 2: front matter – Roman =====
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec2)
    _set_page_num_type(sec2, start=1, fmt="lowerRoman")
    add_footer_page_number(sec2, show=True)
    front_matter(doc)

    # ===== Section 3: main chapters – Arabic from 1 =====
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec3)
    _set_page_num_type(sec3, start=1, fmt="decimal")
    add_footer_page_number(sec3, show=True)

    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    chapter7(doc)
    back_matter(doc)

    # Fill danh muc hinh/bang with PAGEREF after all captions known
    if "tables" in LOF_ANCHORS:
        _fill_lof_paragraph(LOF_ANCHORS["tables"], CAPTION_TBLS)
    if "figures" in LOF_ANCHORS:
        _fill_lof_paragraph(LOF_ANCHORS["figures"], CAPTION_FIGS)

    doc.save(str(OUT))
    print("Wrote", OUT)
    print(f"Captions: {len(CAPTION_FIGS)} figures, {len(CAPTION_TBLS)} tables")
    if update_word:
        update_fields_with_word(OUT.resolve())


if __name__ == "__main__":
    import sys
    update = "--no-word" not in sys.argv
    build(update_word=update)
