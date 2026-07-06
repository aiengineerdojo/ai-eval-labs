"""
Lab 03 — Make slicing reveal the hidden failure
===============================================
Runs free. No API key. Pure standard library.

You're handed per-case scores tagged by slice (no model call needed). Compute
the overall, then each slice, and surface the weak ones. The blended average
looks shippable; the slice view is where the truth lives.

Try this:
  1. Run it.
  2. Notice the overall vs. the two flagged slices.
  3. Imagine your eval set were 90% English (unrepresentative) — the blended
     number would climb toward 0.90 and you'd ship the breakage.

Expected output:
  overall: 0.72
    code  0.44   <-- WEAK
    es    0.58   <-- WEAK
    en    0.94

A "0.72 overall" is an excellent English system bolted to a broken code path
and a shaky Spanish one. Representativeness + slicing is the whole game; the
metric is downstream.

From the AI Evaluation Engineer course — aiengineerdojo.com
"""

from statistics import mean

# Per-case scores, already tagged by slice
SCORED = [
    {"slice": "en",   "score": 0.95}, {"slice": "en",   "score": 0.92},
    {"slice": "en",   "score": 0.97}, {"slice": "en",   "score": 0.90},
    {"slice": "es",   "score": 0.61}, {"slice": "es",   "score": 0.55},
    {"slice": "code", "score": 0.40}, {"slice": "code", "score": 0.48},
]


if __name__ == "__main__":
    overall = mean(r["score"] for r in SCORED)
    by_slice = {s: mean(r["score"] for r in SCORED if r["slice"] == s)
                for s in {r["slice"] for r in SCORED}}

    print(f"overall: {overall:.2f}")
    for s, v in sorted(by_slice.items(), key=lambda kv: kv[1]):
        flag = "   <-- WEAK" if v < 0.70 else ""
        print(f"  {s:5} {v:.2f}{flag}")
