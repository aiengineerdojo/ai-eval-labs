"""
Lab 02 — Build a minimal eval harness
=====================================
Runs free. No API key. Pure standard library.

Every evaluation, no matter how fancy, is four parts:
    dataset  ->  task/harness  ->  scorer  ->  aggregation/report
Wire up all four with a deterministic scorer and a stubbed task (no model call,
no spend). The report shows an overall AND a per-slice number.

Try this:
  1. Run it.
  2. Read the overall vs. the per-slice numbers.
  3. The average looks fine — which slice is quietly failing, and would the
     headline number alone have told you? (No. That's the whole point.)

Expected output:
  {'overall': 0.75, 'by_slice': {'easy': 1.0, 'hard': 0.5}, 'n': 4}

The 0.75 is the average of a perfect 'easy' slice and a coin-flip 'hard' one.
This four-part skeleton is the spine of every eval you'll ever build; richer
scorers and datasets just swap into these same slots.

From the AI Evaluation Engineer course — aiengineerdojo.com
"""

from statistics import mean

# 1. DATASET — tiny, tagged by slice
CASES = [
    {"input": "2+2",   "expected": "4",   "slice": "easy"},
    {"input": "12*12", "expected": "144", "slice": "easy"},
    {"input": "17*23", "expected": "391", "slice": "hard"},
    {"input": "31*29", "expected": "899", "slice": "hard"},
]


# 2. TASK — system under test (stub; swap in your real model call later)
def task(text):
    fake = {"2+2": "4", "12*12": "144", "17*23": "390", "31*29": "899"}
    return fake.get(text, "?")          # note the wrong answer for 17*23


# 3. SCORER — deterministic: cheap, runs first, perfectly reliable here
def scorer(output, case):
    return float(output.strip() == case["expected"])


# 4. REPORT — overall + by slice
def run_eval(cases, task, scorer):
    rows = [{"slice": c["slice"], "score": scorer(task(c["input"]), c)} for c in cases]
    by_slice = {s: mean(r["score"] for r in rows if r["slice"] == s)
                for s in {r["slice"] for r in rows}}
    return {"overall": mean(r["score"] for r in rows), "by_slice": by_slice, "n": len(rows)}


if __name__ == "__main__":
    print(run_eval(CASES, task, scorer))
