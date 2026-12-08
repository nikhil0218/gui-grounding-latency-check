"""Recompute the summary table from bench/results.csv (the run I did myself).

Nothing here trusts bench/summary.csv: every number below is derived from the
per-task rows, so you can check the summary against the raw log.
"""
import csv
from pathlib import Path
from statistics import mean, median

BENCH = Path(__file__).parent / "bench"


def load_rows(path=BENCH / "results.csv"):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def summarize(rows):
    out = {}
    for mode in ("default", "reasoning"):
        r = [x for x in rows if x["mode"] == mode]
        out[mode] = {
            "tasks": len(r),
            "accuracy": mean(int(x["hit"]) for x in r),
            "mean_seconds": mean(float(x["seconds"]) for x in r),
            "median_seconds": median(float(x["seconds"]) for x in r),
            "mean_new_tokens": mean(int(x["new_tokens"]) for x in r),
            "parse_rate": mean(int(x["parsed"]) for x in r),
        }
    return out


def report(rows):
    s = summarize(rows)
    head = f"{'mode':<10}{'tasks':>6}{'accuracy':>10}{'mean_s':>9}{'median_s':>10}{'tokens':>8}{'parsed':>8}"
    lines = [head]
    for mode, m in s.items():
        lines.append(
            f"{mode:<10}{m['tasks']:>6}{m['accuracy'] * 100:>9.1f}%{m['mean_seconds']:>9.3f}"
            f"{m['median_seconds']:>10.3f}{m['mean_new_tokens']:>8.1f}{m['parse_rate'] * 100:>7.1f}%"
        )
    ratio = s["reasoning"]["mean_seconds"] / s["default"]["mean_seconds"]
    lines.append(f"slowdown, reasoning vs default: {ratio:.1f}x")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(load_rows()))
