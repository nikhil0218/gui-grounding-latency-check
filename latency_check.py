"""Small helpers for working with the Table 2 numbers from arXiv:2611.41659."""
import csv
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).parent / "data" / "table2_screenspot_efficiency.csv"


@dataclass(frozen=True)
class Row:
    model: str
    size: str
    setting: str
    acc_spatial: float
    acc_timely: float
    mean_latency_s: float
    h_gate: float

    @property
    def name(self):
        return f"{self.model} {self.size}"


@dataclass(frozen=True)
class Pair:
    name: str
    default: Row
    thinking: Row

    @property
    def slowdown(self):
        return self.thinking.mean_latency_s / self.default.mean_latency_s

    @property
    def d_spatial(self):
        return self.thinking.acc_spatial - self.default.acc_spatial

    @property
    def d_timely(self):
        return self.thinking.acc_timely - self.default.acc_timely

    @property
    def d_hgate(self):
        return self.thinking.h_gate - self.default.h_gate


def load(path=DATA):
    with open(path, newline="") as f:
        return [
            Row(r["model"], r["size"], r["setting"], float(r["acc_spatial"]),
                float(r["acc_timely"]), float(r["mean_latency_s"]), float(r["h_gate"]))
            for r in csv.DictReader(f)
        ]


def human(rows):
    return next(r for r in rows if r.model.startswith("Human"))


def pairs(rows):
    by_key = {(r.name, r.setting): r for r in rows}
    names = [r.name for r in rows if r.setting == "thinking"]
    return [Pair(n, by_key[(n, "default")], by_key[(n, "thinking")]) for n in names]


def summary(rows):
    lines = [f"{'model':<14}{'slowdown':>9}{'d spatial':>11}{'d timely':>10}{'d H-GATE':>10}"]
    for p in pairs(rows):
        lines.append(f"{p.name:<14}{p.slowdown:>8.1f}x{p.d_spatial:>+11.1f}{p.d_timely:>+10.1f}{p.d_hgate:>+10.1f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summary(load()))
