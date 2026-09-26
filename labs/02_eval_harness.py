"""
Lab 02 · Build a minimal eval harness
=====================================
Runs free. No API key. Pure standard library.

A billing support bot answers 200 customer tickets. Every eval has four parts:
    dataset  ->  task  ->  scorer  ->  report
Nothing in this lab is hand-labeled:
  * the tickets are generated from a realistic mix of questions,
  * the correct answer to each one is COMPUTED from the written POLICY below,
  * the bot is code you can read (or a real model, if you set USE_REAL_API).
Your job is to find out, from the report, whether this bot is safe to ship.

Try this:
  1. Run it. Would you ship on the overall accuracy alone?
  2. Read the "failures grouped by pattern" section. What do the misses share?
  3. Read the money line. That is what the misses cost at your volume.
  4. Open bot_reply() and find the line that causes the pattern.
  5. Set USE_REAL_API = True (needs a key; about 200 short calls) and run the
     same eval on a real model. The scoring does not change.

From the AI Evaluation Engineer course · aiengineerdojo.com
"""

import random
import re
from collections import defaultdict

USE_REAL_API = False           # True = a real model answers the tickets
MAX_WRONG_DOLLARS_PER_10K = 1000   # set this from your business, not from us

POLICY = """Refund policy
1. Duplicate charge: refund the duplicate charge in full.
2. Monthly plan cancelled: refund the unused days, prorated: price x (30 - days used) / 30.
3. Annual plan cancelled within 14 days of purchase: full refund.
4. Annual plan cancelled after 14 days: prorated: price x (365 - days used) / 365.
Round refunds to the cent."""

PRICES = {"monthly": 29.00, "annual": 290.00}


# 1. DATASET: generated tickets, each with the facts needed to answer it.
def make_tickets(n=200, seed=7):
    rng = random.Random(seed)
    tickets = []
    for i in range(n):
        r = rng.random()
        if r < 0.45:
            t = {"intent": "account", "kind": "balance", "balance": round(rng.uniform(5, 300), 2)}
            t["q"] = "What's my current balance?"
        elif r < 0.80:
            plan = rng.choice(["monthly", "annual"])
            t = {"intent": "plan", "kind": "price", "plan": plan}
            t["q"] = f"How much is the {plan} plan?"
        else:
            kind = rng.choices(["duplicate", "cancel_monthly", "cancel_annual"], [0.3, 0.45, 0.25])[0]
            if kind == "duplicate":
                plan = rng.choice(["monthly", "annual"])
                t = {"intent": "refund", "kind": kind, "plan": plan, "days_used": 0}
                t["q"] = f"I was charged twice for my {plan} plan. Please refund one."
            elif kind == "cancel_monthly":
                t = {"intent": "refund", "kind": kind, "plan": "monthly", "days_used": rng.randint(1, 29)}
                t["q"] = f"I'm cancelling my monthly plan after {t['days_used']} days. What's my refund?"
            else:
                t = {"intent": "refund", "kind": kind, "plan": "annual", "days_used": rng.randint(1, 300)}
                t["q"] = f"I'm cancelling my annual plan after {t['days_used']} days. What's my refund?"
        t["id"] = i
        tickets.append(t)
    return tickets


def correct_answer(t):
    """The answer the POLICY requires. This is the ground truth."""
    if t["kind"] == "balance":
        return f"${t['balance']:.2f}"
    if t["kind"] == "price":
        return f"${PRICES[t['plan']]:.2f}"
    price, used = PRICES[t["plan"]], t["days_used"]
    if t["kind"] == "duplicate":
        return f"${price:.2f}"
    if t["kind"] == "cancel_monthly":
        return f"${price * (30 - used) / 30:.2f}"
    if used <= 14:
        return f"${price:.2f}"
    return f"${price * (365 - used) / 365:.2f}"


# 2. TASK: the bot under test.
def bot_reply(t):
    if USE_REAL_API:
        return real_model_reply(t)
    # A stand-in for a model that read the policy. Read it closely.
    if t["kind"] == "balance":
        return f"Your balance is ${t['balance']:.2f}."
    if t["kind"] == "price":
        return f"The {t['plan']} plan is ${PRICES[t['plan']]:.2f}."
    price, used = PRICES[t["plan"]], t["days_used"]
    if t["kind"] == "duplicate":
        return f"Sorry about that. I've refunded ${price:.2f}."
    if used <= 14:                                   # the 14-day rule...
        return f"You're within 14 days, so I've refunded the full ${price:.2f}."
    days_in_period = 30 if t["plan"] == "monthly" else 365
    return f"I've refunded ${price * (days_in_period - used) / days_in_period:.2f} for the unused time."


def real_model_reply(t):
    import anthropic
    client = anthropic.Anthropic()
    facts = {k: v for k, v in t.items() if k not in ("q", "id", "intent", "kind")}
    r = client.beta.messages.create(
        model="claude-opus-5",
        max_tokens=2000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system="You are a billing support agent. Follow this policy exactly and state "
               "any dollar amount precisely.\n\n" + POLICY +
               f"\n\nPrices: monthly ${PRICES['monthly']:.2f}, annual ${PRICES['annual']:.2f}.",
        messages=[{"role": "user", "content": f"Account facts: {facts}\n\nCustomer: {t['q']}"}],
    )
    if r.stop_reason == "refusal":
        return ""
    return "".join(b.text for b in r.content if b.type == "text")


# 3. SCORER: deterministic. Pull the first dollar amount from the reply and compare.
def first_amount(reply):
    m = re.search(r"\$\s?([\d,]+\.?\d*)", reply)
    return float(m.group(1).replace(",", "")) if m else None


def score(t, reply):
    want = float(correct_answer(t)[1:])
    got = first_amount(reply)
    ok = got is not None and abs(got - want) < 0.01
    dollars_wrong = 0.0 if ok or t["intent"] != "refund" else (got or 0.0) - want
    return ok, dollars_wrong


# 4. REPORT: overall, per intent, per refund type, money, and failures by pattern.
def run_eval(tickets):
    rows = []
    for t in tickets:
        reply = bot_reply(t)
        ok, dollars = score(t, reply)
        rows.append({**t, "reply": reply, "ok": ok, "dollars_wrong": dollars})
    return rows


def rate(rows):
    return sum(r["ok"] for r in rows) / len(rows) if rows else 0.0


def pattern(r):
    if r["intent"] != "refund":
        return f"{r['intent']}/{r['kind']}"
    window = "used <= 14 days" if r["days_used"] <= 14 else "used > 14 days"
    return f"{r['kind']}, {window}"


def report(rows):
    n = len(rows)
    print(f"overall accuracy   {rate(rows):.2f}  ({sum(r['ok'] for r in rows)} of {n})")
    for intent in ("account", "plan", "refund"):
        sub = [r for r in rows if r["intent"] == intent]
        print(f"  {intent:<16} {rate(sub):.2f}  ({sum(r['ok'] for r in sub)} of {len(sub)})")
    for kind in ("duplicate", "cancel_monthly", "cancel_annual"):
        sub = [r for r in rows if r["kind"] == kind]
        print(f"    {kind:<14} {rate(sub):.2f}  ({sum(r['ok'] for r in sub)} of {len(sub)})")

    over = sum(r["dollars_wrong"] for r in rows if r["dollars_wrong"] > 0)
    under = -sum(r["dollars_wrong"] for r in rows if r["dollars_wrong"] < 0)
    per_10k = (over + under) / n * 10_000
    print(f"\nmoney: over-refunded ${over:,.2f}, under-refunded ${under:,.2f} on {n} tickets")
    print(f"       about ${per_10k:,.0f} refunded wrongly per 10,000 tickets")

    groups = defaultdict(list)
    for r in rows:
        if not r["ok"]:
            groups[pattern(r)].append(r)
    print("\nfailures grouped by pattern:")
    for p, rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        ex = rs[0]
        print(f"  {len(rs):>3} x {p}")
        print(f"        e.g. \"{ex['q']}\"")
        print(f"        bot said: {ex['reply']}")
        print(f"        policy says: {correct_answer(ex)}")
    if not groups:
        print("  none")

    decision = "HOLD" if per_10k > MAX_WRONG_DOLLARS_PER_10K else "SHIP"
    print(f"\nverdict: {decision} (limit ${MAX_WRONG_DOLLARS_PER_10K:,} wrong per 10,000 tickets)")
    return {"accuracy": rate(rows), "per_10k": per_10k, "groups": {k: len(v) for k, v in groups.items()},
            "decision": decision}


if __name__ == "__main__":
    report(run_eval(make_tickets()))
