import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analyze_run import load_rows, summarize

BENCH = Path(__file__).resolve().parent.parent / "bench"


def test_run_has_48_tasks_per_mode():
    rows = load_rows()
    assert len(rows) == 96
    assert sum(r["mode"] == "default" for r in rows) == 48
    assert sum(r["mode"] == "reasoning" for r in rows) == 48


def test_summary_csv_matches_recompute():
    """The checked-in summary.csv must match a fresh recompute from results.csv."""
    s = summarize(load_rows())
    with open(BENCH / "summary.csv", newline="") as f:
        stored = {r["mode"]: r for r in csv.DictReader(f)}
    for mode in ("default", "reasoning"):
        assert round(s[mode]["accuracy"], 3) == float(stored[mode]["accuracy"])
        assert round(s[mode]["mean_seconds"], 3) == float(stored[mode]["mean_seconds"])
        assert round(s[mode]["median_seconds"], 3) == float(stored[mode]["median_seconds"])
        assert round(s[mode]["parse_rate"], 3) == float(stored[mode]["parse_rate"])
    assert float(stored["reasoning"]["time_ratio_vs_default"]) == 4.9


def test_headline_numbers():
    s = summarize(load_rows())
    assert round(s["default"]["accuracy"], 3) == 0.792
    assert round(s["reasoning"]["accuracy"], 3) == 0.375
    assert round(s["default"]["mean_seconds"], 3) == 2.101
    assert round(s["reasoning"]["mean_seconds"], 3) == 10.344


def test_parse_rate_is_high_in_both_modes():
    """Guard for the README footnote: the accuracy gap is not a parse artifact."""
    s = summarize(load_rows())
    assert s["default"]["parse_rate"] >= 0.90
    assert s["reasoning"]["parse_rate"] >= 0.89
