import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from latency_check import load, pairs, human


def test_three_pairs():
    assert [p.name for p in pairs(load())] == ["ScaleCUA 7B", "Holo2 8B", "Qwen3.5 9B"]


def test_qwen_numbers_match_table():
    q = {p.name: p for p in pairs(load())}["Qwen3.5 9B"]
    assert round(q.d_spatial, 1) == 5.9
    assert round(q.d_timely, 1) == -1.5
    assert round(q.d_hgate, 1) == -25.0
    assert round(q.slowdown, 1) == 72.8


def test_hgate_drops_between_7_7_and_25_0():
    d = sorted(round(p.d_hgate, 1) for p in pairs(load()))
    assert d == [-25.0, -15.5, -7.7]


def test_human_row_present():
    assert human(load()).mean_latency_s == 2.35
