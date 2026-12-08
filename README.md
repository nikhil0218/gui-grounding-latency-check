# gui-grounding-latency-check

I read "Time to Ground: Can GUI Grounding Match Human Efficiency?" (Dang et al., [arXiv:2611.41659](https://arxiv.org/abs/2611.41659)) and wanted the thinking-vs-speed numbers in one place I could poke at. This repo copies the relevant rows of Table 2 into a CSV, recomputes the deltas, and plots them.

I did not run any models. Every number comes from the paper's table. If you want the benchmark itself, use the authors' release.

## What the paper compares

GUI grounding means finding the right spot on a screen for an instruction. The authors time 11 human experts on 9,160 tasks and score models against that human time, not just on whether the click lands in the right place. Table 2 lists each model with "thinking" off (default) and on.

Columns I kept:

| column | meaning |
|---|---|
| `acc_spatial` | Acc-S, the click is in the right place |
| `acc_timely` | Acc, the click is right and it arrived in time |
| `mean_latency_s` | mean seconds per task |
| `h_gate` | the paper's human-referenced efficiency score |

## Results

Three models in Table 2 have both a default and a thinking row.

| model | slower by | Acc-S | Acc | H-GATE |
|---|---|---|---|---|
| ScaleCUA 7B | 3.7x | +2.9 | +4.8 | -7.7 |
| Holo2 8B | 10.1x | -1.7 | -4.7 | -15.5 |
| Qwen3.5 9B | 72.8x | +5.9 | -1.5 | -25.0 |

(Qwen3.5 9B goes from 0.74 s to 53.90 s per task.)

The part that stood out to me: H-GATE drops for all three, by 7.7 to 25.0 points, even where plain accuracy goes up. ScaleCUA actually improves on both accuracy columns and still loses H-GATE. Qwen3.5 gets better at finding the button (28.6 to 34.5) and slightly worse on time-valid Acc (21.7 to 20.2).

![latency vs accuracy](results/latency_vs_acc.png)
![H-GATE](results/hgate_drop.png)
![deltas](results/per_model_deltas.png)

## Limits

- Three pairs is a small sample, so I would not read a rule into it.
- I typed the numbers in by hand from the PDF. If you spot a typo, open an issue.
- The slowdown figure is just the ratio of two latency cells, rounded to one decimal.

## Run it

```
pip install -r requirements.txt
python latency_check.py      # prints the table above
python make_charts.py        # rewrites results/*.png
python -m pytest             # checks the numbers against the CSV
```

## Layout

```
data/          Table 2 rows as CSV
latency_check.py   loading and delta math
make_charts.py     the three figures
tests/             sanity checks on the numbers
results/           figures
```

Code is MIT. The paper is under its own license (CC BY-NC-SA); this repo only holds numbers taken from it, with credit.
