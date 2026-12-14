"""Render the five vector figures for the revised manuscript."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from audit import switch
from verify_results import page_summary, read_csv

INK = "#182831"
MUTED = "#4C5E68"
GRID = "#E2E8EA"
PANEL = "#F4F7F8"
BLUE = "#126786"
BLUE_LIGHT = "#E9F4F7"
RUST = "#A34820"
RUST_LIGHT = "#FAF1EC"
VIOLET = "#634984"
WIDTH = 6.5

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.8,
    "mathtext.fontset": "dejavusans",
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.labelsize": 8.8,
    "axes.linewidth": 0.65,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "xtick.labelsize": 8.1,
    "ytick.labelsize": 8.6,
    "text.color": INK,
    "pdf.fonttype": 42,
    "pdf.compression": 9,
    "figure.facecolor": "white",
})


def canvas(height):
    figure = plt.figure(figsize=(WIDTH, height))
    base = figure.add_axes([0, 0, 1, 1])
    base.set(xlim=(0, WIDTH), ylim=(0, height))
    base.set_axis_off()
    return figure, base


def heading(base, x, y, label, title):
    base.text(x, y, label, weight="bold", fontsize=9.4, va="center")
    base.text(x + 0.24, y, title, weight="semibold", fontsize=9.4, va="center")


def box(ax, x, y, width, height, label, *, face=PANEL, edge=GRID, color=INK, size=8.3):
    patch = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0,rounding_size=0.055",
        linewidth=0.75, facecolor=face, edgecolor=edge,
    )
    ax.add_patch(patch)
    ax.text(x + width / 2, y + height / 2, label, ha="center", va="center",
            color=color, fontsize=size, linespacing=1.4)


def arrow(ax, start, end, color=MUTED):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                mutation_scale=8, color=color, lw=0.8))


def budget_pair():
    figure, base = canvas(1.68)
    for split in (2.12, 4.31):
        base.plot([split, split], [0.12, 1.56], color=GRID, lw=0.9)

    heading(base, 0.05, 1.53, "(a)", "Routing rule")
    box(base, 0.58, 0.95, 0.95, 0.32, "Route S", face=BLUE_LIGHT, edge=BLUE, color=BLUE)
    box(base, 0.08, 0.20, 0.88, 0.32, "Table T")
    box(base, 1.15, 0.20, 0.88, 0.32, "Table F")
    arrow(base, (0.92, 0.94), (0.54, 0.54), BLUE)
    arrow(base, (1.19, 0.94), (1.57, 0.54), BLUE)
    base.text(0.56, 0.77, "S = 1", ha="center", color=MUTED, fontsize=7.5)
    base.text(1.56, 0.77, "S = 0", ha="center", color=MUTED, fontsize=7.5)

    task = switch()
    panels = [
        (2.24, "(b)", 1, [("Open either table", "T"), ("Open the route field", "S")]),
        (4.43, "(c)", 2, [("Open the route field", "S"), ("Open a table first", "T")]),
    ]
    for x, label, budget, options in panels:
        heading(base, x, 1.53, label, "One read left" if budget == 1 else "Two reads left")
        base.text(x + 0.06, 1.15, "First choice", color=MUTED, fontsize=7.8)
        base.text(x + 1.95, 1.15, "Accuracy", color=MUTED, ha="right", fontsize=7.8)
        base.add_patch(Rectangle((x, 0.60), 2.01, 0.37, facecolor=BLUE_LIGHT, edgecolor="none"))
        base.plot([x, x + 2.01], [0.21, 0.21], lw=0.65, color=GRID)
        for (name, action), y, emphasis in zip(options, (0.785, 0.405), (True, False)):
            color = BLUE if emphasis else INK
            weight = "bold" if emphasis else "normal"
            base.text(x + 0.06, y, name, va="center", fontsize=8.15, color=color, weight=weight)
            value = task.q((), budget, action)
            base.text(x + 1.95, y, f"{float(value):.0%}", va="center", ha="right",
                      fontsize=9.1, color=color, weight=weight)
    return figure


def dot_interval(axis, mean, low, high, y, color, marker, filled=True):
    axis.errorbar(
        mean, y, xerr=[[max(0, mean - low)], [max(0, high - mean)]],
        fmt=marker, ms=5.1, color=color, markerfacecolor=color if filled else "white",
        markeredgewidth=1.0, elinewidth=1.2, capsize=2.3, zorder=3,
    )


def marker_key(name, color, marker, filled=True):
    return Line2D([], [], label=name, marker=marker, ls="none", ms=5.4, color=color,
                  markerfacecolor=color if filled else "white", markeredgewidth=1.0)


def style_horizontal(axis):
    axis.spines[["top", "left", "right"]].set_visible(False)
    axis.tick_params(axis="y", length=0, pad=5)
    axis.tick_params(axis="x", length=3, pad=3)
    axis.grid(axis="x", color=GRID, linewidth=0.7)
    axis.set_axisbelow(True)


def trajectory_loss():
    figure, base = canvas(3.14)
    heading(base, 0.06, 2.98, "(a)", "Expected accuracy loss by stage")
    stages = [
        ("first", "Read 1", BLUE, "o", .23),
        ("later", "Reads 2–3", RUST, "s", 0.0),
        ("terminal", "Final answer", VIOLET, "^", -.23),
    ]
    figure.legend(handles=[marker_key(label, color, marker) for _, label, color, marker, _ in stages],
                  loc="upper right", bbox_to_anchor=(.982, .986), frameon=False,
                  ncols=3, handletextpad=.35, columnspacing=1.05, fontsize=8.1)
    rows = read_csv("hierarchy_losses.csv")
    axis = figure.add_axes([1.30 / WIDTH, 1.49 / 3.14, 5.02 / WIDTH, 1.13 / 3.14])
    for y, row in zip((2, 1, 0), rows):
        for prefix, _, color, marker, offset in stages:
            dot_interval(axis, float(row[f"{prefix}_pp"]), float(row[f"{prefix}_low"]),
                         float(row[f"{prefix}_high"]), y + offset, color, marker)
    axis.set(xlim=(-.65, 32), ylim=(-.45, 2.45), xticks=range(0, 31, 5),
             yticks=[2, 1, 0], yticklabels=[row["model"] for row in rows],
             xlabel="Expected accuracy lost (pp)")
    style_horizontal(axis)
    for y in (.5, 1.5):
        axis.axhline(y, color=GRID, linewidth=.6, zorder=0)

    base.plot([0.06, 6.44], [1.03, 1.03], color=GRID, lw=.8)
    heading(base, 0.06, 0.84, "(b)", "A recorded three-read episode")
    x_positions = (0.06, 1.69, 3.32, 4.95)
    width = 1.49
    trace = read_csv("recorded_trace.csv")
    for i, (x, row) in enumerate(zip(x_positions, trace)):
        high_loss = row["acquisition_loss_pp"] == "25"
        if row["step"] == "Final":
            label = f"Answer {row['answer']}\nTrue answer {row['truth']}"
            loss = row["terminal_loss_pp"]
        else:
            label = f"{row['choice']}\nReturned {row['return']}"
            loss = row["acquisition_loss_pp"]
        box(base, x, .26, width, .42, label, face=RUST_LIGHT if high_loss else PANEL,
            edge=RUST if high_loss else GRID, color=RUST if high_loss else INK)
        base.text(x + width / 2, .09, f"{loss} pp lost", ha="center", va="center",
                  fontsize=8.2, color=RUST if high_loss else MUTED,
                  weight="bold" if high_loss else "normal")
        if i < len(trace) - 1:
            arrow(base, (x + width + .012, .47), (x_positions[i+1] - .009, .47))
    return figure


def form_contrasts():
    height = 2.04
    figure, base = canvas(height)
    headings = [("selection", "(a)", "One crop vs. uniform"),
                ("system", "(b)", "Two crops vs. native")]
    data = read_csv("form_contrasts.csv")
    models = list(dict.fromkeys(row["model"] for row in data))
    scorers = [("Curated", BLUE, "o", True, .15), ("Original", RUST, "s", False, -.15)]
    figure.legend(handles=[marker_key(name, color, marker, filled)
                           for name, color, marker, filled, _ in scorers],
                  loc="upper center", bbox_to_anchor=(.59, .987),
                  ncols=2, frameon=False, columnspacing=1.8, handletextpad=.35)
    for index, (contrast, label, title) in enumerate(headings):
        x = [1.22, 3.94][index]
        heading(base, x, 1.60, label, title)
        axis = figure.add_axes([x / WIDTH, .43 / height, 2.47 / WIDTH, 1.00 / height])
        for y, model in zip((1, 0), models):
            for score, color, marker, filled, offset in scorers:
                row = next(row for row in data if (row["model"], row["scoring"], row["contrast"])
                           == (model, score, contrast))
                dot_interval(axis, float(row["estimate_pp"]), float(row["ci98_75_low"]),
                             float(row["ci98_75_high"]), y + offset, color, marker, filled)
        axis.set(xlim=(-39, 46), ylim=(-.46, 1.46), xticks=[-30, -15, 0, 15, 30, 45],
                 yticks=[1, 0], yticklabels=models if index == 0 else ["", ""])
        style_horizontal(axis)
        axis.axvline(0, color=MUTED, linewidth=.9, linestyle=(0, (3, 2)), zorder=1)
        axis.axhline(.5, color=GRID, linewidth=.65, zorder=0)
    base.text(3.83, .055, "Paired difference in accuracy (pp)", ha="center",
              va="bottom", fontsize=8.5)
    return figure


def boundaries():
    """Exact two-read advantages. Lines are theoretical, without model fits."""
    height = 3.46
    figure, base = canvas(height)
    rows = read_csv("boundary_profiles.csv")
    for i, row in enumerate(rows):
        x0, y0 = .55 + 3.04 * (i % 2), 2.01 - 1.535 * (i // 2)
        ax = figure.add_axes([x0/WIDTH, y0/height, 2.72/WIDTH, 1.06/height])
        prior, rel = row["branch_prior"], row["branch_reliability"]
        xs = [i/200 for i in range(100, 201)]
        def advantage(rho):
            task = switch(prior, rel, rho)
            other = max(task.q((), 2, a) for a in task.legal_regions(()) if a != "S")
            return float(100 * (task.q((), 2, "S") - other))
        ys = [advantage(v) for v in xs]
        ax.axhline(0, color=MUTED, lw=.75)
        ax.axvline(.74, color=MUTED, lw=.75, ls=(0, (3, 2)))
        ax.plot(xs, ys, color=INK, lw=1.4)
        val = advantage(.74)
        col = RUST if val < 0 else BLUE
        ax.plot([.74], [val], "o", color=col, markersize=5, markeredgecolor="white", mew=.65)
        ax.text(.72, val + 2.3, f"{val:+.2f}", ha="right", color=col, weight="bold", fontsize=8.4)
        ax.set(xlim=(.50, 1), ylim=(-6, 17), xticks=[.50, .60, .74, .90, 1],
               yticks=[-5, 0, 5, 10, 15])
        if i < 2:
            ax.set_xticklabels([])
        if i % 2:
            ax.set_yticklabels([])
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="both", length=2.2, pad=2)
        ax.set_title(f"({chr(97+i)})  " + rf"$p = {prior},\ r = {rel}$", loc="left",
                     pad=4, fontsize=9.2, weight="semibold")
    base.text(.085, 1.78, "Selector advantage (pp)", ha="center", va="center", rotation=90)
    base.text(3.41, .065, r"Selector reliability $\rho$", ha="center", va="center")
    return figure


def opportunities():
    height = 2.12
    figure, base = canvas(height)
    rows = read_csv("form_page_outcomes.csv")
    models = list(dict.fromkeys(row["model"] for row in rows))
    colors = [BLUE, RUST, "#D3DCDF"]
    for x, name, col in zip([.1, 2.11, 4.26],
                            ["All six correct", "Some correct", "None correct"], colors):
        base.add_patch(Rectangle((x, 1.86), .135, .135, facecolor=col, lw=0))
        base.text(x+.2, 1.928, name, va="center", fontsize=8.9)
    left, dx = 2.15, .1415
    for i, model in enumerate(models):
        for j, scorer in enumerate(["Curated", "Original"]):
            pages = [r for r in rows if (r["model"], r["scoring"]) == (model, scorer)]
            counts = page_summary(pages)[:3]
            y = 1.50 - .84 * i - .39 * j
            if not j:
                base.text(.062, y, model, va="center", fontsize=8.4, weight="semibold")
            base.text(1.97, y, scorer, ha="right", va="center", fontsize=8.4)
            n = 0
            for count, col in zip(counts, colors):
                base.add_patch(Rectangle((left+n*dx, y-.14), count*dx-.025, .28,
                                         facecolor=col, lw=0))
                base.text(left+(n+count/2)*dx-.0125, y, str(count),
                          ha="center", va="center", weight="bold",
                          color=INK if col == colors[-1] else "white", fontsize=8.5)
                n += count
    base.plot([.06,6.39],[.885,.885], color=GRID, lw=.7)
    return figure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("figures"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    figures = [("budget-pair", budget_pair),
               ("selector-advantage", boundaries),
               ("trajectory-loss", trajectory_loss),
               ("crop-outcomes", opportunities),
               ("form-contrasts", form_contrasts)]
    for name, draw in figures:
        figure = draw()
        path = args.out / f"{name}.pdf"
        figure.savefig(path, metadata={"CreationDate": None, "ModDate": None})
        plt.close(figure)
        print(path)


if __name__ == "__main__":
    main()
