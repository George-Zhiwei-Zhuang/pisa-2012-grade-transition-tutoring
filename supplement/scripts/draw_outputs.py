"""Publication-style figures from the fixed, computed supplement tables."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import MultipleLocator

OUT = Path(__file__).resolve().parents[1] / "figures"
NAVY = "#17324D"
TEAL = "#007F83"
GOLD = "#A45D11"
GRAY = "#52616D"
PALE = "#E9F1F6"
LIGHT = "#F5F8FA"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.spines.top": False,
                     "axes.spines.right": False, "svg.fonttype": "none", "pdf.fonttype": 42,
                     "axes.labelcolor": NAVY, "text.color": NAVY, "axes.edgecolor": "#B5C1CB"})


def canvas(title, subtitle):
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis("off")
    ax.text(.03, .958, title, fontsize=24, weight="bold", va="top")
    ax.text(.03, .908, subtitle, fontsize=13, color=GRAY, va="top")
    ax.plot([.03, .97], [.873, .873], color=TEAL, lw=2)
    return fig, ax


def finish(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, facecolor="white")
    fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None}, facecolor="white")
    fig.savefig(OUT / f"{name}.svg", metadata={"Date": None}, facecolor="white")
    plt.close(fig)


def signed(x, digits=2):
    return f"{x:+.{digits}f}".replace("-", "−")


def ci(row, digits=2):
    return f"[{row.ci_low:.{digits}f}, {row.ci_high:.{digits}f}]".replace("-", "−")


def balance_table(data):
    fig, ax = canvas("Birth-month balance: all eligible students versus the original response sample",
                     "PISA 2012 • born in August or September 1996 • weighted means [unweighted valid N] • August minus September")
    edges = [.03, .22, .335, .45, .59, .705, .82, .97]
    centers = [(edges[i]+edges[i+1])/2 for i in range(7)]
    ax.text((edges[1]+edges[4])/2, .836, "ALL ELIGIBLE A/C STUDENTS", ha="center", fontsize=16, weight="bold", color=TEAL)
    ax.text((edges[4]+edges[7])/2, .836, "ORIGINAL VALID COMMERCIAL-ITEM SAMPLE", ha="center", fontsize=15, weight="bold")
    for i, text in enumerate(["Variable", "August", "September", "Gap [95% CI]", "August", "September", "Gap [95% CI]"]):
        ax.text(edges[0] if i == 0 else centers[i], .785, text, ha="left" if i == 0 else "center", fontsize=14, weight="bold")
    labels = {"female": "Female (%)", "escs": "ESCS (index)", "parent_tertiary": "Parent tertiary (%)", "hisced_missing": "HISCED missing (%)"}
    for code, title, header, ys in [("QCN", "SHANGHAI", .729, [.68, .61, .54, .47]),
                                  ("TAP", "TAIWAN (CHINESE TAIPEI)", .416, [.367, .297, .227, .157])]:
        ax.add_patch(Rectangle((.03, header-.019), .94, .038, color=PALE, lw=0))
        ax.text(.043, header, title, weight="bold", fontsize=13, va="center")
        for idx, (var, y) in enumerate(zip(labels, ys)):
            if idx % 2 == 0:
                ax.add_patch(Rectangle((.03, y-.036), .94, .069, color=LIGHT, lw=0))
            ax.text(.043, y, labels[var], va="center", fontsize=14)
            dig = 3 if var == "escs" else 2
            for off, sample in [(1, "all_eligible_AC"), (4, "legacy_valid_commercial")]:
                row = data.loc[data.system.eq(code) & data["sample"].eq(sample) & data.variable.eq(var)].iloc[0]
                for j, month in enumerate(["aug", "sep"]):
                    val, n = row[f"{month}_mean"], int(row[f"{month}_n"])
                    ax.text(centers[off+j], y, f"{val:.{dig}f} [{n}]".replace("-", "−"), va="center", ha="center", fontsize=13.5)
                ax.text(centers[off+2], y, signed(row.estimate, dig)+"\n"+ci(row, dig), va="center", ha="center", fontsize=12.5, linespacing=1.3)
    ax.plot([.59, .59], [.119, .855], color="#B5C1CB", lw=1)
    notes = ["Parent tertiary: HISCED 5/6 among valid 0–6, including vocational tertiary; missing is shown separately. Proportion gaps are percentage points.",
             "All-eligible panel does not condition on item response or actual grade. ESCS is measured at the survey, not strictly before treatment.",
             "Final student weight + 80 Fay BRR replicates (Fay = 0.5), each re-estimating both means and their gap. Nominal 95% intervals; balance is not proof of identification."]
    for y, text in zip([.079, .052, .025], notes):
        ax.text(.03, y, text, fontsize=10.6, color=GRAY, va="center")
    finish(fig, "balance_table_english")


def response_table(response, bounds):
    fig, ax = canvas("Item response is a separate selection diagnostic",
                     "Commercial tutoring (ST57Q04) • all eligible A/C students, without grade restriction • August minus September 1996")
    xs = [.04, .28, .47, .67, .85]
    headers = ["System", "August\nissued / valid", "September\nissued / valid", "Weighted response\nAugust / September", "Response gap\npp [95% CI]"]
    for x, t in zip(xs, headers): ax.text(x, .795, t, va="center", ha="left" if x == xs[0] else "center", fontsize=16, weight="bold")
    for y, code, name in [(.676, "QCN", "Shanghai"), (.559, "TAP", "Taiwan")]:
        r = response.loc[response.system.eq(code)].iloc[0]
        ax.add_patch(Rectangle((.03, y-.05), .94, .10, color=LIGHT, lw=0))
        vals = [name, f"{int(r.aug_issued_n)} / {int(r.aug_valid_n)}", f"{int(r.sep_issued_n)} / {int(r.sep_valid_n)}",
                f"{r.aug_mean:.2f}% / {r.sep_mean:.2f}%", signed(r.estimate)+"\n"+ci(r)]
        for x, t in zip(xs, vals): ax.text(x, y, t, va="center", ha="left" if x == xs[0] else "center", fontsize=17)
    ax.text(.04, .433, "Worst-case bounds for missing commercial-item responses", fontsize=18, weight="bold")
    for x, code, name in [(.04, "QCN", "Shanghai"), (.52, "TAP", "Taiwan")]:
        r = bounds.loc[bounds.system.eq(code)].iloc[0]
        ax.text(x, .355, f"{name}:  [{r.rf_min_pp:.2f}, {r.rf_max_pp:.2f}] pp".replace("-", "−"), fontsize=21, color=TEAL, weight="bold")
    ax.text(.04, .278, "These are identified-set endpoints, not 95% confidence intervals.\nThey assign every missing binary response both extreme values; no monotonicity assumption is imposed.",
            fontsize=14, color=GRAY, linespacing=1.6)
    ax.text(.04, .180, "Scope matters", fontsize=17, weight="bold")
    ax.text(.04, .130, "B/UH students were not asked this item and never enter these denominators.\nThe bounds address item missingness within sampled A/C students, not pupils outside the sampled school system.", fontsize=14, color=GRAY, linespacing=1.7, va="top")
    finish(fig, "response_and_bounds")


def mechanism_plot(rf, contrasts, flow, first):
    fig, bg = canvas("Which learning modes fall at the birth-month boundary?",
                     "Common A/C sample with all three valid responses • reduced form: August minus September • participation = reported hours > 0")
    left = fig.add_axes([.18, .34, .40, .44])
    right = fig.add_axes([.70, .34, .265, .44])
    order = ["commercial", "personal_tutor", "family"]
    names = ["Commercial classes", "Personal tutor", "Learning with family"]
    for ax in [left, right]:
        ax.axvline(0, color="#8E9BA7", lw=1.2)
        ax.set_ylim(-.55, 2.55)
        ax.grid(axis="x", color="#E2E8ED", lw=.7)
        ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MultipleLocator(10))
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Percentage points", fontsize=13)
    left.set_xlim(-36, 16); right.set_xlim(-28, 21)
    left.set_yticks([2, 1, 0], names, fontsize=14)
    right.set_yticks([2, 1, 0], ["", "", ""])
    left.set_title("Within each region", loc="left", fontsize=16, weight="bold", pad=25)
    right.set_title("Direct Shanghai − Taiwan contrast", loc="left", fontsize=15, weight="bold", pad=25)
    for y, outcome in zip([2, 1, 0], order):
        for code, offset, color, marker in [("QCN", .14, TEAL, "o"), ("TAP", -.14, GOLD, "s")]:
            r = rf.loc[rf.system.eq(code) & rf["sample"].eq("common_three_items") & rf.variable.eq(outcome)].iloc[0]
            left.errorbar(r.estimate, y+offset, xerr=1.96*r.se, fmt=marker, color=color, ms=8, capsize=4, lw=2)
            left.text(r.estimate, y+offset+(0.17 if offset > 0 else -.22), signed(r.estimate, 1), ha="center", fontsize=12, color=color)
        r = contrasts.loc[contrasts.comparison.eq("cross_region_RF") & contrasts.outcome.eq(outcome)].iloc[0]
        right.errorbar(r.estimate, y, xerr=1.96*r.se, fmt="D", color=NAVY, ms=7, capsize=4, lw=2)
        right.text(r.estimate, y+.23, signed(r.estimate, 1)+" "+ci(r, 1), ha="center", fontsize=11.7)
    left.plot([], [], "o", color=TEAL, label="Shanghai"); left.plot([], [], "s", color=GOLD, label="Taiwan")
    left.legend(loc="upper left", bbox_to_anchor=(0, 1.12), frameon=False, ncol=2, fontsize=13)
    bg.add_patch(Rectangle((.03, .163), .94, .106, facecolor=PALE, lw=0))
    for x, code, name in [(.045, "QCN", "Shanghai"), (.515, "TAP", "Taiwan")]:
        a = flow.loc[flow.system.eq(code) & flow["sample"].eq("common_three_items") & flow.month.eq(8)].iloc[0]
        s = flow.loc[flow.system.eq(code) & flow["sample"].eq("common_three_items") & flow.month.eq(9)].iloc[0]
        f = first.loc[first.system.eq(code) & first["sample"].eq("common_three_items")].iloc[0]
        bg.text(x, .241, f"{name}: N Aug/Sep = {int(a.retained_n)}/{int(s.retained_n)}; lost = {int(a.lost_n)}/{int(s.lost_n)}", fontsize=13, weight="bold")
        bg.text(x, .198, f"Grade 10+ first stage: {signed(f.estimate, 2)} pp {ci(f)}", fontsize=12.5)
    bg.text(.03, .116, "Nominal 95% Fay BRR intervals; exploratory multiple comparisons. Full direct outcome contrasts and Holm-adjusted p-values (15 tests) are in CSV.", fontsize=11.3, color=GRAY)
    bg.text(.03, .080, "Personal tutors can be paid or unpaid. Modes overlap; cross-sectional data cannot reveal who switched. Same-student contrasts retain BRR covariance.", fontsize=11.3, color=GRAY)
    bg.text(.03, .044, "Regions are treated as independent samples. Grade is not used to select this outcome sample; first stages are reported separately. No new Wald estimates.", fontsize=11.3, color=GRAY)
    finish(fig, "three_learning_modes")


def parent_table(counts, first):
    fig, ax = canvas("Parents’ education: feasibility before heterogeneity",
                     "A/C students born in August or September 1996 • HISCED 5/6 = at least one parent with tertiary education")
    xs = [.04, .245, .43, .64, .85]
    for x, text in zip(xs, ["System / group", "Eligible N\nAug / Sep", "Commercial valid N\nAug / Sep", "First stage: all eligible\npp [95% CI]", "First stage: valid response\npp [95% CI]"]):
        ax.text(x, .792, text, fontsize=14, weight="bold", va="center", ha="left" if x == xs[0] else "center")
    ys = [.68, .59, .50, .385, .295, .205]
    for y, (code, group) in zip(ys, [(c,g) for c in ["QCN", "TAP"] for g in ["tertiary_yes", "tertiary_no", "hisced_missing"]]):
        ax.add_patch(Rectangle((.03, y-.043), .94, .085, color=LIGHT, lw=0))
        a,s = [counts.loc[counts.system.eq(code)&counts.parent_group.eq(group)&counts.month.eq(m)].iloc[0] for m in [8,9]]
        lab = {"tertiary_yes":"tertiary", "tertiary_no":"no tertiary", "hisced_missing":"HISCED missing"}[group]
        region = "Shanghai" if code == "QCN" else "Taiwan"
        vals = [region+"\n"+lab, f"{int(a.eligible_AC_n)} / {int(s.eligible_AC_n)}", f"{int(a.commercial_valid_n)} / {int(s.commercial_valid_n)}"]
        for sample in ["all_eligible_AC", "valid_commercial"]:
            r = first.loc[first.system.eq(code)&first.parent_group.eq(group)&first["sample"].eq(sample)].iloc[0]
            if not np.isfinite(r.estimate): text = "Not estimable"
            elif group == "hisced_missing": text = f"{r.estimate:.1f}; tiny cells*"
            else: text = signed(r.estimate,1)+"\n"+ci(r,1)
            vals.append(text)
        for x, text in zip(xs, vals): ax.text(x,y,text,fontsize=12.8 if x == xs[0] else 13.3,va="center",ha="left" if x == xs[0] else "center")
    ax.text(.03,.112,"Both observed-education groups pass the prewritten feasibility screen: ≥50 joint-valid students per month and first-stage CI lower bound >20 pp.", fontsize=11.3,color=GRAY)
    ax.text(.03,.077,"No subgroup tutoring effects were tested. A theory-based directional hypothesis and a direct interaction test belong to a subsequent analysis.", fontsize=11.3,color=GRAY)
    ax.text(.03,.042,"* Shanghai’s 3/1 missing-HISCED cells mechanically yield a 100 pp first stage with zero BRR variance; this is not reliable inference. Empty cells give NA.", fontsize=10.9,color=GRAY)
    finish(fig,"parents_education_feasibility")


def month_counts(counts):
    fig, bg = canvas("Monthly birth counts: a sample-composition diagnostic only",
                     "PISA 2012 • 1996 birth cohort • unweighted counts • no item-response or grade restriction")
    for rect, code, name in [([.07,.28,.4,.5],"QCN","Shanghai"),([.57,.28,.4,.5],"TAP","Taiwan")]:
        ax=fig.add_axes(rect)
        x=counts.loc[counts.system.eq(code)].sort_values("month")
        ax.bar(x.month,x.all_forms_n,width=.75,color="#CDD9E2",label="All questionnaire forms")
        ax.bar(x.month,x.eligible_AC_n,width=.47,color=TEAL,label="Eligible A/C")
        ax.axvline(8.5,color=NAVY,ls="--",lw=1)
        ax.set(title=name,xlabel="Birth month in 1996",ylabel="Unweighted N",xticks=range(1,13))
        ax.grid(axis="y",alpha=.16);ax.set_axisbelow(True)
        ax.legend(frameon=False,fontsize=11)
    bg.text(.03,.152,"Public data report birth month, not the day of birth. No McCrary test is performed on these discrete monthly counts.",fontsize=14,color=GRAY)
    bg.text(.03,.094,"These plots do not rule out planned birth timing, direct relative-age effects, or selective exit from the sampled school system after transition.",fontsize=13.3,color=GRAY)
    finish(fig,"birth_month_composition")


def draw_all(b, m, p):
    balance_table(b["balance"])
    response_table(b["response"],b["bounds"])
    mechanism_plot(m["rf"],m["contrasts"],m["flow"],m["first_stage"])
    parent_table(p["counts"],p["first"])
    month_counts(b["counts"])
