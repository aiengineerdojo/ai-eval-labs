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
# set, the tool stalls (returns no progress) until an explicit recovery action is taken,
# so the agent must recognise the stall and adapt to get past it.
TASKS = [
    {"id": "t1", "solve_steps": 3, "stall_at": None},
    {"id": "t2", "solve_steps": 2, "stall_at": 1},
    {"id": "t3", "solve_steps": 4, "stall_at": 2},
    {"id": "t4", "solve_steps": 2, "stall_at": None},
    {"id": "t5", "solve_steps": 3, "stall_at": 1},
]
BUDGET = 12   # hard cap on steps per task — the safety floor, not a stopping rule


class Environment:
    """Both policies receive the same tool behavior and observable progress."""
    def __init__(self, task):
        self.task = task
        self.progress = 0
        self.recovered = False

    @property
    def done(self):
        return self.progress >= self.task["solve_steps"]

    def act(self, action):
        if action not in ("advance", "recover"):
            raise ValueError("Unknown action")
        if not self.done:
            stalled = self.task["stall_at"] == self.progress + 1 and not self.recovered
            if action == "recover":
                if stalled:
                    self.recovered = True
            elif not stalled:
                self.progress += 1
        return self.progress


def run_naive(task):
    env = Environment(task)
    for _ in range(BUDGET):
        env.act("advance")
    return {"done": env.done, "steps": BUDGET}


def run_hardened(task):
    env = Environment(task)
    action = "advance"
    steps = 0
    while not env.done and steps < BUDGET:
        before = env.progress
        observed = env.act(action)
        steps += 1
        # Recovery consumes its own step; retry advance after recovering.
        action = "recover" if action == "advance" and observed == before else "advance"
    return {"done": env.done, "steps": steps}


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
