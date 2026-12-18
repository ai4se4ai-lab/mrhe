#!/usr/bin/env python3
"""Statistical figures of the EMSE article, drawn from the stored run outputs.

    python docs/EMSE/figures/make_figures.py

Per-seed values come from hpc/fetched via hpc/scripts/analyze.py. The confidence intervals of the
forest plot are those of the crossed bootstrap in hpc/scripts/stats.py (copied from its output, which
the article's tables also report), because recomputing 4000 replicates per comparison is slow. All
other intervals are 95% percentile bootstrap intervals of the mean over seeds.

Figures are drawn at the text width of svjour3 smallextended (119 mm), so that they are included at
100% and their fonts keep their nominal size on the page. The font is Computer Modern, as in the text.
"""
from __future__ import annotations

import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import MultipleLocator, PercentFormatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "hpc" / "scripts"))
from analyze import load  # noqa: E402
from phi_transfer import phi_rows  # noqa: E402

TW = 4.685  # text width in inches (119 mm)

# Reference palette (dataviz skill), light mode, print. Fixed slots: 30B blue, 27B orange.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
BLUE_L, ORANGE_L = "#d6e7fa", "#fde2d2"
GRAY, GRAY_L, GRAY_XL = "#8a8a8a", "#c8c8c8", "#f0f0f0"
INK, INK2 = "#1a1a1a", "#555555"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "axes.linewidth": 0.6,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelcolor": INK, "ytick.labelcolor": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e4e4e4", "grid.linewidth": 0.5,
    "legend.frameon": False, "legend.handlelength": 1.6, "legend.columnspacing": 1.4,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.015,
})

MODELS = [("qwen3-coder:30b", "30B", BLUE, BLUE_L), ("qwen3.8:27b", "27B", ORANGE, ORANGE_L)]
GROUPS = [("Baselines", ["B0", "B1", "B2", "B0E"]),
          ("Variants", ["B3", "B4", "B6", "B7", "B8", "B10", "B9R"]),
          ("MD-RHE", ["B9"])]
LABEL = {"B0": "B0 static", "B0E": "B0E hand-engineered", "B1": "B1 free-form", "B2": "B2 free-form + gates",
         "B3": "B3 fixed creator", "B4": "B4 no contract", "B6": "B6 never stops", "B7": "B7 no preservation",
         "B8": "B8 no rollback", "B9": "B9 MD-RHE", "B10": "B10 v1", "B9R": "B9R exploratory"}

_rng = random.Random(7)


def boot_ci(xs, n=5000):
    """95% percentile bootstrap interval of the mean."""
    k = len(xs)
    ms = sorted(sum(_rng.choice(xs) for _ in range(k)) / k for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def by_cfg(rows):
    d = defaultdict(list)
    for r in rows:
        d[(r["llm"], r["config"])].append(r)
    return d


def panel_title(ax, text, color):
    """Left-aligned panel title with a short colour key for the model."""
    ax.set_title("      " + text, loc="left", color=INK, pad=4)
    ax.add_line(Line2D([0, 0.045], [1.045, 1.045], transform=ax.transAxes, color=color, lw=2.4,
                       clip_on=False, solid_capstyle="butt"))


def save(fig, name):
    """Save so that the tight bounding box is exactly the text width (figure included at 100%)."""
    for _ in range(3):
        fig.canvas.draw()
        w = fig.get_tightbbox(fig.canvas.get_renderer()).width
        fw, fh = fig.get_size_inches()
        fig.set_size_inches(fw + (TW - 0.03 - w), fh)
        if getattr(fig, "_relayout", None):
            fig._relayout()
    fig.savefig(OUT / name)
    plt.close(fig)


def bottom_legend(fig, handles, y=-0.06, ncol=None):
    fig.legend(handles=handles, loc="lower center", ncol=ncol or len(handles), bbox_to_anchor=(0.5, y))


# ----------------------------------------------------------------------------------------------------
def fig_rates(d):
    """Test resolution rate per configuration: seeds, mean, and 95% bootstrap interval."""
    order = [c for _, cs in GROUPS for c in cs]
    ypos, y = {}, 0.0
    for _, cs in GROUPS:
        for c in cs:
            ypos[c] = y
            y += 1
        y += 0.5
    fig, axes = plt.subplots(1, 2, figsize=(TW, 3.3), sharey=True)
    for ax, (llm, name, col, col_l) in zip(axes, MODELS):
        b0 = st.mean(r["s"]["test"]["q"] for r in d[(llm, "B0")])
        ax.axvline(b0, color=GRAY, lw=0.7, ls=(0, (3, 2)), zorder=1)
        ax.axhspan(ypos["B9"] - 0.45, ypos["B9"] + 0.45, color=col_l, lw=0, zorder=0)
        for c in order:
            qs = [r["s"]["test"]["q"] for r in d.get((llm, c), [])]
            if not qs:
                continue
            yy = ypos[c]
            main = c == "B9"
            mc = col if main else (GRAY if c in GROUPS[0][1] else INK2)
            jit = [yy + 0.2 + ((i * 7) % 5 - 2) * 0.04 for i in range(len(qs))]
            ax.scatter(qs, jit, s=4.5, color=mc, alpha=0.45, lw=0, zorder=2)
            lo, hi = boot_ci(qs)
            m = st.mean(qs)
            ax.plot([lo, hi], [yy - 0.1] * 2, color=mc, lw=1.4, solid_capstyle="round", zorder=3)
            ax.scatter([m], [yy - 0.1], s=17 if main else 12, color=mc, edgecolor="white", lw=0.5, zorder=4)
        panel_title(ax, name, col)
        ax.set_xlim(-0.03, 1.0)
        ax.xaxis.set_major_locator(MultipleLocator(0.2))
        ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Test resolution rate")
    axes[0].set_yticks([ypos[c] for c in order], [LABEL[c] for c in order])
    axes[0].set_ylim(max(ypos.values()) + 0.6, -0.6)
    for gname, cs in GROUPS:
        y0, y1 = ypos[cs[0]] - 0.4, ypos[cs[-1]] + 0.4
        axes[0].plot([-0.86, -0.86], [y0, y1], transform=axes[0].get_yaxis_transform(), color=GRAY_L,
                     lw=0.9, clip_on=False)
        axes[0].text(-0.92, (y0 + y1) / 2, gname, transform=axes[0].get_yaxis_transform(), rotation=90,
                     ha="center", va="center", fontsize=7, color=INK2)
    bottom_legend(fig, [Line2D([], [], color=INK2, marker="o", ms=3.5, lw=1.4, label="mean and 95% CI"),
                        Line2D([], [], color=INK2, marker="o", ms=2.2, lw=0, alpha=0.5, label="one seed"),
                        Line2D([], [], color=GRAY, lw=0.7, ls=(0, (3, 2)), label="mean of B0")], y=-0.04)
    fig._relayout = lambda: fig.tight_layout(rect=(0, 0.045, 1, 1), w_pad=0.8)
    fig._relayout()
    save(fig, "fig_rates.pdf")


# ----------------------------------------------------------------------------------------------------
# (mean, lo, hi, significant after Holm) for 30B and 27B, from hpc/scripts/stats.py (Tables 4 and 6)
MAIN = [("B0 static", (.250, .165, .336, 1), (.330, .239, .421, 1)),
        ("B0E hand-engineered", (.031, -.048, .113, 0), (.165, .091, .246, 1)),
        ("B3 fixed creator", (.048, -.007, .107, 0), (.045, -.007, .120, 0)),
        ("B4 no contract", (.020, -.045, .087, 0), (.298, .204, .389, 1)),
        ("B6 never stops", (-.016, -.091, .058, 0), (-.010, -.043, .016, 0)),
        ("B10 v1", (-.049, -.114, .011, 0), (-.007, -.061, .042, 0))]
ABL = [("No LLM exploration", (.265, .165, .375, 1), None),
       ("Adaptive controller", (.014, -.069, .095, 0), (.058, -.007, .143, 0)),
       ("No rejection feedback", (-.009, -.111, .077, 0), (.040, -.052, .140, 0)),
       (r"No $\Phi$-gate and probe", (-.009, -.076, .054, 0), (.049, -.038, .178, 0)),
       ("Oracle diagnosis", (.021, -.049, .096, 0), None),
       ("No lookahead", (.021, -.037, .087, 0), None),
       ("No screening", (-.026, -.101, .037, 0), None),
       ("No static checks", (-.021, -.109, .060, 0), None),
       ("Learning HOTs only", (-.005, -.099, .081, 0), None)]


def forest(ax, items, title):
    n = len(items)
    for y, (_, a, b) in enumerate(items):
        if y % 2 == 0:
            ax.axhspan(y - 0.5, y + 0.5, color="#f5f5f5", lw=0, zorder=0)
        for est, (_, _, col, _), dy in ((a, MODELS[0], -0.17), (b, MODELS[1], 0.17)):
            if est is None:
                continue
            m, lo, hi, sig = est
            ax.plot([lo, hi], [y + dy] * 2, color=col, lw=1.3, solid_capstyle="round", zorder=2)
            ax.scatter([m], [y + dy], s=19, color=col if sig else "white", edgecolor=col, lw=1.1, zorder=3)
    ax.axvline(0, color=INK2, lw=0.7, zorder=1)
    ax.set_yticks(range(n), [it[0] for it in items])
    ax.set_ylim(n - 0.5, -0.5)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(title, loc="left", color=INK, pad=12)
    ax.set_xlim(-0.15, 0.45)
    ax.xaxis.set_major_locator(MultipleLocator(0.1))
    ax.text(0.45, -0.58, r"B9 better $\rightarrow$", ha="right", va="bottom", fontsize=6.5, color=INK2)
    ax.text(-0.145, -0.58, r"$\leftarrow$ other better", ha="left", va="bottom", fontsize=6.5, color=INK2)


def fig_forest():
    """Differences of mean test rate (B9 minus other) with 95% crossed-bootstrap intervals."""
    fig, axes = plt.subplots(2, 1, figsize=(TW, 4.1), sharex=True,
                             gridspec_kw=dict(height_ratios=[len(MAIN), len(ABL)], hspace=0.3))
    forest(axes[0], MAIN, "(a) B9 against other configurations (ten seeds)")
    forest(axes[1], ABL, "(b) B9 against its ablations (five seeds)")
    axes[1].set_xlabel(r"$\Delta q$ = test rate of B9 $-$ test rate of the other configuration")
    bottom_legend(fig, [Line2D([], [], color=BLUE, marker="o", ms=4, lw=1.3, label="30B"),
                        Line2D([], [], color=ORANGE, marker="o", ms=4, lw=1.3, label="27B"),
                        Line2D([], [], color=INK2, marker="o", ms=4, lw=1.3, label="significant after Holm"),
                        Line2D([], [], color=INK2, marker="o", ms=4, mfc="white", lw=1.3, label="not significant")],
                  y=-0.035)
    save(fig, "fig_forest.pdf")


# ----------------------------------------------------------------------------------------------------
def fig_trajectory(d):
    """Development resolution rate of the current executor at each evolution step."""
    fig, axes = plt.subplots(1, 2, figsize=(TW, 2.2), sharey=True)
    series = [("B9", None), ("B3", INK2), ("B0", GRAY)]
    for ax, (llm, name, col, _) in zip(axes, MODELS):
        ax.axvspan(0.6, 6.5, color=GRAY_XL, lw=0, zorder=0)
        ax.text(3.55, 0.33, "new repositories arrive", ha="center", fontsize=6.5, color=INK2)
        ends = []
        for cfg, c in series:
            c = c or col
            tr = [r["s"]["q_dev_trajectory"] for r in d[(llm, cfg)]]
            n = max(len(t) for t in tr)
            tr = [t + [t[-1]] * (n - len(t)) for t in tr]  # a plateaued run keeps its executor
            xs = list(range(1, n + 1))
            m = [st.mean(t[i] for t in tr) for i in range(n)]
            ci = [boot_ci([t[i] for t in tr], 2000) for i in range(n)]
            ax.fill_between(xs, [a for a, _ in ci], [b for _, b in ci], color=c, alpha=0.15, lw=0)
            ax.plot(xs, m, color=c, lw=1.5 if cfg == "B9" else 1.1, marker="o", ms=2.3, zorder=3)
            ends.append([m[-1], cfg, xs[-1], c])
        ends.sort()
        for i in range(1, len(ends)):  # keep end labels apart
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.055)
        for yv, lab, x, c in ends:
            ax.text(x + 0.35, yv, lab, va="center", fontsize=7, color=col if lab == "B9" else INK)
        panel_title(ax, name, col)
        ax.set_xlabel("Evolution step")
        ax.set_xticks(range(1, 11))
        ax.set_xlim(0.6, 11.3)
        ax.set_ylim(0.3, 1.0)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Development rate")
    bottom_legend(fig, [Line2D([], [], color=INK2, lw=1.1, marker="o", ms=2.3, label="mean over ten seeds"),
                        Patch(color=INK2, alpha=0.2, lw=0, label="95% CI")], y=-0.07)
    fig._relayout = lambda: fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.8)
    fig._relayout()
    save(fig, "fig_trajectory.pdf")


# ----------------------------------------------------------------------------------------------------
def fig_phi():
    """Creator quality of the first and last creator of each B9 seed."""
    rows = phi_rows("phiv3")
    fig, axes = plt.subplots(1, 2, figsize=(TW, 2.25), sharey=True)
    for ax, (llm, name, col, _) in zip(axes, MODELS):
        seeds = sorted(s for (src, ver, l, s) in rows if (src, ver, l) == ("B9", "last", llm)
                       and ("B9", "first", llm, s) in rows)
        f = [rows[("B9", "first", llm, s)]["phi"] for s in seeds]
        la = [rows[("B9", "last", llm, s)]["phi"] for s in seeds]
        up = sum(b > a + 1e-9 for a, b in zip(f, la))
        for a, b in zip(f, la):
            c = col if b > a + 1e-9 else GRAY
            ax.plot([0, 1], [a, b], color=c, lw=0.8, alpha=0.75, marker="o", ms=2.6, mew=0, zorder=2)
        for x, vals in ((0, f), (1, la)):
            m = st.mean(vals)
            lo, hi = boot_ci(vals)
            xx = x - 0.14 if x == 0 else x + 0.14
            ax.plot([xx, xx], [lo, hi], color=INK, lw=1.3, solid_capstyle="round", zorder=4)
            ax.scatter([xx], [m], marker="D", s=18, color=INK, zorder=5)
            ax.text(xx - 0.07 if x == 0 else xx + 0.07, m, f"{m:.3f}", ha="right" if x == 0 else "left",
                    va="center", fontsize=7, color=INK)
        ax.set_xticks([0, 1], [r"First creator $\mathcal{C}_0$", "Last creator"])
        ax.set_xlim(-0.6, 1.6)
        ax.set_ylim(0, 0.47)
        panel_title(ax, f"{name}: {up} of {len(seeds)} seeds improve", col)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel(r"Creator quality $\Phi$")
    bottom_legend(fig, [Line2D([], [], color=INK2, lw=0.8, marker="o", ms=2.6, label="one seed (coloured if it improves)"),
                        Line2D([], [], color=INK, marker="D", ms=3.5, lw=1.3, label="mean and 95% CI")], y=-0.07)
    fig._relayout = lambda: fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.8)
    fig._relayout()
    save(fig, "fig_phi.pdf")


# ----------------------------------------------------------------------------------------------------
def pareto(pts):
    """Configurations that no cheaper configuration beats in rate, sorted by cost."""
    front, best = [], -1.0
    for x, y, c in sorted(pts):
        if y > best:
            front.append((x, y, c))
            best = y
    return front


def fig_cost(d):
    """Evolution cost against test resolution rate (means over seeds, 95% CIs on both axes)."""
    cfgs = ["B0", "B0E", "B2", "B3", "B4", "B6", "B7", "B8", "B9", "B10"]
    offs = {"30B": {"B0": (0, 7), "B2": (5, -4), "B0E": (-5, 4), "B3": (5, -5), "B4": (5, -4), "B6": (5, 4),
                    "B7": (-5, 4), "B8": (5, 5), "B9": (6, -5), "B10": (-5, 5)},
            "27B": {"B0": (0, 7), "B2": (5, -4), "B0E": (-5, 4), "B3": (-5, 3), "B4": (5, -4), "B6": (6, 4),
                    "B7": (3, -8), "B8": (6, -3), "B9": (-6, 4), "B10": (-2, 8)}}
    fig, axes = plt.subplots(1, 2, figsize=(TW, 2.6), sharey=True)
    for ax, (llm, name, col, _) in zip(axes, MODELS):
        pts = []
        for cfg in cfgs:
            rs = d[(llm, cfg)]
            xs = [r["s"]["evolution_tokens"] / 1e6 for r in rs]
            ys = [r["s"]["test"]["q"] for r in rs]
            x, y = st.mean(xs), st.mean(ys)
            pts.append((x, y, cfg))
            main = cfg == "B9"
            c = col if main else (GRAY if cfg in ("B0", "B2", "B0E") else INK2)
            yl, yh = boot_ci(ys, 2000)
            ax.plot([x, x], [yl, yh], color=c, lw=0.7, alpha=0.55, zorder=2)
            ax.scatter([x], [y], s=24 if main else 13, color=c, zorder=4, edgecolors="white", lw=0.6)
            o = offs[name][cfg]
            ax.annotate(cfg, (x, y), xytext=o, textcoords="offset points", fontsize=7,
                        ha="right" if o[0] < 0 else ("center" if o[0] == 0 else "left"),
                        va="center", color=col if main else INK, zorder=5)
        fr = pareto(pts)
        ax.plot([p[0] for p in fr], [p[1] for p in fr], color=GRAY, lw=0.8, ls=(0, (2, 1.5)), zorder=1)
        panel_title(ax, name, col)
        ax.set_xlabel("Evolution tokens per run (millions)")
        ax.set_xlim(0, 1.05)
        ax.set_ylim(0.38, 0.95)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    axes[0].set_ylabel("Test resolution rate")
    bottom_legend(fig, [Line2D([], [], color=INK2, marker="o", ms=3.2, lw=0.7, label="mean and 95% CI of the rate"),
                        Line2D([], [], color=GRAY, lw=0.8, ls=(0, (2, 1.5)), label="cost-quality frontier")], y=-0.07)
    fig._relayout = lambda: fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.8)
    fig._relayout()
    save(fig, "fig_cost.pdf")


# ----------------------------------------------------------------------------------------------------
def fig_funnel(d):
    """Where executor candidates are stopped, as a share of all evaluated proposals."""
    stages = [("structural_reject", "stopped by static checks", GRAY_L, INK),
              ("screened_out", "stopped by screening", ORANGE, "white"),
              ("contract_reject", "stopped by the contract", AQUA, INK),
              ("accepted", "accepted", BLUE, "white")]
    groups = [("qwen3-coder:30b", "B10", "v1 (B10), 30B"), ("qwen3-coder:30b", "B9", "MD-RHE (B9), 30B"),
              ("qwen3.8:27b", "B10", "v1 (B10), 27B"), ("qwen3.8:27b", "B9", "MD-RHE (B9), 27B")]
    ys = [0, 1, 2.3, 3.3]
    fig, ax = plt.subplots(figsize=(TW, 1.7))
    for y, (llm, cfg, _) in zip(ys, groups):
        tot = defaultdict(float)
        for r in d[(llm, cfg)]:
            for k, *_ in stages:
                tot[k] += r["s"]["counters"].get(k, 0)
        s = sum(tot.values())
        left = 0.0
        for k, _, c, tc in stages:
            w = tot[k] / s
            ax.barh(y, w, left=left, color=c, height=0.7, edgecolor="white", lw=0.8)
            if w >= 0.05:
                ax.text(left + w / 2, y, f"{w:.0%}", ha="center", va="center", fontsize=7, color=tc)
            left += w
        ax.text(1.012, y, f"$n$ = {int(s)}", va="center", fontsize=7, color=INK2)
    ax.set_yticks(ys, [g[2] for g in groups])
    ax.set_ylim(3.85, -0.5)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_axisbelow(True)
    ax.set_xlabel("Share of evaluated executor candidates (ten seeds pooled)")
    ax.legend(handles=[Patch(color=c, label=n) for _, n, c, _ in stages], loc="lower center", ncol=4,
              bbox_to_anchor=(0.45, 1.0), handlelength=1.0, columnspacing=1.0)
    save(fig, "fig_funnel.pdf")


def main():
    d = by_cfg(load(["mainv3", "engineered", "b9r"]))
    fig_rates(d)
    fig_forest()
    fig_trajectory(d)
    fig_phi()
    fig_cost(d)
    fig_funnel(d)
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
