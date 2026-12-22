#!/usr/bin/env python3
"""
Build Ahmed Mahmoud's one-page CV as an ATS-readable PDF.

Design follows the palette and type of https://svfear.github.io (v3.css / ui.css):
canvas #0a0a0a inverted for print, red #c0392b accents, Share Tech Mono labels,
Rajdhani display headings, Inter-equivalent body (Liberation Sans, since Inter
ships as a variable font that reportlab cannot instance).

Constraints this file exists to hold:
  - one page, A4
  - single column, no tables, no graphics that carry information
  - real text layer, real link annotations, real PDF metadata
  - dates in a parseable form ("Dec 2026 - Present")
  - no unresolved placeholders. The phone, the bug bounty line and the TCM course
    were settled on 22 December 2026; see the notes at each site below.
  - no education section, at his request. Do not add one back.

Usage:  python3 tools/build-resume.py [output.pdf]
"""

import os
import sys
import time

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether,
                                PageTemplate, Paragraph, Spacer)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = [os.path.join(HERE, "fonts"), os.path.join(HERE, "..", "cv", "fonts"),
             "/downloads/cv/fonts"]
SYS_FONTS = "/usr/share/fonts/truetype/liberation"

# ---------------------------------------------------------------- palette
INK = HexColor("#111111")       # body
INK_SOFT = HexColor("#2b2b2b")
RED = HexColor("#c0392b")       # --sv-color-red
RED_BRIGHT = HexColor("#e74c3c")
MUTED = HexColor("#6b6b6b")     # print equivalent of --sv-color-text-subtle
RULE = HexColor("#d9d9d9")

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


# The two display faces are the site's own (Rajdhani, Share Tech Mono). If they are
# not next to this script, fall back to the system faces so the build still works.
_display = _try("Rajdhani-SemiBold.ttf")
_display_bold = _try("Rajdhani-Bold.ttf")
_mono = _try("ShareTechMono-Regular.ttf")
if not (_display and _display_bold and _mono):
    print("warning: display fonts missing, falling back to Liberation faces. "
          "Put Rajdhani-SemiBold.ttf, Rajdhani-Bold.ttf and ShareTechMono-Regular.ttf "
          "in a fonts/ directory beside this script.")
    _display = _display or os.path.join(SYS_FONTS, "LiberationSans-Regular.ttf")
    _display_bold = _display_bold or os.path.join(SYS_FONTS, "LiberationSans-Bold.ttf")
    _mono = _mono or os.path.join(SYS_FONTS, "LiberationMono-Regular.ttf")

pdfmetrics.registerFont(TTFont("Display", _display))
pdfmetrics.registerFont(TTFont("Display-Bold", _display_bold))
pdfmetrics.registerFont(TTFont("Mono", _mono))
pdfmetrics.registerFont(TTFont("Body", os.path.join(SYS_FONTS, "LiberationSans-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Body-Bold", os.path.join(SYS_FONTS, "LiberationSans-Bold.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold",
                              italic="Body", boldItalic="Body-Bold")

# ---------------------------------------------------------------- styles
BODY_SIZE = 8.3
LEAD = 9.9

name = ParagraphStyle("name", fontName="Display-Bold", fontSize=19.5, leading=20.5,
                      textColor=INK, spaceAfter=1)
role = ParagraphStyle("role", fontName="Mono", fontSize=9, leading=11,
                      textColor=RED, spaceAfter=2.5)
contact = ParagraphStyle("contact", fontName="Mono", fontSize=7.2, leading=10.6,
                         textColor=MUTED, alignment=TA_LEFT)
section = ParagraphStyle("section", fontName="Display-Bold", fontSize=9.8, leading=10.6,
                         textColor=RED, spaceBefore=7.0, spaceAfter=1.6)
entry = ParagraphStyle("entry", fontName="Body", fontSize=8.6, leading=10.2,
                       textColor=INK, spaceBefore=1.8, spaceAfter=0.6)
bullet = ParagraphStyle("bullet", fontName="Body", fontSize=BODY_SIZE, leading=LEAD,
                        textColor=INK_SOFT, leftIndent=9, bulletIndent=0,
                        spaceBefore=0, spaceAfter=0.4)
plain = ParagraphStyle("plain", parent=bullet, leftIndent=0, bulletIndent=0)


def mono(txt, color="#6b6b6b", size=7.2):
    return '<font name="Mono" size="%s" color="%s">%s</font>' % (size, color, txt)


def link(url, txt, color="#c0392b", size=7.2):
    return '<a href="%s"><font name="Mono" size="%s" color="%s">%s</font></a>' % (
        url, size, color, txt)


class Rule(Flowable):
    """Hairline section rule. Decoration only, carries no information."""

    def __init__(self, width, color=RULE, thickness=0.6, space_before=4):
        Flowable.__init__(self)
        self.width = width
        self.color = color
        self.thickness = thickness
        self.space_before = space_before

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        return (availWidth, self.thickness + self.space_before)

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, 0, self.width, 0)


# ---------------------------------------------------------------- content
# Phone: settled 22 December 2026. This is the number printed on the CV he sent,
# not the one on his verified profile. If he ever changes it, change this string.
PHONE = "+20 120 110 5660"

EMAIL = "ahmedmahmou5577@gmail.com"
PORTFOLIO = "https://svfear.github.io/"
GITHUB = "https://github.com/svfear"
LINKEDIN = "https://www.linkedin.com/in/ahmed-mahmoud-svfear4036742bb/"
HTB_PROFILE = ("https://profile.hackthebox.com/profile/"
               "019c50c2-1b66-726c-9c02-517ea6343702")
REPORTS = "https://svfear.github.io/reports.html"
REPORT_PDF = "https://svfear.github.io/unauthenticated-rce-to-root-report.pdf"
NETPROBE_PYPI = "https://pypi.org/project/netprobe-scanner/"
NETPROBE_REPO = "https://github.com/svfear/NetProbe"
INTENT = "https://svfear.github.io/intent-attack-surface-writeup.html"
WRITEUPS = "https://svfear.github.io/writeups.html"
ADMIN_WU = "https://svfear.github.io/administrator-htb-writeup.html"
CAT_WU = "https://svfear.github.io/cat-htb-writeup.html"
VARIATYPE_WU = "https://svfear.github.io/variatype-htb-writeup.html"
SMARTHIRE_WU = "https://svfear.github.io/smarthire-htb-writeup.html"
VERIFY = "https://associate.traztech.ca/verify/TT-ASSOC-2026-0051"

story = []

# ---- header
story.append(Paragraph("AHMED MAHMOUD", name))
story.append(Paragraph("OFFENSIVE SECURITY ASSOCIATE | PENETRATION TESTER", role))
story.append(Paragraph(
    "Alexandria, Egypt  |  Open to remote, hybrid, on-site and relocation  |  "
    + PHONE + "  |  " + EMAIL, contact))
story.append(Paragraph(
    "Portfolio " + link(PORTFOLIO, "svfear.github.io")
    + "  |  GitHub " + link(GITHUB, "github.com/svfear")
    + "  |  " + link(LINKEDIN, "LinkedIn")
    + "  |  " + link(HTB_PROFILE, "Hack The Box"), contact))
story.append(Rule(0, INK, 1.2, 7))

# ---- summary
story.append(Paragraph("PROFESSIONAL SUMMARY", section))
story.append(Paragraph(
    "Early-career offensive security associate and penetration tester: Associate at TrazTech "
    "(independent contractor) and former Offensive Security Engineer Intern at ExploitUs, with "
    "hands-on web application, network and Active Directory exploitation, Android reverse "
    "engineering and custom Python PoC development. Author of netprobe-scanner, an asynchronous "
    "Python port scanner published on PyPI. Published a complete penetration test report, from "
    "scoping through a remediation roadmap, for a simulated engagement against an isolated lab "
    "target. Hack The Box Master rank, level 61, 18 machines; CPTS and CWES learning paths "
    "completed, exams pending.", plain))

# ---- experience
story.append(Paragraph("PROFESSIONAL EXPERIENCE", section))
story.append(Paragraph(
    "<b>Associate: Offensive Security</b> | TrazTech | Independent Contractor, Remote | "
    + mono("Dec 2026 - Present"), entry))
story.append(Paragraph(
    "Independent contractor in the TrazTech Associate Network; project-based assignments are "
    "governed by defined scopes and accepted Work Orders.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Relevant areas: web, network and infrastructure penetration testing; Active Directory "
    "assessment and attack-path analysis; vulnerability research, exploitability analysis and "
    "PoC development.", bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>Offensive Security Engineer Intern</b> | ExploitUs | " + mono("Jul 2026 - Aug 2026"), entry))
story.append(Paragraph(
    "Researched web and mobile vulnerabilities and validated their exploitability.",
    bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Contributed specifications to four offensive security labs and developed custom Python "
    "proof-of-concept scripts.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Took part in technical discussions and tracked deliverables in Taiga.",
    bullet, bulletText="\u2022"))

# Bug bounty line: settled 22 December 2026. Intigriti, since 2023. This replaces
# the "Since 2019, HackerOne and Intigriti" line in the old live resume.pdf.
story.append(Paragraph(
    "<b>Bug Bounty Research</b> | Independent | Intigriti | " + mono("Since 2023"), entry))
story.append(Paragraph(
    "Research web application vulnerabilities on bug bounty programs and write reproducible "
    "reports with remediation guidance.", bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>Cybersecurity Intern (GRC)</b> | Vosyn AI, Remote | " + mono("Jun 2025 - Sep 2025"), entry))
story.append(Paragraph(
    "Assessed the company's WordPress environment using a 35-question security audit and "
    "delivered prioritized remediation recommendations.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Supported ISO 27001 and NIST Cybersecurity Framework alignment and produced security "
    "documentation.", bullet, bulletText="\u2022"))

# ---- projects
story.append(Paragraph("SELECTED OFFENSIVE SECURITY PROJECTS", section))
story.append(Paragraph(
    "<b>Penetration Test Report: Internal Web Application</b> | Published in full | "
    + mono("22 December 2026") + " | " + link(REPORTS, "svfear.github.io/reports.html"), entry))
story.append(Paragraph(
    "Ran a scoped engagement end to end against an isolated lab target: scope and rules of "
    "engagement, enumeration, exploitation, and a nine-page report.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Two findings: unauthenticated file upload leading to remote code execution, Critical, "
    "CVSS 3.1 9.8; and SUID systemctl privilege escalation to root, High, 7.8.",
    bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Each finding set out as description, evidence, criteria, impact and recommendation, judged "
    "against CWE and OWASP ASVS, closing with a remediation roadmap ordered by what breaks the "
    "attack chain first.", bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>NetProbe</b> | Asynchronous Python port scanner, netprobe-scanner 1.1.4 on PyPI | "
    + link(NETPROBE_PYPI, "pypi.org/project/netprobe-scanner"), entry))
story.append(Paragraph(
    "TCP connect and SYN scanning, UDP scanning without elevated privileges, TLS certificate "
    "inspection, adaptive timeouts and rate limiting, with text, JSON, CSV and HTML output from "
    "one run.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Four-stage service detection driven by 39 YAML signatures with confidence scores, so adding "
    "a service is a data edit rather than a code change.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Published an honest Nmap benchmark: NetProbe fingerprinted a four-port target faster "
    "(3.7 s vs 19.4 s) but named 1 of 4 services where Nmap named all 4, and Nmap was faster on a "
    "full 65,535-port sweep (8.3 s vs 18.1 s).", bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>Android Intent Attack Surface and Reverse Engineering</b> | Hextree, 28 labs | "
    + link(INTENT, "write-ups"), entry))
story.append(Paragraph(
    "17 intent-security and 11 reverse-engineering labs: exploited exported components, implicit "
    "intents, deep links and PendingIntents with adb and JADX; recovered an API key from string "
    "resources and a key from a native library.", bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>Active Directory Attack Chain</b> | HTB Administrator (lab) | "
    + link(ADMIN_WU, "write-up"), entry))
story.append(Paragraph(
    "Enumerated with BloodHound, abused GenericAll and GenericWrite ACLs, ran a targeted "
    "Kerberoast, cracked hashes offline and used DCSync to escalate to domain admin.",
    bullet, bulletText="\u2022"))

story.append(Paragraph(
    "<b>Web Application Exploitation</b> | HTB Cat and Variatype (lab) | "
    + link(CAT_WU, "write-ups"), entry))
story.append(Paragraph(
    "Cat: recovered source from an exposed .git repository, audited it, then chained SQL "
    "injection and stored XSS in a local Gitea instance to root. Variatype: recovered Git "
    "history, exploited CVE-2025-66034 (fontTools) and escalated through a sudo script.",
    bullet, bulletText="\u2022"))

# Fourth machine. Per the build instruction this is the first thing to cut if the
# page overflows, so it is a single switch.
INCLUDE_SMARTHIRE = True
if INCLUDE_SMARTHIRE:
    story.append(Paragraph(
        "<b>MLflow to Root</b> | HTB SmartHire (lab) " + link(SMARTHIRE_WU, "write-up"), entry))
    story.append(Paragraph(
        "Subdomain discovery, default credentials on an exposed MLflow service, CVE-2024-37054 "
        "deserialization and a sudo misconfiguration to root.", bullet, bulletText="\u2022"))

# ---- skills
story.append(Paragraph("TECHNICAL SKILLS", section))
for label, value in [
    ("Offensive Security", "Web, network and Active Directory penetration testing; exploitability "
                           "validation; vulnerability research"),
    ("Web", "SQL injection, stored XSS, LFI; Burp Suite, ffuf, Gobuster, SQLMap"),
    ("Active Directory", "Kerberoasting, AS-REP roasting, Pass-the-Hash, DCSync; BloodHound, "
                         "Impacket, Evil-WinRM, Hashcat, John the Ripper"),
    ("Network and Infrastructure", "Nmap, Wireshark; TCP, UDP and TLS analysis"),
    ("Android Reverse Engineering", "Static analysis, APK reverse engineering, intent attack "
                                    "surface; JADX, adb"),
    ("Programming and Tooling", "Python (custom PoC scripts; NetProbe, an asynchronous scanner), "
                                "Bash"),
    ("Standards and Reporting", "OWASP Top 10, PTES, MITRE ATT&amp;CK, ISO 27001, NIST CSF; technical "
                                "write-ups, remediation recommendations"),
    ("Languages", "Arabic (native), English (C1, professional), German (A2)"),
]:
    story.append(Paragraph("<b>%s:</b> %s" % (label, value), plain))

# ---- credentials
story.append(Paragraph("PROFESSIONAL DEVELOPMENT AND TRAINING", section))
story.append(Paragraph(
    "TrazTech Associate credential, Offensive Security: TT-ASSOC-2026-0051, issued 10 December "
    "2026, verified by TrazTech Inc. " + link(VERIFY, "associate.traztech.ca/verify/TT-ASSOC-2026-0051"),
    bullet, bulletText="\u2022"))
story.append(Paragraph(
    "Hack The Box: Master rank, level 61, 18 machines.", bullet, bulletText="\u2022"))
story.append(Paragraph(
    "HTB Academy: CPTS and CWES learning paths | Completed, exams pending.",
    bullet, bulletText="\u2022"))
# TCM Security Android course: removed 22 December 2026, nothing verifies it.
# Reinstate only with a certificate and a date, as its own bullet here.


# ---------------------------------------------------------------- document
def build(out_path):
    os.environ["SOURCE_DATE_EPOCH"] = str(int(time.time()))
    doc = BaseDocTemplate(
        out_path, pagesize=A4,
        leftMargin=14 * mm, rightMargin=14 * mm,
        topMargin=10 * mm, bottomMargin=9 * mm,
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
    doc.build(story)
    return doc


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "Ahmed_Mahmoud_CV.pdf"
    doc = build(out)
    print("wrote %s, pages=%d" % (out, doc.page))
    if doc.page != 1:
        print("WARNING: %d pages. Cut the SmartHire block (INCLUDE_SMARTHIRE = True), "
              "then the bug bounty entry, then the TCM line." % doc.page)
        sys.exit(2)
