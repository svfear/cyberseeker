#!/usr/bin/env python3
"""
Build the Word version of Ahmed Mahmoud's CV.

This file contains no content of its own. It imports BLOCKS from
tools/build-resume.py, the same data the PDF is rendered from, and lays it out
with python-docx, so the two files cannot drift apart. Edit the words in
build-resume.py and rebuild both.

The Word file uses Calibri rather than IBM Plex Sans. Plex is embedded in the
PDF, but Word needs the font installed on the machine that opens the file, and
Calibri is present on every Windows and macOS Office install. The sizes, the
weight ladder, the right aligned dates, the red section labels and the hairline
rules are carried over, so it reads as the same document.

Usage:  python3 tools/build-resume-docx.py [output.docx]
"""

import os
import sys

import docx
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "build_resume", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "build-resume.py"))
_br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_br)
BLOCKS = _br.BLOCKS

FONT = "Calibri"
INK = RGBColor(0x14, 0x14, 0x14)
INK_SOFT = RGBColor(0x33, 0x33, 0x33)
MUTED = RGBColor(0x5F, 0x5F, 0x5F)
RED = RGBColor(0xC0, 0x39, 0x2B)
RULE = "CCCCCC"

NAME_SIZE = 20.0
ROLE_SIZE = 9.2
CONTACT_SIZE = 8.0
SECTION_SIZE = 7.9
TITLE_SIZE = 9.5
BODY_SIZE = 9.0
DATE_SIZE = 8.4
SKILL_COL_MM = 46          # 130 pt label column
BULLET_INDENT_MM = 4       # 11 pt hanging indent


def _spacing(run, twips):
    """Letter spacing, the DOCX equivalent of the PDF's setCharSpace."""
    rPr = run._element.get_or_add_rPr()
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:val"), str(twips))
    rPr.append(sp)


def _bottom_border(paragraph, color=RULE, size_eighth=4, space=2):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size_eighth))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    pPr.append(pbdr)


def _keep_next(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    k = OxmlElement("w:keepNext")
    pPr.append(k)


def add_run(paragraph, text, size, color=INK, bold=False, font=FONT):
    r = paragraph.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.bold = bold
    # make sure the font is applied to every script, not just latin
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), font)
    return r


def add_hyperlink(paragraph, url, text, size, color=MUTED, bold=False):
    part = paragraph.part
    r_id = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    rPr.append(rFonts)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "%02X%02X%02X" % (color[0], color[1], color[2])
          if not isinstance(color, str) else color)
    rPr.append(c)
    if bold:
        rPr.append(OxmlElement("w:b"))
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rPr.append(sz)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "none")
    rPr.append(u)
    run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    hl.append(run)
    paragraph._p.append(hl)


def add_parts(paragraph, parts, size, color=INK_SOFT):
    for p in parts:
        if p[0] == "t":
            add_run(paragraph, p[1], size, color)
        elif p[0] == "b":
            add_run(paragraph, p[1], size, INK, bold=True)
        elif p[0] == "l":
            add_hyperlink(paragraph, p[2], p[1], size - 0.9)
        elif p[0] == "n":
            # header nav link: bold black, named, URL only in the annotation
            add_hyperlink(paragraph, p[2], p[1], size, INK, bold=True)
        else:
            raise ValueError("unknown part %r" % (p,))


def tight(paragraph, before=0, after=0, line=None):
    """line is an exact leading in points, matching the PDF's 11.8 pt at 9 pt
    rather than a multiple, which Calibri would blow up to about 13.6 pt."""
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line:
        pf.line_spacing = Pt(line)
    return paragraph


def build(out_path):
    doc = docx.Document()

    # base style
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_SIZE)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = Mm(15)
    sec.right_margin = Mm(15)
    sec.top_margin = Mm(9)
    sec.bottom_margin = Mm(9)
    content_w = Mm(180)

    doc.core_properties.title = "Ahmed Mahmoud - Offensive Security Associate"
    doc.core_properties.author = "Ahmed Mahmoud"
    doc.core_properties.subject = "CV"

    for block in BLOCKS:
        kind = block[0]
        if kind == "name":
            p = doc.add_paragraph()
            add_run(p, block[1], NAME_SIZE, INK, bold=True)
            tight(p, 0, 0)
        elif kind == "title":
            p = doc.add_paragraph()
            r = add_run(p, block[1], ROLE_SIZE, RGBColor(0x2B, 0x2B, 0x2B))
            _spacing(r, 8)
            tight(p, 1.8, 0)
        elif kind == "line":
            p = doc.add_paragraph()
            add_parts(p, block[1], CONTACT_SIZE, MUTED)
            tight(p, 0, 0, line=11.2)
        elif kind == "rule":
            p = doc.add_paragraph()
            add_run(p, "", 1, INK)
            _bottom_border(p, "C0392B", 10, 1)
            tight(p, 3, 0)
        elif kind == "section":
            p = doc.add_paragraph()
            r = add_run(p, block[1].upper(), SECTION_SIZE, RED, bold=True)
            _spacing(r, 18)
            _bottom_border(p, RULE, 4, 2)
            _keep_next(p)
            tight(p, 5.4, 2.0)
        elif kind == "para":
            p = doc.add_paragraph()
            add_parts(p, block[1], BODY_SIZE, INK_SOFT)
            tight(p, 0, 0, line=11.8)
        elif kind == "entry":
            _, parts, date, bullets = block
            p = doc.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(content_w,
                                                      WD_TAB_ALIGNMENT.RIGHT)
            add_parts(p, parts, TITLE_SIZE, INK_SOFT)
            if date:
                add_run(p, "\t", TITLE_SIZE, INK)
                add_run(p, date, DATE_SIZE, MUTED)
            _keep_next(p)
            tight(p, 2.6, 0.6)
            for b in bullets:
                bp = doc.add_paragraph()
                pf = bp.paragraph_format
                pf.left_indent = Mm(BULLET_INDENT_MM)
                pf.first_line_indent = Mm(-BULLET_INDENT_MM)
                pf.tab_stops.add_tab_stop(Mm(BULLET_INDENT_MM))
                add_run(bp, "\u2022\t", BODY_SIZE, INK_SOFT)
                add_parts(bp, b, BODY_SIZE, INK_SOFT)
                tight(bp, 0, 0.5, line=11.8)
        elif kind == "skills":
            for label, value in block[1]:
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.left_indent = Mm(SKILL_COL_MM)
                pf.first_line_indent = Mm(-SKILL_COL_MM)
                pf.tab_stops.add_tab_stop(Mm(SKILL_COL_MM))
                add_run(p, label, BODY_SIZE, INK, bold=True)
                add_run(p, "\t", BODY_SIZE, INK)
                add_parts(p, value, BODY_SIZE, INK_SOFT)
                tight(p, 0, 0.8, line=11.8)
        elif kind == "bullets":
            for b in block[1]:
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.left_indent = Mm(BULLET_INDENT_MM)
                pf.first_line_indent = Mm(-BULLET_INDENT_MM)
                pf.tab_stops.add_tab_stop(Mm(BULLET_INDENT_MM))
                add_run(p, "\u2022\t", BODY_SIZE, INK_SOFT)
                add_parts(p, b, BODY_SIZE, INK_SOFT)
                tight(p, 0, 0.5, line=11.8)
        else:
            raise ValueError("unknown block %r" % (kind,))

    doc.save(out_path)
    return doc


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "Ahmed_Mahmoud_CV.docx"
    build(out)
    print("wrote %s" % out)
