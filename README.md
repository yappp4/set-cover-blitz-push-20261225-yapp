# set-cover-blitz-push-20261225-yapp

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/yappp4/set-cover-blitz-push-20261225-yapp/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/yappp4/set-cover-blitz-push-20261225-yapp/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover in pure Python (standard library only), built for
least CPU: bitmask instances, dominated subsets removed, a greedy cover
for the upper bound and a fractional-packing dual for the lower bound.

Between the bounds, a decision search tries each cover size in turn.
Reduced-cost fixing drops subsets whose dual weight is too small to sit
in a cover of that size; branching picks the uncovered element with the
fewest remaining options; two greedy packing bounds and a size bound
prune the tree; failed uncovered masks are memoised across sizes. The
answer is always the exact optimum, or -1 when some element is in no
subset.

## Run it

The grader gives one batch file in `/input/<id>.in` and expects the
answers in `/output/<id>.out`, one integer per instance. Locally, with
no `/input` directory, the program reads the batch from standard input:

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
