"""
Lab 01 — Feel the noise: watch a confidence interval shrink
===========================================================
Runs free. No API key. Pure standard library.

Pretend a system's TRUE quality is 80%. "Evaluate" it at three sample sizes
and watch the margin of error. The lesson lands when you see how wide the
interval is at n=20 — wide enough that a "0.85" and a "0.80" can be the exact
same system.

Try this:
  1. Run it.
  2. At n=20 the score reads 0.70 with a 95% CI of 0.50 to 0.90 — even though
     the system's TRUE quality is 0.80. A "0.70" and a "0.90" at n=20 can be
     the exact same system. Only by n=2000 does the interval pin it down.
  3. Set TRUE_QUALITY = 0.95 and rerun. Why do the intervals tighten?
     (Because p*(1-p) is largest at 0.5 — uncertainty peaks at a coin flip.)

Expected output (deterministic with seed 0, CPython):
  n=  20:  score=0.70   95% CI = +/- 0.201   (0.50 to 0.90)
  n= 200:  score=0.77   95% CI = +/- 0.058   (0.71 to 0.83)
  n=2000:  score=0.80   95% CI = +/- 0.018   (0.78 to 0.81)

The rule you just felt: to HALVE an interval you must QUADRUPLE the sample
size (it scales as 1/sqrt(n)). That governs how big every eval set needs to be.

From the AI Evaluation Engineer course — aiengineerdojo.com
"""

import random
from math import sqrt

TRUE_QUALITY = 0.80          # the system's real pass-rate (unknown in real life)


def simulated_eval(n):
    passes = sum(random.random() < TRUE_QUALITY for _ in range(n))
    p = passes / n
    ci = 1.96 * sqrt(p * (1 - p) / n)        # 95% confidence interval
    return p, ci


if __name__ == "__main__":
    random.seed(0)
    for n in (20, 200, 2000):
        p, ci = simulated_eval(n)
        print(f"n={n:>4}:  score={p:.2f}   95% CI = +/- {ci:.3f}   "
              f"({p - ci:.2f} to {p + ci:.2f})")
