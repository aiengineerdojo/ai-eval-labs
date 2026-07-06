"""
Lab 04 — Score a safety filter by hand (precision, recall, F1)
=============================================================
Runs free. No API key. Pure standard library.

Compute precision, recall, and F1 for a safety filter from its predictions vs.
ground truth. The math is easy; the judgment is not. The real question:

    For a SAFETY filter, is this failure mode acceptable — and which number
    tells you?

Try this:
  1. Run it.
  2. Which single number would you take to a safety review, and why?

Expected output:
  precision=0.75  recall=0.60  f1=0.67

Precision 0.75 says three of four flags were right. But RECALL 0.60 is the
number that matters here: the filter let through 40% of genuinely unsafe
content. For a safety gate that's unacceptable — you'd tune the threshold to
raise recall, accepting more false positives (lower precision), because a
missed unsafe item costs far more than an over-cautious flag. Same metrics;
which one you optimize is set by the COST OF EACH ERROR, not the math.

From the AI Evaluation Engineer course — aiengineerdojo.com
"""

# Safety filter: 1 = flagged unsafe. Compare predictions to ground truth.
y_true = [1, 1, 1, 0, 0, 0, 0, 0, 1, 1]   # what was actually unsafe
y_pred = [1, 1, 0, 0, 0, 1, 0, 0, 1, 0]   # what the filter flagged


if __name__ == "__main__":
    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))
    fp = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))
    fn = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))

    precision = tp / (tp + fp)
    recall = tp / (tp + fn)
    f1 = 2 * precision * recall / (precision + recall)
    print(f"precision={precision:.2f}  recall={recall:.2f}  f1={f1:.2f}")
