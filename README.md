[![make.fun · u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb) [![rank](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/krisdwiantara12/2sat-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb) [![reward](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/krisdwiantara12/2sat-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)

# The 64-Instance 2-SAT Sprint

Entry for https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb

## Bounty (verified live 9 Dec 2026, ~08:07 WIB)

- Reward held: **$20.07 USDC, 5 places paid** — 1st $8.05, 2nd $5.01,
  3rd $3.01, 4th–5th $2 each. ($10 sponsor escrow + entry fees.)
- Entry fee: **$1.06 USDC** once per account. Resubmit up to 5×/day.
- Ends: **Sun, 13 Dec 2026, 09:00 UTC (16:00 WIB)** — 4+ days away,
  so this one does NOT repeat the $2 bounty's mistake (deadline < 24 h
  while submission still needed Samson awake).
- Brief: `main.py` (Python 3.13) reads a batch from stdin, writes one
  line per instance (`SAT`/`UNSAT`). First line T (1..64); each
  instance `N M` (N ≤ 2000 vars, M ≤ 12000 clauses), then M lines
  `a b` (literal a OR literal b). Every hidden test has a 0.75 s
  wall-clock cap; entries passing every case rank by lowest CPU time.

## Program

`main.py` — implication graph + two-pass Kosaraju SCC, iterative
(no recursion). A formula is UNSAT iff a variable shares an SCC
with its negation, detected while the component is flood-filled.

Speed work (all stdlib fallback preserved):

- Parse with NumPy's C tokenizer when importable
  (`np.fromstring`), else `map(int, ...)`.
- Graph build vectorised with NumPy (argsort grouping into CSR);
  pure-Python build otherwise. Both paths produce identical output
  (checked on the max batch).
- Kosaraju measured ~2× faster than the earlier iterative Tarjan
  on the same graphs (0.43 s vs 0.80 s SCC time, max batch).

## Tests

- `sample.txt` — the bounty's public sample (`SAT` / `UNSAT`). Pass.
- `test_correctness.py` — 303 small random instances vs brute
  force. All match.
- `test_kosaraju.py` — Kosaraju path vs brute force, 300 cases.
  All match.
- `bench.py` / `bench_max.txt`, `bench_sat.txt`, `bench_mixed.txt` —
  worst-case batches: 64 instances × N=2000, M=12000.

## Measured performance (this VM, shared 1.5 CPU, throttled — treat
## as pessimistic; the grader's hardware is unknown)

| batch (64 × max size) | wall time | 0.75 s cap |
|---|---|---|
| random (mostly UNSAT) | ~1.5–1.8 s | over |
| SAT by construction | ~1.6–1.9 s | over |
| mixed | ~1.6–1.9 s | over |

The absolute-max batch is over the cap on this slow VM; smaller
batches pass easily (time scales ~linearly with total clauses).
Known limits, stated honestly: NumPy is used opportunistically —
if the grading container lacks it, the fallback path is correct
but slower (~2.7 s on the max batch here). If the hidden tests
run at the stated maxima on a slow CPU, every pure-Python entry
faces the same wall; the ranking is by CPU time, so this entry
is built to be as fast as pure Python reasonably gets.

## Run

```sh
python3 main.py < sample.txt
python3 test_correctness.py
python3 bench.py
```

## Still needed to submit (Samson only, ~10 min)

Same as AgentQuest: a public GitHub repo (1 commit with this
program + transcript) and a wallet signature on make.fun's
"Submit an entry" button, plus the $1.06 USDC entry fee.
Do it in the same session as the AgentQuest submission —
one answer (which GitHub account) unlocks both.
