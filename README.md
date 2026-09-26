# AI Engineer Dojo — Free Labs

[![labs](https://github.com/kodabloomllc/ai-eval-labs/actions/workflows/ci.yml/badge.svg)](https://github.com/kodabloomllc/ai-eval-labs/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-2f6f6b.svg)](LICENSE)

Runnable labs for the **new AI-engineering roles** — Evaluation, Search / RAG, and Agents. No fluff, no slides: each lab is a small program you run, watch produce real numbers, and learn one hard truth from.

Every lab runs **free, offline, with no API key**. The one lab that can use a model ships a built-in mock so it runs at **$0** by default; flip a single flag to use a real model if you have a key.

Written for engineers who already know how to code and want the *delta* — what's genuinely new about building on systems that never give the same answer twice.

---

## Quickstart

```bash
git clone https://github.com/kodabloomllc/ai-eval-labs
cd ai-eval-labs
python labs/01_confidence_intervals.py
```

That's it. Every lab here is pure standard library except lab 05, which runs on a mock by default. To use a real model in lab 05:

```bash
pip install -r requirements.txt        # anthropic + pydantic
export ANTHROPIC_API_KEY=...            # optional — only for lab 05's real path
# then set USE_REAL_API = True at the top of labs/05_llm_judge_position_bias.py
```

---

## The labs

### Evaluation

| Lab | What you'll learn | Time |
|-----|-------------------|------|
| [`01_confidence_intervals.py`](labs/01_confidence_intervals.py) | Why "we tried a few examples, looked great" is not an evaluation — watch a confidence interval swallow a "win" | ~10 min |
| [`02_eval_harness.py`](labs/02_eval_harness.py) | Evaluate a billing bot on 200 generated tickets scored against a written refund policy; find the failure pattern and its dollar cost | ~20 min |
| [`03_slicing.py`](labs/03_slicing.py) | How a healthy-looking average hides a broken slice — and how to surface it | ~10 min |
| [`04_precision_recall_f1.py`](labs/04_precision_recall_f1.py) | Precision vs. recall for a safety filter — and why *which one you optimize* is set by the cost of each error, not the math | ~15 min |
| [`05_llm_judge_position_bias.py`](labs/05_llm_judge_position_bias.py) | Build an LLM-as-judge and measure order disagreement and distinguish consistency from accuracy | ~20 min |

### Search / RAG

| Lab | What you'll learn | Time |
|-----|-------------------|------|
| [`rag_01_retrieval_recall.py`](labs/rag_01_retrieval_recall.py) | Measure recall@k and see semantic search's **exact-identifier blind spot** — then compare hybrid (simulated dense + lexical) with each retriever | ~15 min |

### Agents

| Lab | What you'll learn | Time |
|-----|-------------------|------|
| [`agent_01_loop_and_stopping.py`](labs/agent_01_loop_and_stopping.py) | Why an agent needs a **stopping rule** and **no-progress detection** — measured as completion rate and average steps over a task suite | ~15 min |

Run them in order within a role, or jump to whichever failure you're fighting today.

---

## What these teach (that a blog post won't)

- **Quality is measurement, not vibes.** A number without a sample size and a slice is not an answer.
- **The dataset — and the corpus — is where credibility is won or lost.**
- **An LLM judge is an opinion wearing a number** until you validate it — and you'll build the validation yourself.
- **Retrieval and reliability are the real work.** Our retrieval simulation illustrates identifier misses; the agent simulation shows explicit recovery and stopping. You'll see both, in numbers.

---

## These are the free lab packs from the full courses

These labs are a taste. Each **AI Engineer Dojo** course is ~12 chapters — every one a deep worked read, a real case study with numbers, a lab like these, a worked solution, and a reasoning quiz.

Three roles, three editions each (New Grad · Working Engineer · Manager / Founder):

- **The AI Evaluation Engineer** — measure systems that don't give the same answer twice *(live)*
- **The AI Search / RAG Engineer** — build retrieval that makes models tell the truth *(coming soon)*
- **The AI Agent Engineer** — build agents that finish the task *(coming soon)*

**→ [aiengineerdojo.com](https://aiengineerdojo.com)**

---

## License

MIT — see [LICENSE](LICENSE). Use the labs however you like.

## Validation

Run `python -m unittest discover -s tests -v` for regression checks. CI also runs every lab offline. The RAG and agent labs use deterministic simulations; their results are not benchmarks of real models.
