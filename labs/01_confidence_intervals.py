"""Lab 01 — Sample size and Wilson confidence intervals.
Run offline with Python. Compare n=20, 200, and 2000, then change
TRUE_QUALITY to 0.95. Even an all-pass sample has uncertainty.
Wilson intervals stay within [0, 1]; their width shrinks roughly as 1/sqrt(n).
These intervals assume independent Bernoulli outcomes, not correlated cases.
"""
import random
from math import sqrt

TRUE_QUALITY = 0.80


def wilson_interval(passes, n, z=1.96):
    if n <= 0 or not 0 <= passes <= n:
        raise ValueError("Require n > 0 and 0 <= passes <= n")
    p = passes / n
    denominator = 1 + z*z/n
    center = (p + z*z/(2*n)) / denominator
    radius = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / denominator
    return max(0.0, center-radius), min(1.0, center+radius)


def simulated_eval(n):
    passes = sum(random.random() < TRUE_QUALITY for _ in range(n))
    low, high = wilson_interval(passes, n)
    return passes / n, low, high


if __name__ == "__main__":
    random.seed(0)
    for n in (20, 200, 2000):
        p, low, high = simulated_eval(n)
        print(f"n={n:>4}: score={p:.2f}  95% Wilson CI = ({low:.2f} to {high:.2f})")
