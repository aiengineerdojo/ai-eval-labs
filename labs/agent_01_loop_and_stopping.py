"""
Lab AGENT-1 — The loop, the stopping rule, and no-progress detection
====================================================================
Pure standard library. Runs free, offline, in under a second.

An agent is a model in a LOOP: act, observe, decide, repeat. Two things a demo
never shows decide whether it works in production:

  1. A STOPPING RULE — a clear definition of "done" so it stops when finished
     (and a hard step budget so it can never run forever).
  2. NO-PROGRESS DETECTION — noticing when it's repeating a stalled action, so
     it changes course or escalates instead of burning the budget.

This lab runs two agents over the same task suite and measures what a demo
can't: COMPLETION RATE and AVERAGE STEPS. The naive agent has no done-check and
no no-progress detection; the hardened agent has both. Same tasks, same budget.

Try this:
  1. Run it. Compare completion and average steps for the two agents.
  2. Raise BUDGET to 100. The naive agent still stalls forever on stall tasks
     and still wastes steps after solving — a bigger budget is not a fix.
  3. Add a task with a stall and watch only the hardened agent handle it.

From the AI Agent Engineer course — aiengineerdojo.com
"""

# Each task needs `solve_steps` good actions to reach "done". If `stall_at` is
# set, the tool stalls (returns no progress) the first time that step is tried,
# so the agent must recognise the stall and adapt to get past it.
TASKS = [
    {"id": "t1", "solve_steps": 3, "stall_at": None},
    {"id": "t2", "solve_steps": 2, "stall_at": 1},
    {"id": "t3", "solve_steps": 4, "stall_at": 2},
    {"id": "t4", "solve_steps": 2, "stall_at": None},
    {"id": "t5", "solve_steps": 3, "stall_at": 1},
]
BUDGET = 12   # hard cap on steps per task — the safety floor, not a stopping rule


def run_naive(task):
    """No done-check, no no-progress detection. Repeats a stalled step forever
    (until the budget), and keeps acting even after the task is solved."""
    progress = 0
    for _ in range(BUDGET):
        at = progress + 1
        if task["stall_at"] == at:
            continue          # tool stalled; naive agent just retries the SAME step, forever
        if progress < task["solve_steps"]:
            progress += 1
        # No stopping rule: even once solved, it keeps looping to the budget.
    return {"done": progress >= task["solve_steps"], "steps": BUDGET}


def run_hardened(task):
    """Stops at 'done'; on a repeated no-progress step, adapts (one extra step)
    and moves on instead of spinning."""
    progress = 0
    steps = 0
    handled_stall = False
    while progress < task["solve_steps"] and steps < BUDGET:
        steps += 1
        at = progress + 1
        if task["stall_at"] == at and not handled_stall:
            handled_stall = True          # detected no progress → adapt this step
            continue
        progress += 1
        if progress >= task["solve_steps"]:
            break                          # stopping rule: done → stop now
    return {"done": progress >= task["solve_steps"], "steps": steps}


def evaluate(runner):
    results = [runner(t) for t in TASKS]
    completed = sum(r["done"] for r in results)
    avg_steps = sum(r["steps"] for r in results) / len(results)
    return completed / len(results), avg_steps


if __name__ == "__main__":
    print(f"Agent evaluation over {len(TASKS)} tasks (step budget = {BUDGET}):\n")
    for name, runner in [("naive", run_naive), ("hardened", run_hardened)]:
        rate, steps = evaluate(runner)
        print(f"  {name:9}  completion {rate:5.0%}   avg steps {steps:4.1f}")
    print("\nThe naive agent stalls forever on tasks that need adaptation (never")
    print("'done'), and on the ones it does solve it wastes every remaining step")
    print("because it has no stopping rule. The hardened agent stops at done and")
    print("adapts past stalls — higher completion, far fewer steps. A demo shows one")
    print("happy run; only completion + steps over many tasks tell you the truth.")
