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




def own_run():
    """Per-task times and accuracy from the run in bench/ (Tesla T4, my run)."""
    import csv
    from analyze_run import load_rows, summarize

    rows = load_rows()
    s = summarize(rows)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.6), gridspec_kw={"width_ratios": [1.5, 1]})
    for i, mode in enumerate(("default", "reasoning")):
        rs = [r for r in rows if r["mode"] == mode]
        hit = [float(r["seconds"]) for r in rs if r["hit"] == "1"]
        miss = [float(r["seconds"]) for r in rs if r["hit"] == "0"]
        ax1.scatter([i] * len(hit), hit, color=BLUE if mode == "default" else ORANGE, s=34, zorder=3)
        ax1.scatter([i] * len(miss), miss, color=GREY, s=34, marker="x", zorder=3)
        m = s[mode]["mean_seconds"]
        ax1.hlines(m, i - 0.22, i + 0.22, color="black", lw=1.6)
        ax1.text(i, m * 1.12, f"mean {m:.1f}s", ha="center", fontsize=9)
    ax1.set_yscale("log")
    ax1.set_xticks([0, 1]); ax1.set_xticklabels(["default", "reasoning"])
    ax1.set_xlim(-0.5, 1.5)
    ax1.set_ylabel("seconds per task (log scale)")
    ax1.set_title("Every task, timed")
    labels = ["default", "reasoning"]
    accs = [s[m]["accuracy"] * 100 for m in labels]
    ax2.bar([0, 1], accs, 0.5, color=[BLUE, ORANGE])
    for i, a in enumerate(accs):
        ax2.text(i, a + 2, f"{a:.0f}%", ha="center", fontweight="bold")
    ax2.set_xticks([0, 1]); ax2.set_xticklabels(labels)
    ax2.set_ylim(0, 100); ax2.set_ylabel("click accuracy (%)")
    ax2.set_title("Accuracy over the same tasks")
    fig.suptitle("Qwen2.5-VL-3B on 48 ScreenSpot tasks: 4.9x slower with reasoning, less than half as accurate", fontsize=12)
    fig.text(0.01, 0.01, "My run on one Tesla T4 (Kaggle), seed 0. Raw rows: bench/results.csv", fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(OUT / "own_run.png", dpi=170)


if __name__ == "__main__":
    rows = load()
    latency_vs_accuracy(rows); hgate_bars(rows); deltas(rows); own_run()
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
