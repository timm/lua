# HANDOFF: enuf, as of 2026-12-29

For whoever (or whichever Claude) picks this up next. Read this, then
`enuf.py`, then Section 4 of the paper.

## Set up a new machine

| need | where |
|---|---|
| this repo | `~/gits/timm/lua` |
| the paper (Overleaf) | `~/gh/notbad` |
| data | `~/gits/moot` |
| old code + published TabICL, LightGBM etc. scores | `~/gh/enuf-dev`, branch `26dec28` |
| to run | `python3`, `pypy3`; for scoring, also a python3 with numpy, matplotlib |

Check it: `make test` (here), then `sh attic/exp/run.sh` (about 3 minutes).

## What enuf is

Terse, explainable learners: no forests, no libraries, min LOC. 223 lines of
code, ignoring tests, comments and blanks. Two ideas:

- **Cut:** divide rows into bins; see how y changes from bin to bin.
- **Doubt:** the fewer the rows, the less we believe them.

| file | what |
|---|---|
| `lib.py` `stats.py` `data.py` | utilities; statistics; Num, Sym, Tbl |
| `enuf.py` | `regress`, `classify`, `plan`, and what they share |
| `tex.py` | copies real code, and its line numbers, into the paper |
| `attic/` | retired code (will not run as is) and `exp/`, the experiments |

- `regress`: points, plus a smoothed tree on what the points got wrong.
- `classify`: points per class, plus half the vote of one tree.
- `plan`: a tree from 45 labeled rows. Walk to its best leaf, then fill in
  any other column where gap * pull > `eps` * the largest such score.
  It never sees the y values of the row being changed.

## Decisions made

- Python only. The Lua learners are in `attic/`; `lib`, `stats` and `data`
  still have Lua versions.
- `eps` = 0.2, for shorter plans. `leaf` = 3, or 10 when classifying.
- Classes are for polymorphism (Sym and Num share methods); all else is
  functions. A fork on type means "add a method".
- The old "enuf rules" (bin, group, weigh, prune, vote) are a fossil. Leave
  them out of comparisons and text.
- "Validate" (sort the test rows, label the top 5, return the best) is gone.
- Style: 2-space indent, lines <= 75, a comment above each function, tests
  are `test_x`, `tree` (not `it`) for things that come from a tree.

## The paper

Section 4 of `enuf.tex` loads `code3.tex`. Its listings are the real code. After
any change to `data.py` or `enuf.py`, run:

    python3 -B tex.py ~/gh/notbad/code3.tex

It must report 0 problems. `code1.tex`, `code2.tex` and `attic.tex` are the
old version. Prose: short, easy, in timm's style, and without LLM markers (em
dashes, runs of same-length sentences, closing lines that say nothing).

## Results

Means; more is better. All three methods share statistical rank 1 on each row.

| task | enuf | TabICL | LightGBM |
|---|---|---|---|
| regression, SE | 83 | 82 | 77 |
| regression, non-SE | 39 | 50 | 35 |
| classification, SE | 78 | 82 | 78 |
| classification, non-SE | 86 | 90 | 87 |
| planning, SE | 56 | 58 | 55 |
| planning, non-SE | 37 | 36 | 34 |

Regression: 100 (1 - MAE / MAE of the mean). Classification: macro AUC.
Planning: win gain, where 100 moves an average row to the best one; mean 4
changes, 40% of the columns. Over all 60 sets, planning scores 50, against
SA 36, NSGA-III 32, XTREE 30, DiCE 24, REVISE 8.

How plans are scored: take the true y of the row nearest to the old and to the
new version (1NN over the same 128 other test rows).

Caveats:

- Many variants were tried on these same data sets. Freeze the settings and
  test on unseen data before claiming anything.
- The statistical test is lenient, so "same rank" is not "same score".
- SA and NSGA-III searched a 1NN guess built from 45 labels, not the real system.
- The other methods' scores come from earlier runs with other random draws.
- The planning ranks were computed just before the merge into `enuf.py` (which
  moved the mean from 50.44 to 50.55).

## To do

- `enuf.tex` outside Section 4 still has the old design: the abstract
  ("weights, prunes, and votes"), the formula in the introduction, and all of
  Section 5, "The Algorithm".
- The introduction uses `\underling` (not a LaTeX command); some figure
  references are undefined.
- Add the 1NN planning score to `enuf.py`; it is only in `attic/exp`.
- No ablation study of the new code yet.
- Rerun every planner on one shared set of folds.
