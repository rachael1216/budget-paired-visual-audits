"""Draw the manuscript figures from the recorded decisions, scores and source pages."""

import argparse
import hashlib
import json
import zipfile
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch
import numpy as np
from PIL import Image

from audit import switch
from verify_results import read_csv, page_summary

INK, MID, GRID = "#162C3C", "#455969", "#CED9DF"
BLUE, RUST, TEAL, PURPLE = "#205F98", "#B43E37", "#0A706C", "#674C8D"
SKY, ROSE, SEA, LIGHT = "#EBF3FA", "#FBECE7", "#E5F3F1", "#F3F6F8"
W = 6.5
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "mathtext.fontset": "dejavusans",
        "font.size": 8.7,
        "axes.edgecolor": MID,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.65,
        "axes.labelsize": 8.5,
        "xtick.labelsize": 7.7,
        "ytick.labelsize": 8.2,
        "xtick.color": MID,
        "ytick.color": INK,
        "pdf.fonttype": 42,
        "pdf.compression": 9,
        "figure.facecolor": "white",
        "savefig.dpi": 480,
    }
)


def canvas(h, w=W):
    fig = plt.figure(figsize=(w, h))
    a = fig.add_axes([0, 0, 1, 1], xlim=(0, w), ylim=(0, h))
    a.set_axis_off()
    return fig, a


def label(a, x, y, s, size=8.4, color=INK, bold=False, align="left", **kw):
    return a.text(
        x,
        y,
        s,
        va="center",
        ha=align,
        fontsize=size,
        color=color,
        weight="bold" if bold else "normal",
        **kw,
    )


def line(a, x1, y1, x2, y2, c=GRID, lw=0.8, **kw):
    a.plot([x1, x2], [y1, y2], color=c, lw=lw, **kw)


def rect(a, x, y, w, h, fc, ec="none", lw=0.75, **kw):
    a.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, **kw))


def node(a, x, y, w, h, s, fc=LIGHT, ec=GRID, color=INK, size=8.6, bold=False):
    a.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.035",
            lw=0.75,
            facecolor=fc,
            edgecolor=ec,
            zorder=3,
        )
    )
    label(a, x, y, s, size, color, bold, "center", zorder=4, linespacing=1.28)


def arrow(a, start, end, color=MID, lw=0.75, ls="-"):
    a.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=7.3,
            color=color,
            lw=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
            zorder=2,
        )
    )


def pane(fig, x, y, w, h):
    fw, fh = fig.get_size_inches()
    return fig.add_axes([x / fw, y / fh, w / fw, h / fh])


def raster(a, img, x, y, w, h):
    a.imshow(img, extent=(x, x + w, y, y + h), interpolation="none", aspect="auto", zorder=1.2)


def groups():
    data = read_csv("form_page_outcomes.csv")
    for model in dict.fromkeys(row["model"] for row in data):
        for score in ("Curated", "Original"):
            yield model, score, [r for r in data if (r["model"], r["scoring"]) == (model, score)]


def correct(pages, policy):
    col = {
        "Native": "native_correct",
        "One crop": "one_crop_correct",
        "Two crops": "two_crops_correct",
    }[policy]
    return sum(int(r[col]) for r in pages)


def budget_pair():
    f, a = canvas(3.04, 7.06)
    for x in (1.99, 4.91):
        line(a, x, 0.06, x, 3.00)
    for x, s in (
        (0.04, "(a)  Same invoice"),
        (2.10, "(b)  Correct starts in 40 pairs"),
        (5.02, "(c)  Later decisions"),
    ):
        label(a, x, 2.92, s, 9.2, bold=True)
    # The diagram illustrates the fair switch, independently of the VLM counts.
    rect(a, 0.12, 1.34, 1.70, 1.34, "white", "#869BA6")
    label(a, 0.23, 2.52, "INVOICE", 7.7, MID, True)
    for y in [2.56, 2.49]:
        line(a, 1.01, y, 1.70, y, GRID, 1.25)
    node(a, 0.97, 2.21, 0.78, 0.237, "Route S", SKY, BLUE, BLUE, 8.2, True)
    for x, name, bit in ((0.56, "Table T", "1"), (1.38, "Table F", "0")):
        arrow(a, (0.97, 2.095), (x, 1.795), MID)
        label(
            a, x + (-0.04 if bit == "1" else 0.04), 1.965, "S = " + bit, 7.1, MID, False, "center"
        )
        node(a, x, 1.68, 0.695, 0.23, name, SEA, TEAL, TEAL, 7.8, True)
    label(a, 0.97, 1.46, "Two irrelevant fields", 7.15, MID, False, "center")
    t = switch()
    for y, b, choice, c in [(1.115, 2, "Route, then table", BLUE), (0.55, 1, "Either table", RUST)]:
        label(a, 0.09, y, "Two reads" if b == 2 else "One read", 8.4, c, True)
        key = "S" if b == 2 else "T"
        label(a, 1.84, y, f"{float(t.q((),b,key)):.0%}", 9.1, c, True, "right")
        label(a, 0.09, y - 0.20, choice, 8.0)
    line(a, 0.09, 0.735, 1.85, 0.735)
    label(a, 0.09, 0.122, "Route alone", 7.6, MID)
    label(a, 1.84, 0.122, f"{float(t.q((),1,'S')):.0%}", 7.8, MID, True, "right")
    rows = read_csv("anchor_choices.csv")
    for x, c, s in [(2.11, BLUE, "Two reads"), (3.21, RUST, "One read")]:
        rect(a, x, 2.58, 0.105, 0.105, c)
        label(a, x + 0.155, 2.63, s, 7.55)
    label(a, 4.64, 2.63, "Both", 7.65, INK, True, "center")
    x0, span = 3.20, 0.80
    for k in (0, 20, 40):
        x = x0 + span * k / 40
        line(a, x, 0.284, x, 2.44, GRID, 0.7, ls="--" if k else "-")
        label(a, x, 0.128, str(k), 7.25, MID, False, "center")
    for i, idx in enumerate([6, 2, 3, 1, 4, 0]):
        row = rows[idx]
        y = 2.265 - 0.36 * i
        name = row["model"].replace(" (fast)", "").replace("Optimal policy", "Optimal")
        label(a, 3.145, y, name, 7.16, INK, i == 0, "right")
        for key, off, c in [("selector_b2", 0.067, BLUE), ("branch_b1", -0.067, RUST)]:
            v = int(row[key])
            if v:
                rect(a, x0, y + off - 0.051, span * v / 40, 0.102, c)
            label(a, x0 + span * v / 40 + 0.04, y + off, str(v), 7.35, c, True)
        label(
            a,
            4.637,
            y,
            row["optimal_switches"] + "/40",
            7.7,
            TEAL if i == 0 else RUST,
            True,
            "center",
        )
    line(a, 2.11, 2.076, 4.83, 2.076, GRID, 0.65)
    label(a, 5.02, 2.62, "Loss in accuracy (pp)", 8.05, INK, True)
    h = read_csv("hierarchy_losses.csv")
    for key, name, y, col in (("first", "Read 1", 2.37, BLUE), ("later", "Reads 2–3", 2.0, RUST)):
        vals = [float(r[key + "_pp"]) for r in h]
        msg = "< 1" if max(vals) < 1 else f"{min(vals):.0f}–{max(vals):.0f}"
        label(a, 5.02, y, name, 7.9, col)
        label(a, 6.92, y, msg, 8.4, col, True, "right")
        line(a, 5.055, y - 0.128, 6.91, y - 0.128, GRID, 1)
        u, v = [5.055 + 1.855 * t / 30 for t in (min(vals), max(vals))]
        line(a, u, y - 0.128, v, y - 0.128, col, 2.0)
        a.plot([u, v], [y - 0.128] * 2, "o", ms=4.4, color=col)
    for n in (0, 15, 30):
        label(a, 5.055 + n * 1.855 / 30, 1.707, str(n), 7, MID, False, "center")
    line(a, 5.02, 1.55, 6.96, 1.55)
    label(a, 5.02, 1.37, "FUNSD • 30 pages", 8.35, bold=True)
    label(a, 5.02, 1.15, "Qwen3-VL-8B", 7.7, MID)
    model, _, pages = next(groups())
    for i, (policy, c) in enumerate([("One crop", BLUE), ("Native", INK)]):
        y = 0.90 - 0.455 * i
        n = correct(pages, policy)
        calls = next(
            r["calls"]
            for r in read_csv("form_costs.csv")
            if r["model"] == model and r["policy"] == policy
        )
        label(a, 5.02, y, ["One crop", "Whole page"][i], 7.75, c)
        label(a, 6.94, y, f"{n}/30", 8.3, c, True, "right")
        rect(a, 5.02, y - 0.216, 0.99, 0.105, GRID)
        rect(a, 5.02, y - 0.216, 0.99 * n / 30, 0.105, c)
        label(
            a,
            6.94,
            y - 0.17,
            calls + (" calls" if int(calls) != 1 else " call"),
            7.22,
            MID,
            False,
            "right",
        )
    return f


def presentations(asset):
    data = asset.read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "381790a932bd10cdd5e7963c2a4cc63719020c1fcebe37b458e9a81b94db3471"
    ):
        raise ValueError("Expected the v1 confirmation/assets/confirm_00.png")
    f, a = canvas(2.53)
    label(a, 0.045, 2.384, "(a)  Two presentations of one map", 9.2, bold=True)
    label(a, 3.77, 2.384, "(b)  Correct starts out of 48", 9.2, bold=True)
    line(a, 3.65, 0.075, 3.65, 2.46)
    for j, (x, heading) in enumerate([(0.045, "Map alone"), (1.86, "Image and map")]):
        rect(a, x, 0.12, 1.705, 2.045, "white", GRID)
        rect(a, x, 1.885, 1.705, 0.28, SKY if not j else ROSE)
        label(a, x + 0.8525, 2.025, heading, 8.35, BLUE if not j else RUST, True, "center")
        for k, s in enumerate(
            [
                "C = W1     A = W2",
                "B = W4     X = W3",
                "Y = W5",
                "If C = 1, use A.",
                "If C = 0, use B.",
            ]
        ):
            label(
                a,
                x + 0.085,
                1.725 - 0.193 * k - (0.052 if k >= 3 else 0),
                s,
                7.8,
                color=INK if k >= 3 else MID,
                bold=k >= 3,
            )
        line(a, x + 0.07, 0.741, x + 1.625, 0.741)
        if j:
            raster(a, Image.open(BytesIO(data)), x + 0.04, 0.155, 1.625, 1.625 * 240 / 700)
        else:
            label(a, x + 0.85, 0.445, "No image", 8.0, MID, False, "center")
    rows = read_csv("hosted_pairs.csv")
    for x, mark, title, c in [(3.88, "o", "Map", BLUE), (4.96, "s", "Image + map", RUST)]:
        a.plot(x, 2.065, mark, ms=5, color=c)
        label(a, x + 0.11, 2.065, title, 7.65, c)
    for g in range(2):
        row0, row1 = rows[2 * g : 2 * g + 2]
        y = 1.78 - 0.883 * g
        label(a, 3.79, y, row0["model"], 8.5, bold=True)
        for i, (k, n) in enumerate(
            [("correct_b1", "b = 1"), ("correct_b2", "b = 2"), ("correct_both", "Both")]
        ):
            yy = y - 0.215 - i * 0.198
            label(a, 3.79, yy, n, 7.7, MID, i == 2)
            v, w = int(row0[k]), int(row1[k])
            xp = lambda z: 4.32 + 1.36 * z / 48
            line(a, xp(0), yy, xp(48), yy, GRID, 0.6)
            line(a, xp(v), yy, xp(w), yy, MID, 1.25)
            a.plot(xp(v), yy, "o", mfc="white", mec=BLUE, ms=6.5, mew=1.05, zorder=3)
            a.plot(xp(w), yy, "s", mfc=RUST, mec="white", ms=4.3, mew=0.4, zorder=4)
            label(a, 6.02, yy, str(v), 7.8, BLUE, True, "right")
            label(a, 6.215, yy, "→", 7.6, MID, False, "center")
            label(a, 6.45, yy, str(w), 7.8, RUST, True, "right")
    return f


def boundaries():
    f, a = canvas(3.97)
    rows = read_csv("boundary_profiles.csv")
    for x, c, s in [(0.56, SKY, "Route preferred"), (2.31, ROSE, "Table preferred")]:
        rect(a, x, 3.76, 0.195, 0.123, c, GRID, 0.45)
        label(a, x + 0.25, 3.824, s, 8.05)
    label(a, 4.02, 3.824, "At ρ = 0.74, reads of S", 8.0, MID, True)
    for i, row in enumerate(rows):
        p, r = row["branch_prior"], row["branch_reliability"]
        x, y = 0.52 + 3.115 * (i % 2), 2.165 - 1.7 * (i // 2)
        ax = pane(f, x, y, 2.67, 1.04)

        def difference(rho):
            t = switch(p, r, rho)
            alt = max(t.q((), 2, n) for n in t.legal_regions(()) if n != "S")
            return float(100 * (t.q((), 2, "S") - alt))

        lo, hi = 0.50, 1.0
        for j in range(21):
            mid = (lo + hi) / 2
            if difference(mid) > 0:
                hi = mid
            else:
                lo = mid
        crossing = (lo + hi) / 2
        if abs(crossing - float(row["selector_crossing"])) > 0.00005:
            raise ValueError("Crossing does not match published threshold")
        xx = [i / 200 for i in range(100, 201)]
        ax.axhspan(0, 16, color=SKY)
        ax.axhspan(-6, 0, color=ROSE)
        ax.axhline(0, color=MID, lw=0.63)
        ax.axvline(0.74, color=MID, lw=0.8, ls=(0, (3, 2)))
        ax.plot(xx, [difference(t) for t in xx], color=INK, lw=1.38)
        val = difference(0.74)
        dark = RUST if val < 0 else BLUE
        ax.plot(crossing, 0, "o", ms=4.3, mec=INK, mfc="white", mew=0.9, zorder=5)
        ax.plot(0.74, val, "o", ms=5.2, mec="white", mfc=dark, mew=0.6, zorder=6)
        label(ax, 0.715, val + 3.8, f"{val:+.2f}", 8.25, dark, True, "right")
        xt = 0.88 if i < 2 else 0.62
        ax.annotate(
            r"$\rho^*=" + f"{crossing:.4f}" + r"$",
            xy=(crossing, 0),
            xytext=(xt, -4.45),
            ha="center",
            va="center",
            fontsize=7.6,
            arrowprops=dict(arrowstyle="-", color=MID, lw=0.55, shrinkB=2.6, shrinkA=0),
        )
        ax.set(
            xlim=(0.5, 1.0),
            ylim=(-6, 16),
            xticks=[0.5, 0.6, 0.74, 0.90, 1],
            yticks=[-5, 0, 5, 10, 15],
        )
        ax.tick_params(length=2.1, pad=1.8)
        if i % 2:
            ax.set_yticklabels([])
        ax.spines[["top", "right"]].set_visible(False)
        label(a, x, y + 1.345, f"({chr(97+i)})  " + rf"$p={p},\ r={r}$", 9.2, bold=True)
        label(
            a,
            x,
            y + 1.158,
            "GPT-4.1  "
            + row["gpt_4_1_selector"]
            + "/24     GPT-5 mini  "
            + row["gpt_5_mini_low_selector"]
            + "/24",
            8.1,
            MID,
        )
    label(a, 0.095, 1.80, "Selector advantage (pp)", 8.6, align="center", rotation=90)
    label(a, 3.41, 0.074, "Selector reliability ρ", 8.6, align="center")
    return f


def tree():
    f, a = canvas(3.00)
    label(a, 0.04, 2.86, "(a)  An optimal route through the recorded example", 9.15, bold=True)
    for x, y, s in [(0.06, 2.43, "Root"), (0.06, 1.87, "Gates"), (0.06, 1.295, "Leaves")]:
        label(a, x, y, s, 8.4, MID, True)
    pos = [
        (3.42, 2.43),
        (2.03, 1.87),
        (4.81, 1.87),
        (1.325, 1.295),
        (2.735, 1.295),
        (4.105, 1.295),
        (5.515, 1.295),
    ]
    for i, (parent, child) in enumerate([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]):
        x, y = pos[parent]
        z, w = pos[child]
        active = i in (0, 2)
        arrow(
            a,
            (x, y - 0.045),
            (z, w + 0.16),
            TEAL if active else "#879DA8",
            1.7 if active else 0.72,
            "-" if active else (0, (3, 2)),
        )
        label(
            a,
            0.5 * (x + z) + (-0.29 if i % 2 == 0 else 0.22),
            0.5 * (y + w),
            str(i % 2),
            7.75,
            TEAL if active else MID,
            active,
            "center",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.48),
        )
    for i, (text, (x, y)) in enumerate(
        zip(
            [
                r"$R$  W6",
                r"$G_0$  W4",
                r"$G_1$  W2",
                r"$L_{00}$  W7",
                r"$L_{01}$  W3",
                r"$L_{10}$  W5",
                r"$L_{11}$  W8",
            ],
            pos,
        )
    ):
        on = i in (0, 1, 3)
        node(
            a,
            x,
            y,
            1.01,
            0.316,
            text,
            SEA if on else LIGHT,
            TEAL if on else GRID,
            TEAL if on else INK,
            8.35,
            on,
        )
    node(a, 5.63, 2.43, 1.53, 0.316, r"$D$  W1   (distractor)", "white", GRID, MID, 8.03)
    line(a, 0.04, 1.02, 6.46, 1.02)
    label(a, 0.04, 0.855, "(b)  Losses on the path the reader took", 9.15, bold=True)
    for i, (s, k, val) in enumerate(
        zip(
            ["Read 1  ·  W6", "Read 2  ·  W7", "Read 3  ·  W3", "Answer 0"],
            [
                r"$\delta_3(H_0,A_0)$",
                r"$\delta_2(H_1,A_1)$",
                r"$\delta_1(H_2,A_2)$",
                r"$\eta(H_3,\hat Y)$",
            ],
            ["0 pp", "25 pp", "0 pp", "0 pp"],
        )
    ):
        x = 0.76 + i * 1.65
        label(a, x, 0.604, s, 8.3, RUST if i == 1 else INK, i == 1, "center")
        label(a, x, 0.371, k, 9.1, align="center")
        label(a, x, 0.121, val, 8.4, RUST if i == 1 else MID, i == 1, "center")
        if i < 3:
            label(a, x + 0.85, 0.37, "+", 10.1, MID, False, "center")
    return f


def trajectory_loss():
    f, a = canvas(4.08)
    label(a, 0.045, 3.942, "(a)  Mean loss at each stage", 9.25, bold=True)
    stages = [
        ("first", "Read 1 (98.75% CI)", BLUE, "o", 0.251),
        ("later", "Reads 2–3 (95% CI)", RUST, "s", 0.0),
        ("terminal", "Answer (95% CI)", PURPLE, "^", -0.251),
    ]
    for x, (_, title, col, mk, _) in zip([0.545, 2.68, 4.80], stages):
        a.plot(x, 3.661, mk, ms=5.2, color=col)
        label(a, x + 0.105, 3.661, title, 8.15)
    ax = pane(f, 1.38, 1.955, 4.99, 1.495)
    rows = read_csv("hierarchy_losses.csv")
    ax.set(
        xlim=(-1, 34),
        ylim=(-0.45, 2.45),
        xticks=range(0, 31, 5),
        yticks=[2, 1, 0],
        yticklabels=[r["model"] for r in rows],
    )
    ax.spines[["left", "right", "top"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.55)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.tick_params(axis="x", length=2, pad=2)
    for y, row in zip([2, 1, 0], rows):
        for prefix, _, color, mk, delta in stages:
            val, low, high = [float(row[prefix + "_" + k]) for k in ("pp", "low", "high")]
            ax.errorbar(
                val,
                y + delta,
                xerr=[[val - low], [high - val]],
                fmt=mk,
                color=color,
                ms=4.8,
                lw=1.05,
                capsize=2.0,
            )
            label(
                ax,
                high + 0.6,
                y + delta,
                f"{val:.2f}",
                7.9,
                color,
                True,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.18),
            )
    for y in (0.5, 1.5):
        ax.axhline(y, color=GRID, lw=0.55)
    label(a, 3.82, 1.65, "Loss in expected accuracy (pp)", 8.3, align="center")
    line(a, 0.045, 1.50, 6.46, 1.50)
    label(a, 0.045, 1.328, "(b)  Qwen3-VL-8B", 9.25, bold=True)
    label(a, 6.415, 1.328, "W6   →   W4 (unread)   →   W7 or W3", 8.25, MID, False, "right")
    for i, row in enumerate(read_csv("recorded_trace.csv")):
        x = 0.76 + i * 1.652
        label(a, x, 1.06, f"b = {3-i}" if i < 3 else "Answer", 8.5, MID, True, "center")
        if i < 3:
            s = (
                row["choice"]
                + "  →  "
                + row["return"]
                + "\n"
                + row["acquisition_loss_pp"]
                + " pp lost"
            )
        else:
            s = (
                row["answer"]
                + "  (truth "
                + row["truth"]
                + ")\n"
                + row["terminal_loss_pp"]
                + " pp lost"
            )
        node(
            a,
            x,
            0.725,
            1.405,
            0.433,
            s,
            ROSE if i == 1 else LIGHT,
            RUST if i == 1 else GRID,
            RUST if i == 1 else INK,
            8.3,
            i == 1,
        )
        if i < 3:
            arrow(a, (x + 0.724, 0.722), (x + 0.923, 0.722))
    arrow(a, (2.41, 0.504), (2.41, 0.31), TEAL, 0.85, "--")
    node(
        a,
        2.41,
        0.163,
        2.91,
        0.26,
        "Alternative at b = 2     Gate W4  ·  0 pp lost",
        SEA,
        TEAL,
        TEAL,
        8.0,
    )
    return f


def form_examples(archive):
    f, a = canvas(4.83)
    examples = [
        (
            "82573104",
            14,
            "Room",
            "803E",
            (150, 585, 565, 668),
            [0],
            "b0e9f8efecc27dd6445f849aace051078ecbb300b8c6440731d080c39697f18f",
        ),
        (
            "87147607",
            32,
            "TERMS",
            "NET 15",
            (43, 79, 568, 144),
            [1, 2],
            "ac0b4c9f380c1bf2e791b7ba7f9b29725473f6031c34241e5af5f3f3364f07a1",
        ),
    ]
    with zipfile.ZipFile(archive) as z:
        for i, (key, answer_id, title, answer, area, keep, sha) in enumerate(examples):
            raw = z.read("dataset/testing_data/images/" + key + ".png")
            ann = json.loads(z.read("dataset/testing_data/annotations/" + key + ".json"))
            if hashlib.sha256(raw).hexdigest() != sha:
                raise ValueError("Use the original FUNSD testing split")
            ref = next(row for row in ann["form"] if row["id"] == answer_id)
            words = ref["words"]
            assert " ".join(words[k]["text"] for k in keep) == answer
            src = Image.open(BytesIO(raw)).convert("RGB")
            iw, ih = src.size
            overview = src.resize((round(iw * 512 / ih), 512), Image.Resampling.LANCZOS)
            base = 2.53 - 2.38 * i
            x0, y0 = 0.053, base + 0.04
            h = 2.12
            w = h * iw / ih
            raster(a, overview, x0, y0, w, h)
            rect(a, x0, y0, w, h, "none", MID, 0.55, zorder=2)
            for j in range(3):
                for k in range(2):
                    l = max(0, (k - 0.1) / 2)
                    r = min(1, (k + 1.1) / 2)
                    u = max(0, (j - 0.1) / 3)
                    b = min(1, (j + 1.1) / 3)
                    rect(
                        a,
                        x0 + l * w,
                        y0 + (1 - b) * h,
                        (r - l) * w,
                        (b - u) * h,
                        "none",
                        BLUE,
                        0.57,
                        ls=(0, (3, 2)),
                        zorder=2,
                    )
            xx, yy, rr, bb = area
            box = [x0 + w * xx / iw, y0 + h * (1 - bb / ih), w * (rr - xx) / iw, h * (bb - yy) / ih]
            rect(a, *box, "none", TEAL, 1.35, zorder=3)
            label(a, 1.90, base + 2.08, ["(a)  ", "(b)  "][i] + title, 9.65, INK, True)
            label(a, 6.43, base + 2.08, "FUNSD  " + key, 8.2, MID, False, "right")
            xi, wi = 1.90, 4.54
            hi = wi * (bb - yy) / (rr - xx)
            yi = base + 1.415 - hi / 2
            raster(a, src.crop(area), xi, yi, wi, hi)
            rect(a, xi, yi, wi, hi, "none", GRID, 0.65, zorder=2)
            for j, word in enumerate(words):
                l, t, r, b = word["box"]
                col = TEAL if j in keep else RUST
                rect(
                    a,
                    xi + (l - xx - 1.5) * wi / (rr - xx),
                    yi + (bb - b - 1) * hi / (bb - yy),
                    (r - l + 3) * wi / (rr - xx),
                    (b - t + 2) * hi / (bb - yy),
                    col,
                    alpha=0.21,
                    zorder=3,
                )
            label(a, 1.90, base + 0.805, "Original reference", 8.1, MID, True)
            label(a, 1.90, base + 0.593, ref["text"], 8.75)
            label(a, 1.90, base + 0.302, "Curated reference", 8.05, TEAL, True)
            label(a, 4.04, base + 0.302, "Whole-page reply", 8.05, INK, True)
            label(a, 1.90, base + 0.078, answer, 9.2, TEAL, True)
            label(a, 4.04, base + 0.078, answer, 9.2, INK, True)
            label(a, 5.72, base + 0.078, "0  →  1", 8.5, TEAL, True)
    line(a, 0.045, 2.429, 6.45, 2.429)
    return f


def opportunities():
    f, a = canvas(2.63)
    cols = [BLUE, RUST, "#D6E0E4"]
    for x, title, c in zip(
        [0.07, 1.74, 3.46], ["All six correct", "Some correct", "None correct"], cols
    ):
        rect(a, x, 2.398, 0.126, 0.126, c)
        label(a, x + 0.187, 2.46, title, 8.45)
    left, dx = 1.968, 0.096
    label(a, 5.327, 2.146, "Hits", 8.25, bold=True, align="center")
    label(a, 6.40, 2.146, "G (pp)", 8.25, bold=True, align="right")
    for i, (model, score, pages) in enumerate(groups()):
        k, m, bad, s, t = page_summary(pages)
        gain = 100 * (s - t / 6) / len(pages)
        y = 1.876 - 0.389 * i - 0.079 * (i // 2)
        if i % 2 == 0:
            label(a, 0.035, y, model, 8.05, INK, True)
        label(a, left - 0.075, y, score, 7.95, MID, False, "right")
        n = 0
        for j, cnt in enumerate((k, m, bad)):
            rect(a, left + n * dx, y - 0.136, cnt * dx - 0.009, 0.272, cols[j])
            label(
                a,
                left + (n + cnt / 2) * dx,
                y,
                str(cnt),
                8.1,
                INK if j == 2 else "white",
                True,
                "center",
            )
            n += cnt
        label(a, 5.327, y, f"{s}/{m}", 8.3, RUST, True, "center")
        label(a, 6.40, y, f"{gain:+.2f}", 8.3, INK, True, "right")
    line(a, 0.05, 1.25, 6.43, 1.25)
    line(a, left, 0.401, left + 30 * dx, 0.401, MID, 0.63)
    for n in range(0, 31, 5):
        x = left + dx * n
        line(a, x, 0.40, x, 0.35, MID, 0.65)
        label(a, x, 0.266, str(n), 7.6, MID, False, "center")
    label(a, left + 15 * dx, 0.083, "Number of pages (n = 30)", 8.25, align="center")
    return f


def form_contrasts():
    f, a = canvas(2.93)
    rows = read_csv("form_contrasts.csv")
    models = list(dict.fromkeys(r["model"] for r in rows))
    for x, s, c, m in [(2.05, "Curated", BLUE, "o"), (3.75, "Original", RUST, "s")]:
        a.plot(x, 2.791, m, color=c, ms=5, mfc=c if m == "o" else "white", mew=1.1)
        label(a, x + 0.117, 2.791, s, 8.4, c)
    for i, (key, title, dirs) in enumerate(
        [
            ("selection", "(a)  Choice of a single crop", ("← Uniform", "Selected →")),
            ("system", "(b)  Complete procedures", ("← Native", "Two crops →")),
        ]
    ):
        x = [1.222, 3.99][i]
        label(a, x, 2.485, title, 8.92, bold=True)
        label(a, x, 2.242, dirs[0], 7.7, MID)
        label(a, x + 2.385, 2.242, dirs[1], 7.7, MID, False, "right")
        ax = pane(f, x, 0.52, 2.385, 1.58)
        ax.set(
            ylim=(-0.43, 1.69),
            xlim=(-39, 49),
            xticks=[-30, -15, 0, 15, 30, 45],
            yticks=[1, 0],
            yticklabels=models if not i else ["", ""],
        )
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=4)
        ax.tick_params(axis="x", length=2.3, pad=2.5)
        ax.axhline(0.612, color=GRID, lw=0.65)
        ax.axvline(0, color=MID, lw=0.8, ls=(0, (3, 2)))
        for y, model in zip([1, 0], models):
            for score, c, m, offset in [
                ("Curated", BLUE, "o", 0.231),
                ("Original", RUST, "s", -0.231),
            ]:
                row = next(
                    r
                    for r in rows
                    if (r["model"], r["scoring"], r["contrast"]) == (model, score, key)
                )
                v, l, h = [float(row[k]) for k in ("estimate_pp", "ci98_75_low", "ci98_75_high")]
                ax.errorbar(
                    v,
                    y + offset,
                    xerr=[[v - l], [h - v]],
                    fmt=m,
                    color=c,
                    ms=5.05,
                    capsize=2.45,
                    lw=1.1,
                    mfc=c if m == "o" else "white",
                    mew=1.0,
                )
                label(
                    ax,
                    v,
                    y + offset + 0.212,
                    f"{v:+.2f}" if v else "0.00",
                    7.95,
                    c,
                    True,
                    "center",
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.15),
                )
    label(a, 3.794, 0.093, "Difference in accuracy (percentage points)", 8.5, align="center")
    return f


def efficiency():
    f, a = canvas(2.91)
    for x, (s, m) in zip(
        [0.56, 2.65, 4.64],
        [("Whole page · 1 call", "o"), ("One crop · 2 calls", "s"), ("Two crops · 3 calls", "^")],
    ):
        a.plot(x, 2.778, m, color=INK, ms=5.3)
        label(a, x + 0.122, 2.778, s, 8.08)
    rows = read_csv("form_costs.csv")
    datasets = [(model, pages) for model, score, pages in groups() if score == "Curated"]
    for i, (model, pages) in enumerate(datasets):
        x = 0.615 + 3.025 * i
        color = [BLUE, TEAL][i]
        label(a, x, 2.468, "(" + ["a", "b"][i] + ")  " + model, 8.95, color, True)
        ax = pane(f, x, 0.533, 2.755, 1.742)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set(
            xlim=[(703, 1930), (2150, 15200)][i],
            ylim=(67, 86.2),
            yticks=[70, 75, 80, 85],
            xticks=[[800, 1100, 1400, 1700], [3000, 6500, 10000, 13500]][i],
        )
        if i:
            ax.set_yticklabels([])
        ax.tick_params(length=2.2, pad=2.8)
        ax.grid(color=GRID, lw=0.55, axis="y")
        for j, (pol, m) in enumerate([("Native", "o"), ("One crop", "s"), ("Two crops", "^")]):
            cost = next(r for r in rows if r["model"] == model and r["policy"] == pol)
            v = float(cost["input_tokens"])
            count = correct(pages, pol)
            y = 100 * count / len(pages)
            ax.plot(v, y, m, ms=6.65, mec="white", mew=0.6, mfc=color, color=color)
            ax.annotate(
                f"{count}/30",
                (v, y),
                xytext=((-7 if j == 2 else 7), 0),
                textcoords="offset points",
                ha="right" if j == 2 else "left",
                va="center",
                fontsize=8.15,
                color=color,
                weight="bold",
            )
    label(a, 0.096, 1.411, "Curated accuracy (%)", 8.35, align="center", rotation=90)
    label(a, 3.459, 0.092, "Mean input tokens per question", 8.45, align="center")
    return f


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("figures"))
    p.add_argument("--stimulus", type=Path, help="v1 confirmation/assets/confirm_00.png")
    p.add_argument("--funsd", type=Path, help="Original FUNSD dataset.zip")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    plots = [
        ("budget-pair", budget_pair),
        ("input-modes", lambda: presentations(args.stimulus)),
        ("selector-advantage", boundaries),
        ("hierarchy", tree),
        ("trajectory-loss", trajectory_loss),
        ("field-examples", lambda: form_examples(args.funsd)),
        ("crop-outcomes", opportunities),
        ("form-contrasts", form_contrasts),
        ("cost-accuracy", efficiency),
    ]
    for n, (name, draw) in enumerate(plots, 1):
        if (n == 2 and not args.stimulus) or (n == 6 and not args.funsd):
            print(f"Figure {n} requires {'--stimulus' if n==2 else '--funsd'}. Skipped.")
            continue
        fig = draw()
        fn = args.out / (name + ".pdf")
        fig.savefig(fn, metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
        print(f"Figure {n}   {fn}")


if __name__ == "__main__":
    main()
