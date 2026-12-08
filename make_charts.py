"""Draw the three figures in results/ from the CSV."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from latency_check import load, pairs, human

OUT = Path(__file__).parent / "results"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#2f6db5", "#d9682b", "#6b6b6b"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
SRC = "Numbers: Table 2, arXiv:2611.41659 (not re-run)"


def latency_vs_accuracy(rows):
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for p in pairs(rows):
        ax.annotate("", xy=(p.thinking.mean_latency_s, p.thinking.acc_timely),
                    xytext=(p.default.mean_latency_s, p.default.acc_timely),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))
        ax.scatter(p.default.mean_latency_s, p.default.acc_timely, color=BLUE, s=55, zorder=3)
        ax.scatter(p.thinking.mean_latency_s, p.thinking.acc_timely, color=ORANGE, s=55, zorder=3)
        ax.annotate(p.name, (p.default.mean_latency_s, p.default.acc_timely), textcoords="offset points", xytext=(8, -14), fontsize=9)
    ax.scatter([], [], color=BLUE, label="default")
    ax.scatter([], [], color=ORANGE, label="thinking")
    ax.set_xscale("log")
    ax.set_xlabel("mean time per task (s, log scale)")
    ax.set_ylabel("Acc (time-valid, %)"); ax.set_ylim(12, 24); ax.set_xlim(0.5, 90)
    ax.set_title("Time per task vs time-valid accuracy, default to thinking")
    ax.legend(frameon=False)
    fig.text(0.01, 0.01, SRC, fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "latency_vs_acc.png", dpi=170)


def hgate_bars(rows):
    ps = pairs(rows)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    x = range(len(ps)); w = 0.36
    ax.bar([i - w / 2 for i in x], [p.default.h_gate for p in ps], w, color=BLUE, label="default")
    ax.bar([i + w / 2 for i in x], [p.thinking.h_gate for p in ps], w, color=ORANGE, label="thinking")
    for i, p in enumerate(ps):
        ax.text(i, max(p.default.h_gate, p.thinking.h_gate) + 2, f"{p.d_hgate:+.1f}", ha="center", fontweight="bold")
    ax.axhline(human(rows).h_gate, color=GREY, ls="--", lw=1)
    ax.text(len(ps) - 0.5, human(rows).h_gate + 1.2, "human reference", ha="right", fontsize=9, color=GREY)
    ax.set_xticks(list(x)); ax.set_xticklabels([p.name for p in ps])
    ax.set_ylabel("H-GATE"); ax.set_ylim(0, 85)
    ax.set_title("H-GATE falls for all three models when thinking is on")
    ax.legend(frameon=False, loc="upper left", ncol=2)
    fig.text(0.01, 0.01, SRC, fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "hgate_drop.png", dpi=170)


def deltas(rows):
    ps = pairs(rows)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    x = range(len(ps)); w = 0.27
    ax.bar([i - w for i in x], [p.d_spatial for p in ps], w, color=BLUE, label="Acc-S (finds the button)")
    ax.bar(list(x), [p.d_timely for p in ps], w, color=ORANGE, label="Acc (time-valid)")
    ax.bar([i + w for i in x], [p.d_hgate for p in ps], w, color=GREY, label="H-GATE")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(list(x)); ax.set_xticklabels([f"{p.name}\n({p.slowdown:.1f}x slower)" for p in ps])
    ax.set_ylabel("change, default to thinking (points)")
    ax.set_title("What thinking changed, per model")
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.text(0.01, 0.01, SRC, fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "per_model_deltas.png", dpi=170)


if __name__ == "__main__":
    rows = load()
    latency_vs_accuracy(rows); hgate_bars(rows); deltas(rows)
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
