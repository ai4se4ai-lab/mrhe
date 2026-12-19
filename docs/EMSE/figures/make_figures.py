#!/usr/bin/env python3
"""Draw every result figure of the manuscript from docs/EMSE/analysis/results.json.

    .venv/bin/python docs/EMSE/analysis/export.py       # numbers
    .venv/bin/python docs/EMSE/figures/make_figures.py  # figures

Figures are drawn at the text width of svjour3 smallextended (119 mm) with Computer Modern text (matplotlib mathtext),
so fonts appear at their true size in the article.  No number is typed in by hand.
"""
from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
R = json.loads((HERE.parent / "analysis" / "results.json").read_text())

MM = 1 / 25.4
W = 119 * MM
BLUE, ORANGE, AQUA, GRAY, INK, MUTED = "#257de0", "#f47230", "#00b894", "#8a8a8a", "#191919", "#666666"
COL = {"B0": GRAY, "B3": ORANGE, "B9": BLUE, "B0E": AQUA, "B6": "#6a4ce2", "B10": "#ee7fac"}
MARK = {"B0": "s", "B3": "^", "B9": "o", "B0E": "D", "B6": "v", "B10": "P"}

mpl.rcParams.update({
    "text.usetex": False, "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True, "axes.unicode_minus": False, "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.5,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "legend.frameon": False, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.01, "pdf.fonttype": 42,
})


def boot_mean_ci(xs, n=4000, seed=0):
    rng = np.random.default_rng(seed)
    xs = np.asarray(xs, float)
    reps = rng.choice(xs, (n, len(xs))).mean(1)
    return xs.mean(), *np.percentile(reps, [2.5, 97.5])


def grid(ax, axis="y"):
    ax.grid(axis=axis, color="#e6e6e6", lw=0.4)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------------ Fig. rates: B0, B3, B9 (+B0E) per model
def fig_rates():
    models = ["30B", "27B", "Devstral", "7B"]
    fig, axes = plt.subplots(1, 4, figsize=(W, 1.95), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, m in zip(axes, models):
        cfgs = [c for c in ("B0", "B3", "B9", "B0E") if c in R["rates"][m]]
        for i, c in enumerate(cfgs):
            q = [r["q"] * 100 for r in R["rates"][m][c]]
            jit = (np.random.default_rng(i).random(len(q)) - 0.5) * 0.28
            ax.scatter(i + jit, q, s=7, color=COL[c], alpha=0.45, lw=0, marker=MARK[c], zorder=2)
            mu, lo, hi = boot_mean_ci(q)
            ax.errorbar(i + 0.33, mu, yerr=[[mu - lo], [hi - mu]], fmt=MARK[c], ms=4.2, color=COL[c],
                        mec="white", mew=0.6, elinewidth=1.0, capsize=0, zorder=3)
        ax.set_xticks(range(len(cfgs)), cfgs)
        ax.set_xlim(-0.5, len(cfgs) - 0.3)
        n = len(R["rates"][m]["B9"])
        ax.set_title(rf"{m} ({n} seeds)", color=INK)
        grid(ax)
    axes[0].set_ylabel(r"Test resolution rate (%)")
    axes[0].set_ylim(0, 100)
    save(fig, "fig_rates")


# ------------------------------------------------------------------ Fig. forest: B9 minus comparator
def fig_forest():
    C = R["contrasts"]
    rows_a = [("30B", "B0"), ("30B", "B3"), ("30B", "B6"), ("30B", "B10"), ("30B", "B0E"),
              ("27B", "B0"), ("27B", "B3"), ("27B", "B6"), ("27B", "B10"), ("27B", "B0E"),
              ("Devstral", "B0"), ("Devstral", "B3"), ("7B", "B0"), ("7B", "B3")]
    names = {"A_no_explore": "No exploration", "A_adaptive": "Adaptive controller", "A_no_feedback": "No feedback",
             "A_no_phigate": r"No $\hat\Phi$-gate", "A_oracle": "Oracle diagnosis", "A_no_lookahead": "No lookahead",
             "A_no_screening": "No screening", "A_no_static": "No static checks", "A_learn_only": "Learning HOTs only"}
    rows_b = [("30B", k) for k in names] + [("27B", k) for k in ("A_adaptive", "A_no_feedback", "A_no_phigate")]

    def get(m, o):
        return next(c for c in C if c["model"] == m and c["other"] == o and c.get("ref", "B9") == "B9")

    fig, axes = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw={"wspace": 0.95})
    for ax, rows, title, lab in ((axes[0], rows_a, "(a) B9 against baselines", lambda m, o: f"{m}  vs {o}"),
                                 (axes[1], rows_b, "(b) B9 against its ablations (5 seeds)",
                                  lambda m, o: f"{m}  {names[o]}")):
        for i, (m, o) in enumerate(rows):
            c = get(m, o)
            y = -i
            sig = c["p_holm"] is not None and c["p_holm"] < 0.05
            col = {"30B": BLUE, "27B": ORANGE, "Devstral": AQUA, "7B": GRAY}[m]
            ax.plot([c["ci"][0] * 100, c["ci"][1] * 100], [y, y], color=col, lw=1.0)
            ax.plot(c["dq"] * 100, y, "o", ms=3.8, color=col if sig else "white", mec=col, mew=0.9)
        ax.axvline(0, color=MUTED, lw=0.5, ls=(0, (2, 2)))
        ax.set_yticks([-i for i in range(len(rows))], [lab(m, o) for m, o in rows])
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel(r"B9 minus comparator (points)")
        ax.set_title(title, loc="left", color=INK)
        grid(ax, "x")
    save(fig, "fig_forest")


# ------------------------------------------------------------------ Fig. trajectory: development rate by step
def fig_trajectory():
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.0), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, m in zip(axes, ("30B", "27B")):
        for c in ("B3", "B6", "B9"):
            runs = R["rates"][m][c]
            steps = 10
            M = np.full((len(runs), steps), np.nan)
            for k, r in enumerate(runs):
                tr = r["q_dev_trajectory"]
                for t in range(steps):
                    M[k, t] = tr[min(t, len(tr) - 1)] if tr else np.nan      # suspended runs keep their last value
            mu = M.mean(0) * 100
            lo, hi = zip(*[boot_mean_ci(M[:, t] * 100)[1:] for t in range(steps)])
            x = np.arange(1, steps + 1)
            ax.fill_between(x, lo, hi, color=COL[c], alpha=0.13, lw=0)
            ax.plot(x, mu, color=COL[c], lw=1.4, marker=MARK[c], ms=3, label=c)
            if c == "B9":
                active = [sum(len(r["q_dev_trajectory"]) > t for r in runs) for t in range(steps)]
                for t, a in enumerate(active):
                    if a < len(runs):
                        ax.text(t + 1, 96.5, f"{a}", ha="center", va="bottom", fontsize=6, color=BLUE)
        ax.axvspan(0.6, 6.4, color="#f2f2f2", lw=0, zorder=0)
        ax.set_title(m, color=INK)
        ax.set_xticks(range(1, 11))
        ax.set_xlabel("Evolution step")
        ax.set_ylim(47, 100)
        grid(ax)
    axes[0].set_ylabel(r"Development rate (%)")
    axes[1].legend(loc="lower right", ncol=3, handlelength=1.5, columnspacing=1.0)
    save(fig, "fig_trajectory")


# ------------------------------------------------------------------ Fig. phi: first versus last creator
def fig_phi():
    rows = R["phi"]["rows"]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.0), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, m in zip(axes, ("30B", "27B")):
        f = {r["seed"]: r["phi"] * 100 for r in rows if r["model"] == m and r["src"] == "B9" and r["version"] == "first"}
        l_ = {r["seed"]: r["phi"] * 100 for r in rows if r["model"] == m and r["src"] == "B9" and r["version"] == "last"}
        seeds = sorted(set(f) & set(l_))
        for s in seeds:
            up = l_[s] > f[s]
            ax.plot([0, 1], [f[s], l_[s]], color=BLUE if up else GRAY, lw=0.8, alpha=0.8, marker="o", ms=2.8,
                    mec="white", mew=0.4)
        for x, d in ((0, f), (1, l_)):
            mu, lo, hi = boot_mean_ci([d[s] for s in seeds])
            ax.errorbar(x + (-0.12 if x == 0 else 0.12), mu, yerr=[[mu - lo], [hi - mu]], fmt="D", ms=4,
                        color=INK, elinewidth=1.0)
        t = next(t for t in R["phi"]["tests"] if t["model"] == m and t["label"] == "B9 last - first")
        ax.set_title(rf"{m}: $\Delta\Phi$ = {t['mean'] * 100:+.1f}, {t['positive']} of {len(seeds)} seeds up",
                     color=INK)
        ax.set_xticks([0, 1], ["First creator", "Last creator"])
        ax.set_xlim(-0.35, 1.35)
        ax.axhline(0, color=MUTED, lw=0.5, ls=(0, (2, 2)))
        grid(ax)
    axes[0].set_ylabel(r"$\Phi$, gain on unfamiliar executors (points)")
    save(fig, "fig_phi")


# ------------------------------------------------------------------ Fig. funnel: fate of executor candidates
def fig_funnel():
    cfgs = [("30B", "B3"), ("30B", "B9"), ("30B", "B10"), ("30B", "A_no_screening"),
            ("27B", "B3"), ("27B", "B9"), ("27B", "B10")]
    lab = {"A_no_screening": "B9 no screening"}
    parts = [("Static failure", "structural_reject", "#b5b5b5"), ("Screened out", "screened_out", ORANGE),
             ("Contract reject", "contract_reject", "#f2a600"), ("Accepted", "accepted", BLUE)]
    fig, ax = plt.subplots(figsize=(W, 2.1))
    for i, (m, c) in enumerate(cfgs):
        rs = R["rates"][m][c]
        left = 0.0
        tot = mean(sum(r["counters"].get(k, 0) for _, k, _ in parts) for r in rs)
        for name, k, col in parts:
            v = mean(r["counters"].get(k, 0) for r in rs)
            ax.barh(-i, v, left=left, color=col, height=0.62, edgecolor="white", lw=0.8,
                    label=name if i == 0 else None)
            if v / max(tot, 1) > 0.09:
                ax.text(left + v / 2, -i, f"{v:.1f}", ha="center", va="center", fontsize=6,
                        color="white" if col in (BLUE, ORANGE) else INK)
            left += v
        ax.text(left + 0.4, -i, f"{len(rs)} runs", va="center", fontsize=6, color=MUTED)
    ax.set_yticks([-i for i in range(len(cfgs))], [f"{m}  {lab.get(c, c)}" for m, c in cfgs])
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Executor candidates per run (mean)")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.45, 1.17), handlelength=1.0, columnspacing=1.0)
    grid(ax, "x")
    save(fig, "fig_funnel")


# ------------------------------------------------------------------ Fig. cost: evolution cost against rate
def fig_cost():
    cfgs = ["B0", "B3", "B4", "B6", "B7", "B8", "B9", "B10", "B0E"]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw={"wspace": 0.32})
    ax = axes[0]
    for m, col, mk in (("30B", BLUE, "o"), ("27B", ORANGE, "s")):
        for c in cfgs:
            rs = R["rates"][m][c]
            x = mean(r["evolution_tokens"] for r in rs) / 1e6
            q = [r["q"] * 100 for r in rs]
            mu, lo, hi = boot_mean_ci(q)
            big = c in ("B0", "B3", "B9", "B0E", "B6")
            ax.errorbar(x, mu, yerr=[[mu - lo], [hi - mu]], fmt=mk, ms=4 if big else 2.8, color=col,
                        mfc=col if big else "white", elinewidth=0.6, alpha=0.95)
            if big:
                off = {"B0": (4, 2), "B3": (4, -8), "B9": (4, 2), "B0E": (-17, 3) if m == "27B" else (2, -9), "B6": (4, -8)}[c]
                ax.annotate(c, (x, mu), xytext=off, textcoords="offset points",
                            fontsize=6, color=INK)
    ax.set_xlabel("Evolution tokens (millions)")
    ax.set_ylabel(r"Test resolution rate (%)")
    ax.set_title("(a) Cost of evolving", loc="left", color=INK)
    ax.plot([], [], "o", color=BLUE, ms=4, label="30B")
    ax.plot([], [], "s", color=ORANGE, ms=4, label="27B")
    ax.legend(loc="lower right")
    grid(ax, "both")
    ax = axes[1]
    show = ["B0", "B3", "B9", "B0E"]
    xs = np.arange(len(show))
    for j, (m, col) in enumerate((("30B", BLUE), ("27B", ORANGE))):
        v = [mean(r["test_tokens_per_task"] for r in R["rates"][m][c]) / 1000 for c in show]
        ax.bar(xs + (j - 0.5) * 0.36, v, width=0.34, color=col, edgecolor="white", lw=0.6, label=m)
    ax.set_xticks(xs, show)
    ax.set_ylabel("Tokens per test task (thousands)")
    ax.set_title("(b) Cost of running", loc="left", color=INK)
    ax.legend(loc="upper left")
    grid(ax)
    save(fig, "fig_cost")


if __name__ == "__main__":
    for f in (fig_rates, fig_forest, fig_trajectory, fig_phi, fig_funnel, fig_cost):
        f()
