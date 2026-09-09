"""Lab 05 — Pairwise judging and order sensitivity.
Runs offline with a length-based mock. Set USE_REAL_API below to True for
paid model calls after installing requirements and setting ANTHROPIC_API_KEY.
Try replacing the mock with return "A" to see 100% order disagreement.
Two swapped calls reveal disagreement, not its cause: model randomness can
also change a verdict. Agreement does not establish accuracy; the default
mock consistently prefers length. Compare against human labels and repeat
both fixed and swapped orders to investigate position bias.
"""

USE_REAL_API = False        # free mock by default; True needs a key

if USE_REAL_API:
    import anthropic
    from pydantic import BaseModel
    from typing import Literal

    client = anthropic.Anthropic()

    class Verdict(BaseModel):
        reason: str        # force the reasoning BEFORE the label
        winner: Literal["A", "B"]

    def compare(question, a, b):
        r = client.messages.parse(
            model="claude-opus-4-8", max_tokens=400,
            messages=[{"role": "user", "content":
                       f"Pick the more accurate, NOT-padded reply. Reason, then winner."
                       f"\n\nQ:{question}\n\nA:\n{a}\n\nB:\n{b}"}],
            output_format=Verdict)
        if r.parsed_output is None:
            raise ValueError("Judge returned no parsed verdict")
        return r.parsed_output.winner
else:
    # Mock with a built-in tilt: it leans toward the longer reply on close calls.
    # (Swap the body for `return "A"` to simulate pure position bias — see docstring.)
    def compare(question, a, b):
        return "A" if len(a) >= len(b) else "B"


def robust_compare(question, x, y):
    """Return an agreed winner or disagreement; reject malformed labels."""
    first = compare(question, x, y)
    second = compare(question, y, x)
    if first not in ("A", "B") or second not in ("A", "B"):
        raise ValueError("Judge winner must be A or B")
    first_winner = "x" if first == "A" else "y"
    second_winner = "y" if second == "A" else "x"
    return first_winner if first_winner == second_winner else "disagreement"


PAIRS = [   # (question, reply_x, reply_y) — close in quality
    ("refund?", "Refunded; 3-5 days.", "Refunded today, arrives in 3-5 days."),
    ("hours?",  "9 to 5, Mon-Fri.",    "We're open 9-5 Monday through Friday."),
    ("reset?",  "Use 'Forgot password'.", "Click the 'Forgot password' link."),
]


if __name__ == "__main__":
    flips = sum(robust_compare(q, x, y) == "disagreement" for q, x, y in PAIRS)
    print(f"order disagreement on {flips}/{len(PAIRS)} pairs ({flips / len(PAIRS):.0%})")
