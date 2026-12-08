# gui-grounding-latency-check

I read "Time to Ground: Can GUI Grounding Match Human Efficiency?" (Dang et al., [arXiv:2611.41659](https://arxiv.org/abs/2611.41659)) and wanted to know what "thinking" does to a GUI grounding model: does reasoning first make it better at clicking the right spot, or just slower?

The paper times models against 11 human experts and reports latency next to accuracy, but I wanted per-task rows I could poke at, so I ran a small check myself. This repo has both: my run (raw CSV included) and the paper's Table 2 rows for context.

## What I ran

- Model: Qwen2.5-VL-3B-Instruct (open weights, fp16), on one Tesla T4 (Kaggle)
- Tasks: 48 from ScreenSpot test, seeded sample (seed 0)
- Two prompts over the exact same tasks: `default` asks for the click point and nothing else; `reasoning` asks it to think step by step first, then answer
- Greedy decoding; full runner in `bench/bench.py`, config in `bench/run_config.json`

## Results

| mode | tasks | accuracy | mean | median | tokens gen. | parsed |
|---|---|---|---|---|---|---|
| default | 48 | 79.2% | 2.10s | 1.78s | 17.5 | 91.7% |
| reasoning | 48 | 37.5% | 10.34s | 10.26s | 155.3 | 89.6% |

Reasoning first made the model **4.9x slower and less than half as accurate**.

![my run](results/own_run.png)

The accuracy drop is not a parsing artifact; both modes parse at ~90%. Reading the raw outputs, the reasoning mode talks itself out of looking. Failures end with a confident guess at a generic spot, "the approximate middle of the screen," instead of a located element. The default mode just looks and clicks.

## Limits

- A few answers in both modes come out as 4-coordinate boxes instead of a point; the parser reads the last (x, y) pair. It hits both modes and does not change the conclusion, but it is in the raw CSV if you want to check.
- 48 tasks, one 3B model, one GPU, one evening. Small sample on purpose; treat it as a reproducible probe, not a leaderboard.
- This is not the paper's benchmark. They test bigger models (their Qwen3.5 9B row goes from 0.74s to 53.90s with thinking on) and score against human reaction time. Different harness, same direction.

## What the paper itself says

Table 2 lists three models with both a default and a thinking row. I copied the numbers into `data/table2_screenspot_efficiency.csv` and recompute the deltas here (none of this part is my measurement):

| model | slower by | Acc-S | Acc | H-GATE |
|---|---|---|---|---|
| ScaleCUA 7B | 3.7x | +2.9 | +4.8 | -7.7 |
| Holo2 8B | 10.1x | -1.7 | -4.7 | -15.5 |
| Qwen3.5 9B | 72.8x | +5.9 | -1.5 | -25.0 |

H-GATE, the paper's human-referenced efficiency score, drops for all three, by 7.7 to 25.0 points, even where plain accuracy goes up. ScaleCUA improves on both accuracy columns and still loses H-GATE.

![latency vs accuracy](results/latency_vs_acc.png)
![H-GATE](results/hgate_drop.png)
![deltas](results/per_model_deltas.png)

## Run it

```
pip install -r requirements.txt
python analyze_run.py       # recomputes my summary from bench/results.csv
python latency_check.py     # prints the paper Table 2 deltas
python make_charts.py       # rewrites results/*.png
python -m pytest            # checks both sets of numbers
```

`bench/bench.py` is the exact script that produced `bench/results.csv`. It needs a GPU and Hugging Face access; the analysis and charts run anywhere.

## Layout

```
bench/           my run: bench.py, results.csv (96 rows), summary.csv, run_config.json
analyze_run.py   recompute the summary from the raw rows
data/            paper Table 2 rows as CSV
latency_check.py paper numbers: loading and delta math
make_charts.py   the four figures
tests/           sanity checks on both data sets
results/         figures
```

Code is MIT. The paper is under its own license (CC BY-NC-SA); this repo quotes numbers from its Table 2 with credit, and everything in `bench/` is my own measurement.
