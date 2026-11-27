"""Produce the three study figures and results note from the computed tables."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .data import SYSTEMS
from .estimation import SYSTEM_DIFFERENCE

NAVY, RUST = "#18536f", "#ac562f"
INK, MUTED = "#172d3a", "#49616c"
GRID = "#d9e1e3"
PDF_META = {"Creator": "PISA 2012 grade transition replication", "CreationDate": None, "ModDate": None}
REPORT_NAME = "PISA_2012_Grade_Transition_Tutoring_Results.pdf"
CONTRAST_FIGURE = "figure_3_shanghai_minus_chinese_taipei"


def save_figure(fig, directory, stem):
    fig.savefig(directory / f"{stem}.png", dpi=245, facecolor="white")
    fig.savefig(directory / f"{stem}.pdf", metadata=PDF_META, facecolor="white")
    plt.close(fig)


def style_axes(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#879aa2")
    ax.tick_params(colors=INK, labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=0.65)


def system_contrast_figure(windows, hours):
    """Draw Shanghai-minus-Taipei Wald differences on outcome-specific scales."""
    fig = plt.figure(figsize=(11.6, 7.1), facecolor="white")
    left, method_x, plot_x, plot_width, right = .047, .277, .440, .316, .958
    labels = {1: "Aug vs Sep (main)", 2: "Jul–Aug vs Sep–Oct",
              3: "Jun–Aug vs Sep–Nov", 4: "May–Aug vs Sep–Dec"}
    styles = {"group_means": ("Group means", NAVY, "o"),
              "separate_linear_slopes": ("Separate slopes", RUST, "s")}

    def panel(bottom, height, n_rows, limits, ticks, unit, header_y):
        ax = fig.add_axes([plot_x, bottom, plot_width, height])
        ax.set(xlim=limits, xticks=ticks, ylim=(n_rows - .5, -.5), yticks=[])
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="x", labelsize=10, colors=MUTED, length=3, pad=5)
        ax.grid(axis="x", color=GRID, linewidth=.7)
        ax.axvline(0, color=MUTED, lw=1.3)
        for x, label, align in [(left, "Birth-month window", "left"), (method_x, "Estimator", "left"),
                                (plot_x + plot_width / 2, unit, "center"),
                                (right, "Estimate  [95% CI]", "right")]:
            fig.text(x, header_y, label, fontsize=10, color=MUTED, ha=align)
        return ax

    def row(ax, y, window, spec, estimate, lo, hi, *, main=False):
        label, colour, marker = styles[spec]
        ax.errorbar(estimate, y, xerr=[[estimate - lo], [hi - estimate]], fmt=marker,
                    color=colour, ms=7.5 if main else 6, lw=2.2 if main else 1.6,
                    capsize=3.8, capthick=1.4, zorder=3)
        interval = f"{estimate:.2f}  [{lo:.2f}, {hi:+.2f}]".replace("-", "−")
        for x, t, align in [(left, window, "left"), (method_x, label, "left"),
                            (right, interval, "right")]:
            ax.text((x - plot_x) / plot_width, y, t, transform=ax.get_yaxis_transform(),
                    clip_on=False, ha=align, va="center", fontsize=11,
                    color=INK, fontweight="semibold" if main else "normal")

    fig.text(left, .944, "FIGURE 3   /   PISA 2012", color=NAVY, fontsize=10.5, fontweight="bold")
    fig.text(left, .875, "Shanghai minus Chinese Taipei", color=INK,
             fontfamily="DejaVu Serif", fontsize=25)
    fig.text(left, .830, "Comparing Wald IV estimates for parent-paid tutoring at the transition to grade 10.",
             color=MUTED, fontsize=12)

    fig.text(left, .755, "A   Tutoring participation", fontsize=15, color=INK, fontweight="bold")
    participation = panel(.345, .325, len(windows), (-65, 13), [-60, -40, -20, 0],
                          "Difference (percentage points)", .702)
    ordered = windows.sort_values(["months_each_side", "specification"])
    for y, result in enumerate(ordered.itertuples(index=False)):
        window = labels[result.months_each_side] if result.specification == "group_means" else ""
        if y and window:
            participation.plot([(left - plot_x) / plot_width, (right - plot_x) / plot_width],
                               [y - .5, y - .5], transform=participation.get_yaxis_transform(),
                               clip_on=False, color=GRID, lw=.55, zorder=0)
        row(participation, y, window, result.specification, result.estimate, result.ci_low,
            result.ci_high, main=result.months_each_side == 1)

    fig.text(left, .248, "B   Weekly tutoring hours", fontsize=15, color=INK, fontweight="bold")
    time = panel(.131, .046, 1, (-2.1, .42), [-2, -1.5, -1, -.5, 0],
                 "Difference (hours per week)", .198)
    row(time, 0, labels[1], "group_means", hours["estimate"], hours["ci_low"], hours["ci_high"],
        main=True)

    fig.text(left, .061, "Negative values indicate a lower Wald estimate in Shanghai. Bars show pointwise 95% survey intervals.",
             fontsize=10, color=MUTED)
    fig.text(left, .027, "Wider windows share students. Weekly hours include zero-hour responses. OECD PISA 2012 student questionnaire (ST57Q04).",
             fontsize=9.2, color=MUTED)
    return fig


def draw_figures(tables, folder):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": INK,
                         "axes.titlecolor": INK, "text.color": INK, "pdf.fonttype": 42})
    months = tables["birth_month"]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.7))
    fig.subplots_adjust(left=.077, right=.985, bottom=.21, top=.84, wspace=.25)
    for ax, column, title in zip(axes, ["upper_pct", "participation_pct"],
                                 ["In grade 10 or above", "Attending a parent-paid class"]):
        style_axes(ax)
        for (code, label), colour, marker in zip(SYSTEMS.items(), (NAVY, RUST), ("o", "s")):
            g = months.loc[months.system == code]
            for i, side in enumerate((g.loc[g.month <= 8], g.loc[g.month >= 9])):
                ax.plot(side.month, side[column], label=label if i == 0 else None,
                        marker=marker, ms=4.6, color=colour, lw=1.7)
        ax.axvline(8.5, color=MUTED, ls="--", lw=1)
        ax.set(xlim=(.6, 12.4), ylim=(-3, 104), xticks=range(1, 13), yticks=range(0, 101, 20),
               xlabel="Month of birth in 1996", title=title)
    axes[0].set_ylabel("Weighted share (%)")
    axes[1].legend(loc="upper right", frameon=False, fontsize=9)
    save_figure(fig, folder, "figure_1_birth_month")

    windows = tables["windows"]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.7), sharey=True)
    fig.subplots_adjust(left=.102, right=.985, top=.82, bottom=.22, wspace=.14)
    for ax, (code, label) in zip(axes, SYSTEMS.items()):
        style_axes(ax)
        ax.axhline(0, color=MUTED, lw=.9)
        for spec, name, colour, shift, marker in [
                ("group_means", "Group means", NAVY, -.075, "o"),
                ("separate_linear_slopes", "Separate slopes", RUST, .075, "s")]:
            g = windows.loc[(windows.system == code) & (windows.specification == spec)]
            ax.errorbar(g.months_each_side + shift, g.wald_estimate_pp, yerr=1.96 * g.wald_se_pp,
                        fmt=marker, ms=5, capsize=3.5, color=colour, lw=1.3, label=name)
        ax.set(title=label, xlabel="Birth months on each side", xlim=(.7, 4.3), xticks=[1, 2, 3, 4])
    axes[0].set_ylabel("Wald estimate (percentage points)")
    axes[0].legend(loc="lower right", fontsize=8.2, frameon=False)
    save_figure(fig, folder, "figure_2_windows")

    main = tables["main_estimates"].set_index(["system", "outcome", "statistic"])
    hours = main.loc[(SYSTEM_DIFFERENCE, "hours", "wald_iv")]
    fig = system_contrast_figure(tables["window_contrasts"], hours)
    save_figure(fig, folder, CONTRAST_FIGURE)


def register_fonts():
    root = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for alias, filename in [("Body", "DejaVuSans.ttf"), ("BodyBold", "DejaVuSans-Bold.ttf"),
                            ("TitleFace", "DejaVuSerif.ttf")]:
        if alias not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(alias, str(root / filename)))


def report(tables, output_dir):
    register_fonts()
    page_width, page_height = A4
    left, right = 46, page_width - 46
    width = right - left
    c = Canvas(str(output_dir / REPORT_NAME), pagesize=A4, invariant=1, pageCompression=1)
    c.setTitle("Parent-paid tutoring at the transition to upper secondary school")
    c.setSubject("PISA 2012 | Shanghai and Chinese Taipei | Replication results")
    dark, quiet, rule = (colors.HexColor(h) for h in (INK, MUTED, GRID))

    def line(top, colour=rule, weight=.7):
        c.setLineWidth(weight)
        c.setStrokeColor(colour)
        c.line(left, page_height-top, right, page_height-top)

    def txt(text, top, size=10, font="Body", colour=dark, x=None):
        c.setFont(font, size)
        c.setFillColor(colour)
        c.drawString(left if x is None else x, page_height-top, text)

    def paragraph(text, top, size=9.3, leading=14, colour=dark):
        for s in simpleSplit(text, "Body", size, width):
            txt(s, top, size, colour=colour)
            top += leading
        return top

    def header(page):
        txt("PISA 2012  /  Shanghai and Chinese Taipei", 37, 9, "BodyBold", colors.HexColor(NAVY))
        line(48)
        line(795)
        txt("Grade transition and tutoring   ·   Replication v1.2.0", 814, 8, colour=quiet)
        c.setFont("Body", 8)
        c.drawRightString(right, page_height-814, str(page))

    def table(data, top, row_height):
        edges = (right-153, right) if len(data[0]) == 3 else (right-194, right-98, right)
        for j, row in enumerate(data):
            y = page_height - (top + j*row_height)
            c.setFont("BodyBold" if j == 0 else "Body", 9.1)
            c.setFillColor(quiet if j == 0 else dark)
            c.drawString(left, y, row[0])
            for edge, value in zip(edges, row[1:], strict=True):
                c.drawRightString(edge, y, value)
            line(top + j*row_height + 7, weight=.55)

    def figure(stem, top):
        height = width * 3.7 / 10.2
        image = ImageReader(str(output_dir / "figures" / (stem + ".png")))
        c.drawImage(image, left,
                    page_height - top - height, width=width, height=height)
        return top + height

    def link(label, url, x, top):
        txt(label, top, 8.3, colour=colors.HexColor(NAVY), x=x)
        length = pdfmetrics.stringWidth(label, "Body", 8.3)
        c.linkURL(url, (x, page_height-top-2, x+length, page_height-top+9), relative=0)
        return x + length + 18

    main = tables["main_estimates"].set_index(["system", "outcome", "statistic"])
    monthly = tables["birth_month"].set_index(["system", "month"])
    miss = tables["response_bounds"].set_index("system")

    def estimate(code, outcome, stat):
        return main.loc[(code, outcome, stat)]

    def signed(v, digits=1):
        return f"{v:+.{digits}f}".replace("-", "−")

    def ci(row, digits=1):
        return f"[{signed(row.ci_low, digits)}, {signed(row.ci_high, digits)}]"

    def cells(label, values):
        return (label, *(values(code) for code in SYSTEMS))

    def comparison(label, outcome, statistic, format_value):
        return (label, *(format_value(estimate(code, outcome, statistic))
                         for code in (*SYSTEMS, SYSTEM_DIFFERENCE)))

    header(1)
    txt("Parent-paid tutoring at the transition", 85, 23.5, "TitleFace")
    txt("to upper secondary school", 115, 23.5, "TitleFace")
    paragraph("In the 1996 birth cohort, students born in August were more "
              "likely than September-born students to have reached grade 10. They reported lower participation in "
              "commercial out-of-school classes paid for by their parents.", 145, 10.1, 15.8)

    txt("August and September births", 207, 13.5, "BodyBold")
    counts = cells("Students (August / September)", lambda q:
                   f"{monthly.loc[(q,8),'n']:.0f} / {monthly.loc[(q,9),'n']:.0f}")
    participation = cells("Participation (August / September)", lambda q:
                          f"{monthly.loc[(q,8),'participation_pct']:.1f}% / {monthly.loc[(q,9),'participation_pct']:.1f}%")
    rows = [("Measure", "Shanghai", "Chinese Taipei", "Difference"),
            (*counts, "—"), (*participation, "—"),
            comparison("First stage · grade 10+ (pp)", "upper", "first_stage", lambda r: signed(r.estimate)),
            comparison("Reduced form · participation (pp)", "participation", "reduced_form", lambda r: signed(r.estimate)),
            comparison("OLS · observed grade groups (pp)", "participation", "ols", lambda r: signed(r.estimate)),
            comparison("Wald IV · participation (pp)", "participation", "wald_iv", lambda r: signed(r.estimate, 2)),
            comparison("95% interval (pp)", "participation", "wald_iv", lambda r: ci(r, 2)),
            comparison("Wald IV · weekly hours", "hours", "wald_iv", lambda r: signed(r.estimate, 2)),
            comparison("95% interval (hours per week)", "hours", "wald_iv", lambda r: ci(r, 2))]
    table(rows, 232, 18.0)
    paragraph("Difference subtracts the Chinese Taipei estimate from the Shanghai estimate. Counts are unweighted. "
              "Means use final student weights. The first stage and reduced form subtract September from August. "
              "OLS compares grade 10+ with lower grades. Weekly hours include zeros. pp denotes percentage points.",
              420, 8.6, 12.6, quiet)

    txt("School stage and tutoring by birth month", 481, 13.5, "BodyBold")
    bottom = figure("figure_1_birth_month", 494)
    paragraph("Each point is a survey-weighted mean among students reporting valid tutoring hours. "
              "The dashed line separates the two expected school-entry cohorts. Lines connect months within "
              "each side. The survey records birth month and year.", bottom+12, 8.7, 12.8, quiet)
    txt("Outcome and inference", 738, 10, "BodyBold")
    paragraph("Item ST57Q04 covers all subjects. Any positive reported weekly time counts as participation. "
              "Eighty Fay BRR replicate weights give the sampling intervals (Fay coefficient 0.5).",
              754, 8.7, 12.5)
    c.showPage()

    header(2)
    txt("Sensitivity and interpretation", 89, 22.5, "TitleFace")
    paragraph("The baseline compares August with September. Wider windows either compare weighted "
              "means or fit a separate linear month trend on each side of the August–September midpoint. "
              "Error bars show 95% survey sampling intervals.", 119, 9.4, 14)
    figure("figure_2_windows", 166)
    txt("Survey coverage and covariate adjustment", 381, 13.5, "BodyBold")
    adj = tables["adjusted"].set_index(["system","specification"])
    rows = [("August and September sample", "Shanghai", "Chinese Taipei"),
            cells("Item response among forms A/C (August / September)", lambda q:
                  f"{miss.loc[q,'aug_response_pct']:.1f}% / {miss.loc[q,'sep_response_pct']:.1f}%"),
            cells("Reduced-form missing-answer bounds (pp)", lambda q:
                  f"[{signed(miss.loc[q,'rf_min_pp'])}, {signed(miss.loc[q,'rf_max_pp'])}]"),
            cells("Adjusted participation Wald (pp)", lambda q:
                  signed(adj.loc[(q,"sex_ESCS_form_adjusted"),"wald_estimate_pp"]))]
    table(rows, 407, 20.0)
    paragraph("Bounds assign the unanswered item either 0 or 1 in each eligible group. The adjusted "
              "specification includes sex, ESCS and questionnaire form.", 493, 8.7, 12.6, quiet)
    txt("Shanghai minus Chinese Taipei", 548, 12.4, "BodyBold")
    participation_gap = estimate(SYSTEM_DIFFERENCE, "participation", "wald_iv")
    hours_gap = estimate(SYSTEM_DIFFERENCE, "hours", "wald_iv")
    paragraph(f"The participation difference is {signed(participation_gap.estimate, 2)} percentage points "
              f"(SE {participation_gap.se:.2f}, two-sided p = {participation_gap.p_equal_systems:.5f}). "
              f"The weekly-hours difference is {signed(hours_gap.estimate, 2)} "
              f"(SE {hours_gap.se:.2f}, p = {hours_gap.p_equal_systems:.3f}). Its interval includes zero. "
              "Each difference uses the sum of the two independent sampling variances. The regional tests are exploratory.",
              570, 9.1, 13.2)
    txt("What the comparison identifies", 650, 12.4, "BodyBold")
    paragraph("Under comparable birth-month groups and survey selection, monotone placement and a valid exclusion "
              "restriction, each IV applies to students whose grade changes under the entry rule in that system. "
              "These groups may differ across systems. Class-relative age may shape tutoring habits, and some "
              "Shanghai families may leave the local school system at the transition. Distinguishing exam pressure "
              "from school scheduling would require additional evidence.", 672, 9.1, 13.2)
    x = link("OECD student data", "https://www.oecd.org/en/data/datasets/pisa-2012-database.html", left, 777)
    x = link("Anders et al. (2016)", "https://doi.org/10.1177/2332858416678841", x, 777)
    link("Shanghai sampling context", "https://www.brookings.edu/articles/lessons-from-the-pisa-shanghai-controversy/", x, 777)
    c.showPage()

    page_width, page_height = landscape(A4)
    c.setPageSize((page_width, page_height))
    img = ImageReader(str(output_dir / "figures" / (CONTRAST_FIGURE + ".png")))
    pixel_width, pixel_height = img.getSize()
    graphic_width = page_width - 32
    graphic_height = graphic_width * pixel_height / pixel_width
    c.drawImage(img, 16, (page_height - graphic_height) / 2 + 8,
                width=graphic_width, height=graphic_height)
    c.setStrokeColor(rule)
    c.line(46, 47, page_width - 46, 47)
    c.setFillColor(quiet)
    c.setFont("Body", 8)
    c.drawString(46, 31, "Grade transition and tutoring   ·   Replication v1.2.0")
    c.drawRightString(page_width - 46, 31, "3")
    c.showPage()
    c.save()
