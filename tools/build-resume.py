#!/usr/bin/env python3
"""
Build Ahmed Mahmoud's CV: the content model, and the PDF renderer.

The content lives in BLOCKS at the bottom of this file as plain data. The PDF
renderer below reads it, and tools/build-resume-docx.py imports the same BLOCKS
and renders the Word file from it, so the two cannot drift apart. Change the
words in one place only.

Design, rewritten 24 December 2026. The previous build dressed the CV in the
website's display faces: Rajdhani for the name and section labels, Share Tech
Mono for the role line, the dates and every link. On screen that reads as a
portfolio; on paper a monospaced date column reads as code and a squared
condensed face reads as a game HUD. Body text also ran at 8.3 pt across a
516 pt measure, up to 140 characters to the line.

What this build does instead:
  - one text face, IBM Plex Sans (OFL, in fonts/): regular for body, medium for
    the role line, semibold for the name, entry titles and section labels
  - hierarchy from size, weight and space, not from a second typeface
  - one accent colour, the site's red, used only on the header rule and the
    section labels, so a black and white print keeps the structure
  - dates right aligned on the entry line, job title and employer on the left
  - skills as a fixed label column, so the rows line up and a wrapped value
    still belongs to its label

Constraints this file exists to hold:
  - one page, A4
  - body no smaller than 9 pt, leading no tighter than 1.3. If content
    overflows, cut a bullet, not the type.
  - single column, no tables, no graphics that carry information
  - real text layer, real link annotations, real PDF metadata
  - the header prints portfolio, GitHub and LinkedIn as real URLs so a parser
    that only reads glyphs still finds them; links inside the body are one
    word ("reports", "PyPI", "write-up") at his request
  - dates in a parseable form ("Dec 2026 - Present")
  - hyphens only, no en or em dashes anywhere
  - no education section, at his request. Do not add one back.
  - the ExploitUs line carries no count of labs: under NDA, settled 24 December
    2026. Do not put a number back on it.
  - TrazTech: never imply a completed client Work Order. He has none.
  - CPTS and CWES are learning paths completed with examinations not taken.
    Never present them as certifications.

Usage:  python3 tools/build-resume.py [output.pdf]
"""

import os
import sys
import time
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether,
                                PageTemplate, Paragraph)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = [os.path.join(HERE, "fonts"), os.path.join(HERE, "..", "cv", "fonts"),
             "/downloads/cv/fonts"]
SYS_FONTS = "/usr/share/fonts/truetype/liberation"

# ---------------------------------------------------------------- palette
INK = HexColor("#141414")        # name, entry titles
INK_SOFT = HexColor("#333333")   # body
MUTED = HexColor("#5f5f5f")      # contact line, dates, links
RED = HexColor("#c0392b")        # --sv-color-red, header rule and section labels
RULE = HexColor("#cccccc")       # section hairlines

# ---------------------------------------------------------------- fonts
def _font_path(name):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise SystemExit("font not found: %s (looked in %s)" % (name, FONT_DIRS))


def _try(name):
    try:
        return _font_path(name)
    except SystemExit:
        return None


_regular = _try("IBMPlexSans-Regular.ttf")
_medium = _try("IBMPlexSans-Medium.ttf")
_semibold = _try("IBMPlexSans-SemiBold.ttf")
if not (_regular and _medium and _semibold):
    print("warning: IBM Plex Sans missing, falling back to Liberation. Put "
          "IBMPlexSans-Regular.ttf, IBMPlexSans-Medium.ttf and "
          "IBMPlexSans-SemiBold.ttf in a fonts/ directory beside this script.")
    _regular = _regular or os.path.join(SYS_FONTS, "LiberationSans-Regular.ttf")
    _medium = _medium or os.path.join(SYS_FONTS, "LiberationSans-Regular.ttf")
    _semibold = _semibold or os.path.join(SYS_FONTS, "LiberationSans-Bold.ttf")

pdfmetrics.registerFont(TTFont("Body", _regular))
pdfmetrics.registerFont(TTFont("Medium", _medium))
pdfmetrics.registerFont(TTFont("SemiBold", _semibold))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="SemiBold",
                              italic="Body", boldItalic="SemiBold")

# ---------------------------------------------------------------- metrics
# 9 pt on 11.8 pt is 1.31 leading: the floor this file holds itself to.
BODY_SIZE = 9.0
BODY_LEAD = 11.8
NAME_SIZE = 20.0
ROLE_SIZE = 9.2
CONTACT_SIZE = 8.0
SECTION_SIZE = 7.9
TITLE_SIZE = 9.5
DATE_SIZE = 8.4
LINK_SIZE = TITLE_SIZE - 1.2
SKILL_COL = 130         # fixed label column in the skills block, points
SIDE_MM = 15
TOP_MM = 9
BOTTOM_MM = 9
ENTRY_GAP = 2.6         # space above an entry line
SECTION_BEFORE = 5.9
BULLET_AFTER = 0.7
SKILL_GAP = 1.6

name_style = ParagraphStyle("name", fontName="SemiBold", fontSize=NAME_SIZE,
                            leading=NAME_SIZE + 2, textColor=INK)
role_style = ParagraphStyle("role", fontName="Medium", fontSize=ROLE_SIZE,
                            leading=ROLE_SIZE + 3, textColor=HexColor("#2b2b2b"),
                            spaceBefore=1.8)
contact_style = ParagraphStyle("contact", fontName="Body", fontSize=CONTACT_SIZE,
                               leading=CONTACT_SIZE + 3.2, textColor=MUTED,
                               alignment=TA_LEFT)
entry_style = ParagraphStyle("entry", fontName="Body", fontSize=TITLE_SIZE,
                             leading=TITLE_SIZE + 2.4, textColor=INK)
bullet_style = ParagraphStyle("bullet", fontName="Body", fontSize=BODY_SIZE,
                              leading=BODY_LEAD, textColor=INK_SOFT,
                              leftIndent=BODY_SIZE * 1.2, bulletIndent=0,
                              spaceAfter=BULLET_AFTER, bulletFontName="Body",
                              bulletFontSize=BODY_SIZE)
plain_style = ParagraphStyle("plain", parent=bullet_style, leftIndent=0,
                             bulletIndent=0, spaceAfter=0)
skill_label_style = ParagraphStyle("skill_label", fontName="SemiBold",
                                   fontSize=BODY_SIZE, leading=BODY_LEAD,
                                   textColor=INK)
skill_value_style = ParagraphStyle("skill_value", fontName="Body",
                                   fontSize=BODY_SIZE, leading=BODY_LEAD,
                                   textColor=INK_SOFT)


def html(parts):
    """Content-model parts to the inline markup reportlab paragraphs take."""
    out = []
    for p in parts:
        if p[0] == "t":
            out.append(escape(p[1]))
        elif p[0] == "b":
            out.append("<font name='SemiBold'>%s</font>" % escape(p[1]))
        elif p[0] == "l":
            out.append('<a href="%s"><font color="#5f5f5f" size="%s">%s</font></a>'
                       % (p[2], LINK_SIZE, escape(p[1])))
        elif p[0] == "n":
            # nav link in the header: bold black, named, no printed URL
            out.append('<a href="%s"><font name="SemiBold" color="#141414" size="%s">'
                       '%s</font></a>' % (p[2], CONTACT_SIZE, escape(p[1])))
        else:
            raise ValueError("unknown part %r" % (p,))
    return "".join(out)


class Rule(Flowable):
    """Hairline. Decoration only, carries no information."""

    def __init__(self, color=RULE, thickness=0.5, space_before=0):
        Flowable.__init__(self)
        self.color = color
        self.thickness = thickness
        self.space_before = space_before

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        return (availWidth, self.thickness + self.space_before)

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, self.thickness / 2.0, self.width, self.thickness / 2.0)


class SectionHead(Flowable):
    """Label in small caps with letter spacing, then a hairline under it."""

    GAP = 3.3
    BELOW = 3.9

    def __init__(self, text):
        Flowable.__init__(self)
        self.text = text.upper()

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        self.height = SECTION_BEFORE + SECTION_SIZE + self.GAP + self.BELOW
        return (availWidth, self.height)

    def draw(self):
        c = self.canv
        base = self.BELOW + self.GAP
        t = c.beginText(0, base)
        t.setFont("SemiBold", SECTION_SIZE)
        t.setCharSpace(0.9)
        t.setFillColor(RED)
        t.textOut(self.text)
        c.drawText(t)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.5)
        c.line(0, self.BELOW, self.width, self.BELOW)


class EntryLine(Flowable):
    """Title and employer on the left, date flush right on the same baseline."""

    def __init__(self, left_html, date_text):
        self.p = Paragraph(left_html, entry_style)
        self.date = date_text

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        self.date_w = pdfmetrics.stringWidth(self.date, "Body", DATE_SIZE)
        self.reserve = self.date_w + 16
        w, h = self.p.wrap(availWidth - self.reserve, availHeight)
        self.ph = h
        self.height = h + ENTRY_GAP
        return (availWidth, self.height)

    def draw(self):
        self.p.drawOn(self.canv, 0, self.height - ENTRY_GAP - self.ph)
        if not self.date:
            return
        c = self.canv
        c.setFont("Body", DATE_SIZE)
        c.setFillColor(MUTED)
        # first-line baseline: paragraph top minus one leading, plus the
        # difference between the leading and the title size, plus the 0.7 pt
        # that puts the smaller date face on the same baseline as the title
        # face (measured from the render, not derived)
        base = self.height - ENTRY_GAP - entry_style.leading \
            + (entry_style.leading - TITLE_SIZE) / 2.0 + TITLE_SIZE * 0.06 + 0.7
        c.drawRightString(self.width, base, self.date)


class SkillRow(Flowable):
    """Label in a fixed column, value beside it. Two text blocks, not a table,
    so a parser reads label then value in the order a person reads them."""

    def __init__(self, label, value_html):
        self.label = Paragraph(label, skill_label_style)
        self.value = Paragraph(value_html, skill_value_style)
        w = pdfmetrics.stringWidth(label, "SemiBold", BODY_SIZE)
        if w > SKILL_COL - 6:
            print("warning: skill label %r is %.1f pt wide, column is %d"
                  % (label, w, SKILL_COL))

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        lw, lh = self.label.wrap(SKILL_COL - 6, availHeight)
        vw, vh = self.value.wrap(availWidth - SKILL_COL, availHeight)
        self.height = max(lh, vh) + SKILL_GAP
        return (availWidth, self.height)

    def draw(self):
        self.label.drawOn(self.canv, 0, self.height - SKILL_GAP - self.label.height)
        self.value.drawOn(self.canv, SKILL_COL,
                          self.height - SKILL_GAP - self.value.height)


def build_story():
    story = []
    for block in BLOCKS:
        kind = block[0]
        if kind == "name":
            story.append(Paragraph(escape(block[1]), name_style))
        elif kind == "title":
            story.append(Paragraph(escape(block[1]), role_style))
        elif kind == "line":
            story.append(Paragraph(html(block[1]), contact_style))
        elif kind == "rule":
            story.append(Rule(RED, 1.3, 7.0))
        elif kind == "section":
            story.append(SectionHead(block[1]))
        elif kind == "para":
            story.append(Paragraph(html(block[1]), plain_style))
        elif kind == "entry":
            _, parts, date, bullets = block
            blockflow = [EntryLine(html(parts), date)]
            blockflow += [Paragraph(html(b), bullet_style, bulletText="\u2022")
                          for b in bullets]
            story.append(KeepTogether(blockflow))
        elif kind == "skills":
            for label, value in block[1]:
                story.append(SkillRow(label, html(value)))
        elif kind == "bullets":
            for b in block[1]:
                story.append(Paragraph(html(b), bullet_style, bulletText="\u2022"))
        else:
            raise ValueError("unknown block %r" % (kind,))
    return story


def build(out_path):
    os.environ["SOURCE_DATE_EPOCH"] = str(int(time.time()))
    doc = BaseDocTemplate(
        out_path, pagesize=A4,
        leftMargin=SIDE_MM * mm, rightMargin=SIDE_MM * mm,
        topMargin=TOP_MM * mm, bottomMargin=BOTTOM_MM * mm,
        title="Ahmed Mahmoud - Offensive Security Associate",
        author="Ahmed Mahmoud",
        subject="CV",
        keywords="offensive security, penetration testing, vulnerability research, "
                 "Active Directory, Android, Python",
        creator="tools/build-resume.py",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cv", frames=[frame])])
    doc.build(build_story())
    return doc


# ---------------------------------------------------------------- content
PHONE = "+20 120 110 5660"
EMAIL = "ahmedmahmou5577@gmail.com"
PORTFOLIO = "https://svfear.github.io/"
GITHUB = "https://github.com/svfear"
LINKEDIN = "https://www.linkedin.com/in/ahmed-mahmoud-svfear4036742bb/"
HTB_PROFILE = ("https://profile.hackthebox.com/profile/"
               "019c50c2-1b66-726c-9c02-517ea6343702")
REPORTS = "https://svfear.github.io/reports.html"
NETPROBE_PYPI = "https://pypi.org/project/netprobe-scanner/"
INTENT = "https://svfear.github.io/intent-attack-surface-writeup.html"
WRITEUPS = "https://svfear.github.io/writeups.html"
VERIFY = "https://associate.traztech.ca/verify/TT-ASSOC-2026-0051"

# Headline: settled by him at 11:22 as "Offensive Security Engineer |
# Penetration Tester", on the strength of the ExploitUs Engineer internship. It
# is positioning, not a claim about the TrazTech role, which stays Associate,
# Offensive Security below. Swap this one string to change it.
TITLE = "OFFENSIVE SECURITY ENGINEER  |  PENETRATION TESTER"

BLOCKS = [
    ("name", "AHMED MAHMOUD"),
    ("title", TITLE),
    ("line", [("t", "Alexandria, Egypt  |  Open to remote roles worldwide  |  "
                     + PHONE + "  |  " + EMAIL)]),
    # Named links, at his request: Portfolio, LinkedIn, HTB, GitHub. The URLs
    # live in the link annotations, not in the text layer. See the ATS note in
    # CV-review.md: a parser gets the names, a human gets the click.
    ("line", [("n", "Portfolio", PORTFOLIO),
              ("t", "  |  "), ("n", "LinkedIn", LINKEDIN),
              ("t", "  |  "), ("n", "HTB", HTB_PROFILE),
              ("t", "  |  "), ("n", "GitHub", GITHUB)]),
    ("rule",),

    ("section", "Professional Summary"),
    # His words, 11:32, unchanged: a description of how he works, not a list of
    # projects. Do not rewrite this to name the report or NetProbe again.
    ("para", [("t",
        "Offensive security practitioner focused on web, network and Android application "
        "assessment. Works from scope and rules of engagement outward, reproducing every issue "
        "before reporting it, proving impact with evidence, and mapping findings to CWE and "
        "OWASP ASVS so the client's engineers can act on them. Comfortable across black-box and "
        "authenticated testing, Active Directory attack paths, and vulnerability research down "
        "to root cause. Currently extending the same method to LLM and AI attack surfaces.")]),

    ("section", "Professional Experience"),
    ("entry", [("b", "Associate, Offensive Security"),
               ("t", "  |  TrazTech, Independent Contractor, Remote")],
     "Dec 2026 - Present",
     [[("t", "Accepted into the TrazTech Associate Network, a contract consultant bench; "
              "work arrives as scoped Work Orders.")],
      [("t", "Focus areas: web, network and infrastructure penetration testing; Active "
              "Directory security assessment and attack-path analysis; vulnerability "
              "research, exploitability analysis and proof-of-concept development.")]]),

    # No count of labs on this line. Under NDA, settled 24 December 2026.
    ("entry", [("b", "Offensive Security Engineer Intern"), ("t", "  |  ExploitUs")],
     "Jul 2026 - Aug 2026",
     [[("t", "Researched web and mobile vulnerabilities and validated whether they were "
              "exploitable.")],
      [("t", "Wrote specifications for offensive security labs and researched public CVEs "
              "and their root causes.")],
      [("t", "Worked with developers in technical discussions and tracked deliverables in "
              "Taiga.")]]),

    ("entry", [("b", "Bug Bounty"), ("t", "  |  Independent, Intigriti")],
     "Since 2023",
     [[("t", "Black-box testing of web applications on Intigriti programs; reproducible "
              "reports with remediation guidance.")]]),

    ("entry", [("b", "GRC Intern"), ("t", "  |  Vosyn AI, Remote")],
     "Jun 2025 - Sep 2025",
     [[("t", "Audited a WordPress environment against a 35-question checklist and delivered "
              "a prioritized remediation list.")],
      [("t", "Supported ISO 27001 and NIST CSF alignment and produced the security "
              "documentation behind it.")]]),

    ("section", "Selected Technical Projects"),
    ("entry", [("b", "Internal Web Application Penetration Test Report"),
               ("t", "  |  Independent lab assessment  |  "),
               ("l", "reports", REPORTS)],
     "22 December 2026",
     [[("t", "Self-directed assessment against an isolated lab target: enumeration, "
              "exploitation and a nine-page report.")],
      [("t", "Unauthenticated file upload to remote code execution, Critical, CVSS 3.1 "
              "9.8; SUID systemctl escalation to root, High, 7.8.")],
      [("t", "Each finding documented with evidence, impact, CWE and OWASP ASVS mapping, "
              "and a remediation roadmap ordered by what breaks the attack chain first.")]]),

    ("entry", [("b", "NetProbe"), ("t", "  |  Asynchronous Python port scanner, "
                                          "netprobe-scanner 1.1.4 on PyPI  |  "),
               ("l", "PyPI", NETPROBE_PYPI)],
     "",
     [[("t", "TCP connect and SYN scanning, UDP scanning without elevated privileges, TLS "
              "certificate inspection, adaptive timeouts and rate limiting; text, JSON, CSV "
              "and HTML output from one run.")],
      [("t", "Four-stage service detection driven by 39 YAML signatures with confidence "
              "scores.")],
      [("t", "Benchmarked against Nmap and published as measured: faster on a four-port "
              "target (3.7 s vs 19.4 s) but identified 1 of 4 services where Nmap identified "
              "all four; Nmap faster on a full 65,535-port sweep (8.3 s vs 18.1 s).")]]),

    ("entry", [("b", "Android Application Security Research"),
               ("t", "  |  Hextree, 28 labs  |  "), ("l", "write-ups", INTENT)],
     "",
     [[("t", "17 intent-security and 11 reverse-engineering labs: manifest analysis, "
              "exported components, implicit intents, deep links and PendingIntents with ADB "
              "and JADX; recovered an API key from string resources and a key from a native "
              "library.")]]),

    ("entry", [("b", "Hack The Box Write-ups: Administrator, Cat, Variatype, SmartHire"),
               ("t", "  |  "), ("l", "write-ups", WRITEUPS)],
     "",
     [[("t", "Administrator: BloodHound enumeration, GenericAll and GenericWrite ACL abuse, "
              "Kerberoasting, hash cracking and DCSync to domain admin. Cat and Variatype: "
              ".git source recovery, SQL injection and stored XSS to root, CVE-2025-66034 "
              "through a sudo script. SmartHire: default MLflow credentials, CVE-2024-37054 "
              "deserialization and Linux privilege escalation.")]]),

    ("section", "Technical Skills"),
    ("skills", [
        ("Web and API Security",
         [("t", "SQL injection, stored XSS, LFI; Burp Suite, SQLMap, ffuf")]),
        ("Network Penetration Testing",
         [("t", "Nmap; TCP, UDP and TLS analysis")]),
        ("Active Directory Security",
         [("t", "Kerberoasting, DCSync, ACL abuse; BloodHound, Impacket, NetExec, "
                "Hashcat")]),
        ("Android Application Security",
         [("t", "Manifest analysis, exported components, intents, deep links, reverse "
                "engineering; JADX, ADB")]),
        ("Vulnerability Research",
         [("t", "Exploitability validation, CVE analysis, root-cause analysis")]),
        ("Python and Bash Automation",
         [("t", "Python (NetProbe, tooling), Bash")]),
        ("Methodology and Reporting",
         [("t", "OWASP Top 10, PTES, MITRE ATT&CK, CWE, CVSS, OWASP ASVS")]),
    ]),

    ("section", "Training and Credentials"),
    ("bullets", [
        [("t", "Hack The Box: Master rank, level 61, 18 machines, with write-ups published at "),
         ("l", "profile.hackthebox.com", HTB_PROFILE), ("t", ".")],
        [("t", "HTB Academy: CPTS and CWES learning paths completed, examinations not "
               "taken.")],
        [("t", "Hextree: Android application security training, 28 labs completed.")],
        [("t", "TrazTech Associate credential, Offensive Security: TT-ASSOC-2026-0051, issued "
               "10 December 2026 ("), ("l", "verify", VERIFY), ("t", ").")],
    ]),
]


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "Ahmed_Mahmoud_CV.pdf"
    doc = build(out)
    print("wrote %s, pages=%d" % (out, doc.page))
    if doc.page != 1:
        print("WARNING: %d pages at 9 pt on 11.8 pt. Cut a bullet, not the type."
              % doc.page)
        sys.exit(2)
