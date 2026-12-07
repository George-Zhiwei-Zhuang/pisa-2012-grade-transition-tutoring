#!/usr/bin/env python3
"""One-page mechanism memo, with every estimate read from the computed CSVs."""
from pathlib import Path
import csv
import html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[2]
SUP = ROOT / "supplement"


def read(name):
    with (SUP / "tables" / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def choose(rows, **keys):
    found = [r for r in rows if all(r[k] == v for k, v in keys.items())]
    assert len(found) == 1, keys
    return found[0]


def estimate(r):
    return f'{float(r["estimate"]):+.2f} [{float(r["ci_low"]):.2f}, {float(r["ci_high"]):.2f}]'


def plain(s):
    s = re.sub(r'<link href="([^"]+)">([^<]+)</link>', r'[\2](\1)', s)
    s = s.replace("<b>", "**").replace("</b>", "**").replace("<br/>", " ")
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def main():
    c = read("mechanism_contrasts")
    q = choose(c, comparison="within_region_RF", system="QCN", outcome="commercial")
    t = choose(c, comparison="within_region_RF", system="TAP", outcome="commercial")
    gap = choose(c, comparison="cross_region_RF", outcome="commercial")
    tutor = choose(c, comparison="within_region_RF", system="QCN", outcome="personal_tutor")
    family = choose(c, comparison="within_region_RF", system="QCN", outcome="family")
    relative_tutor = choose(c, comparison="cross_region_cross_outcome", outcome="commercial_minus_personal_tutor")
    relative_family = choose(c, comparison="cross_region_cross_outcome", outcome="commercial_minus_family")
    flows = read("mechanism_sample_flow")
    ns = [int(choose(flows, system=s, sample="common_three_items", month=str(m))["retained_n"])
          for s in ["QCN", "TAP"] for m in [8, 9]]
    title = "Why does commercial tutoring fall more in Shanghai?"
    subtitle = "PISA 2012 | August versus September 1996 births | v1.3.0 mechanism memo"
    intro = (
        "<b>What is estimated.</b> Reduced forms compare birth months separately in each region; "
        "the common A/C sample has valid answers for all three learning modes "
        f"(August/September N: Shanghai {ns[0]}/{ns[1]}, Taiwan {ns[2]}/{ns[3]}). "
        "No actual-grade filter is imposed. Modes overlap, and personal tutors can be paid or unpaid. "
        "This cross-section cannot observe an individual switching modes."
    )
    evidence = (
        f"<b>Evidence, in percentage points [nominal 95% CI].</b> Commercial participation changes by "
        f"{estimate(q)} in Shanghai and {estimate(t)} in Taiwan; the direct regional contrast is "
        f"{estimate(gap)}. Shanghai personal tutoring also falls, {estimate(tutor)}; family learning is "
        f"{estimate(family)}. Thus the pattern is not a decline confined to commercial classes, and "
        "imprecise estimates are not evidence of no change."
    )
    contrast = (
        "The regional contrast in <b>commercial minus personal tutoring</b> is "
        f"{estimate(relative_tutor)}: it cannot distinguish a commercial-specific decline from a wider "
        "change in learning outside the family. The corresponding <b>commercial minus family</b> contrast "
        f"is {estimate(relative_family)}. These are direct covariance-aware tests, not comparisons of stars. "
        "Exploratory Holm adjustment over the fixed 15-test family gives p = "
        f'{float(gap["p_holm_15"]):.3f}, {float(relative_tutor["p_holm_15"]):.3f}, and '
        f'{float(relative_family["p_holm_15"]):.3f} for these three regional contrasts, respectively.'
    )
    framework = (
        "<b>Simple decision rule.</b> Buy commercial tutoring when regular-learning benefits plus "
        "imminent-admission preparation benefits exceed money and time costs. Admission completion "
        "may reduce the preparation component. This does not estimate structural parameters."
    )
    matrix = [
        ["Explanation", "Prediction", "Current evidence", "Still missing"],
        ["Preparation ends",
         "Commercial falls more than other modes.",
         "Both regions compare a generally completed 2011 intake with an upcoming 2012 intake. "
         "Personal tutoring also falls in Shanghai.",
         "Exact survey date, accepted offer, route and tutoring content for each pupil."],
        ["Mode substitution",
         "Commercial falls while personal tutoring rises.",
         "No tutor-increase pattern in point estimates; the regional commercial-minus-tutor contrast is imprecise.",
         "A panel to observe individual moves; prices and provider supply."],
        ["Broad demand / time",
         "Several learning modes fall.",
         "Shanghai commercial and personal tutoring fall; family-learning change remains imprecise. "
         "Tutors and family are not placebos.",
         "Time use, curriculum, regular-study demands and costs."],
        ["Relative age / selection",
         "Age directly affects learning; transition changes who remains observed.",
         "Observed covariate balance and item-response bounds do not eliminate either channel.",
         "Follow movers, school leavers and pupils outside sampled schools."]
    ]
    timing = (
        "<b>Calendar check.</b> Shanghai's main PISA assessment was 13 April 2012; Taiwan began on "
        "19 March and reported one month of fieldwork, with the exact end date unverified "
        '(<link href="https://www.cnsaes.org.cn/homepage/html/SHPISA/PISA2012/10533.html">SH01</link>; '
        '<link href="https://www.ntsec.edu.tw/edison/pdf/3.pdf">TW01</link>). '
        "Both retained entrance examinations. Taiwan had earlier regional admission routes, but "
        "offered places are not actual takeup, and route shares at respondents' survey dates are unverified. "
        "The timeline supports a testable hypothesis, not a causal effect of a particular regulation."
    )
    selection = (
        "<b>Measurement and selection checks.</b> HISCED was recovered from the original OECD file with a unique, "
        "100% merge. Balance intervals do not prove comparability; ESCS is contemporaneous. "
        "Worst-case bounds cover missing answers inside the sampled A/C population, not missing schools "
        "or pupils outside the frame. Parent-education groups pass the stated feasibility screen; "
        "this release does not test subgroup tutoring effects."
    )
    next_data = (
        "<b>Best next evidence.</b> Prioritize a dated panel linking admission resolution to tutoring before "
        "and after transition, retaining movers and school leavers. Dated repeated cross-sections and "
        "verified regional admission changes may support a later design. No DID, school-track controls "
        "or PISA-score controls are added here."
    )
    footer = (
        "Inference: final student weight + 80 Fay BRR replicates (Fay 0.5); joint recomputation across outcomes, "
        "independent variance addition across regions. No new Wald estimates; different first stages need not "
        "refer to the same compliers. All v1.2.0 files and main results remain unchanged. "
        "Detailed estimates, first stages, sensitivity samples and source ledger accompany this memo."
    )
    navy = colors.HexColor("#17324D")
    teal = colors.HexColor("#007F83")
    style = ParagraphStyle("Body", fontName="Helvetica", fontSize=10.0, leading=13.3,
                           textColor=navy, alignment=TA_LEFT, spaceAfter=5.5)
    small = ParagraphStyle("Small", parent=style, fontSize=8.4, leading=10.8, spaceAfter=0)
    cell = ParagraphStyle("Cell", parent=style, fontSize=8.7, leading=11.4, spaceAfter=0)
    header = ParagraphStyle("Header", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)
    title_style = ParagraphStyle("Title", parent=style, fontName="Helvetica-Bold", fontSize=17, leading=20, spaceAfter=5)
    sub_style = ParagraphStyle("Subtitle", parent=small, textColor=teal, spaceAfter=10)
    story = [Paragraph(title, title_style), Paragraph(subtitle, sub_style)]
    for text in [intro, evidence, contrast, framework]:
        story.append(Paragraph(text, style))
    table = Table([[Paragraph(x, header if i == 0 else cell) for x in row] for i, row in enumerate(matrix)],
                  colWidths=[78, 99, 187, A4[0] - 72 - 78 - 99 - 187], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), teal),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F0F5F8"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, -1), (-1, -1), .5, colors.HexColor("#CFDCE5"))
    ]))
    story.extend([table, Spacer(1, 7)])
    for text in [timing, selection, next_data]:
        story.append(Paragraph(text, style))
    story.extend([Spacer(1, 3), Paragraph(footer, small)])
    out = SUP / "figures/mechanism_memo.pdf"
    SimpleDocTemplate(str(out), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=30,
                      bottomMargin=28, title=title, author="PISA tutoring replication supplement",
                      subject="Fixed-sample evidence and limits of mechanism identification").build(story)
    md = ["# "+title, subtitle, *[plain(x) for x in [intro, evidence, contrast, framework]]]
    md += ["\n".join(["| "+" | ".join(matrix[0])+" |", "|---|---|---|---|"] +
                     ["| "+" | ".join(row)+" |" for row in matrix[1:]])]
    md += [plain(x) for x in [timing, selection, next_data, footer]]
    (SUP / "docs/mechanism_memo.md").write_text("\n\n".join(md)+"\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} and supplement/docs/mechanism_memo.md")


if __name__ == "__main__":
    main()
