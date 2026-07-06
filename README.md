# AI Evaluation Engineer — Free Labs

[![labs](https://github.com/aiengineerdojo/ai-eval-labs/actions/workflows/ci.yml/badge.svg)](https://github.com/aiengineerdojo/ai-eval-labs/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-2f6f6b.svg)](LICENSE)

Runnable labs for learning **how to evaluate LLM systems** — the discipline behind shipping models you can actually trust. No fluff, no slides: each lab is a small program you run, watch produce real numbers, and learn one hard truth from.

Every lab runs **free, offline, with no API key**. The one lab that uses a model ships a built-in mock so it runs at **$0** by default; flip a single flag to use a real model if you have a key.

Written for engineers who already know how to code and want the *delta* — what's genuinely new about testing systems that never give the same answer twice.

---

## Quickstart

```bash
git clone https://github.com/aiengineerdojo/ai-eval-labs
cd ai-eval-labs
python labs/01_confidence_intervals.py
```

That's it. Labs 01–04 are pure standard library. Lab 05 runs on a mock by default; to use a real model instead:

```bash
pip install -r requirements.txt        # anthropic + pydantic
export ANTHROPIC_API_KEY=...            # optional — only for lab 05's real path
# then set USE_REAL_API = True at the top of labs/05_llm_judge_position_bias.py
```

---

## The labs

| Lab | What you'll learn | Time |
|-----|-------------------|------|
| [`01_confidence_intervals.py`](labs/01_confidence_intervals.py) | Why "we tried a few examples, looked great" is not an evaluation — watch a confidence interval swallow a "win" | ~10 min |
| [`02_eval_harness.py`](labs/02_eval_harness.py) | The four parts of every eval (dataset → task → scorer → report) in ~20 lines | ~15 min |
| [`03_slicing.py`](labs/03_slicing.py) | How a healthy-looking average hides a broken slice — and how to surface it | ~10 min |
| [`04_precision_recall_f1.py`](labs/04_precision_recall_f1.py) | Precision vs. recall for a safety filter — and why *which one you optimize* is set by the cost of each error, not the math | ~15 min |
| [`05_llm_judge_position_bias.py`](labs/05_llm_judge_position_bias.py) | Build an LLM-as-judge and measure its **own** position bias by swapping answer order | ~20 min |

Run them in order — they build on each other — or jump to whichever failure you're fighting today.

---

## What these teach (that a blog post won't)

- **Evaluation is measurement, not vibes.** A number without a sample size and a slice is not an answer.
- **The dataset, not the metric, is where credibility is won or lost.**
- **An LLM judge is an opinion wearing a number** until you validate it — and you'll build the validation yourself.
- **Real numbers, felt not read**: an 18% position-bias rate, a 0.60 recall that sinks a safety gate, a 0.72 average hiding a 0.44 slice.

---

## This is the free lab pack from the full course

These five labs are a taste. The complete **AI Evaluation Engineer** course is 12 chapters — each with a deep worked read, a lab like these, a worked solution, and a reasoning quiz — covering datasets, metrics, LLM-as-judge, RAG evaluation, agent evaluation, red-teaming, production monitoring, and interview prep.

It comes in three versions for where you're standing:

- **New Grad** — break into the field
- **Working Engineer** — learn the delta, fast
- **Manager / Founder / PM** — lead and hire for it

**→ [aiengineerdojo.com](https://aiengineerdojo.com)** · $29

---

## License

MIT — see [LICENSE](LICENSE). Use the labs however you like.
