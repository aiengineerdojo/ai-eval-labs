"""
Lab 05 — Build a pairwise LLM judge and measure its position bias
=================================================================
Runs free on a built-in MOCK judge (USE_REAL_API = False). Flip the flag and
add an ANTHROPIC_API_KEY to grade with a real model — the SAME code path.

When there's no answer key and "good" is a matter of judgment, you hand two
answers to a strong model and ask which is better. But judges have a systematic
tilt: POSITION BIAS — they prefer whichever answer is shown first. You'll
measure a judge's own position bias by running both orderings and keeping the
verdict only when they agree.

Try this:
  1. Run it (free mock). The mock decides by length, so its verdict tracks the
     ANSWER, not the slot — robust_compare returns clean winners.
  2. Now make the mock tilt by POSITION instead: change compare() to
     `return "A"` (always pick the first slot). Re-run.
  3. Every close pair now comes back "biased" (3/3, 100%), because the winner
     flips the instant you swap order.

The lesson: one judge call gives a verdict; TWO calls give a verdict AND a
confidence signal. The swap-and-agree wrapper converts silent position errors
into an honest "biased" you can route to a human. On a real model the rate is
usually 15-20% on genuinely close pairs — but you only know that by measuring.

To use a real model:  pip install anthropic pydantic  &&  export ANTHROPIC_API_KEY=...
then set USE_REAL_API = True below.

From the AI Evaluation Engineer course — aiengineerdojo.com
"""

USE_REAL_API = False        # free mock by default; True needs a key

if USE_REAL_API:
    import anthropic
    from pydantic import BaseModel

    client = anthropic.Anthropic()

    class Verdict(BaseModel):
        reason: str        # force the reasoning BEFORE the label
        winner: str        # "A" or "B"

    def compare(question, a, b):
        r = client.messages.parse(
            model="claude-opus-4-8", max_tokens=400,
            messages=[{"role": "user", "content":
                       f"Pick the more accurate, NOT-padded reply. Reason, then winner."
                       f"\n\nQ:{question}\n\nA:\n{a}\n\nB:\n{b}"}],
            output_format=Verdict)
        return r.parsed_output.winner
else:
    # Mock with a built-in tilt: it leans toward the longer reply on close calls.
    # (Swap the body for `return "A"` to simulate pure position bias — see docstring.)
    def compare(question, a, b):
        return "A" if len(a) >= len(b) else "B"


def robust_compare(question, x, y):
    """Run both orderings; trust the verdict only when they agree."""
    x_as_A = (compare(question, x, y) == "A")   # x sits in slot A
    x_as_B = (compare(question, y, x) == "B")   # x sits in slot B
    if x_as_A == x_as_B:
        return "x" if x_as_A else "y"
    return "biased"                             # flipped with position


PAIRS = [   # (question, reply_x, reply_y) — close in quality
    ("refund?", "Refunded; 3-5 days.", "Refunded today, arrives in 3-5 days."),
    ("hours?",  "9 to 5, Mon-Fri.",    "We're open 9-5 Monday through Friday."),
    ("reset?",  "Use 'Forgot password'.", "Click the 'Forgot password' link."),
]


if __name__ == "__main__":
    flips = sum(robust_compare(q, x, y) == "biased" for q, x, y in PAIRS)
    print(f"position-biased on {flips}/{len(PAIRS)} pairs ({flips / len(PAIRS):.0%})")
