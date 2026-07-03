---
name: multi-model-fusion
description: >-
  Gather independent plans or design proposals from SEVERAL models in parallel, then fuse them into one
  synthesized plan. Use this whenever the user asks to "get plans from multiple models", "ask different
  models", "model fusion", "run a panel of models", "cross-model synthesis", "have opus and sonnet each
  propose and then combine or compare", or otherwise wants more than one model's independent take — to
  compare, contrast, or reconcile — on a hard design/planning problem before committing. Trigger it even
  when the user names specific models (e.g. "opus + two sonnets"), gives a count ("three models"), or
  says "panel" / "compare approaches across models" without ever using the word "fusion". This is opt-in
  and costs several subagents per run — do NOT trigger it for ordinary single-plan work, or when only ONE
  model is involved (e.g. "ask opus", "let claude propose a few approaches").
---

# Multi-Model Fusion

## What this is and why it works

For a genuinely hard design or planning problem, one model's plan carries that model's blind spots. Running
several **independent** producers over the *same* problem — each looking through a different lens — surfaces
more of the real solution space: one catches a correctness edge case, another questions whether the whole
approach is over-built, another measures the thing everyone else assumed. A controller (you) then fuses
their outputs into a single plan that is stronger than any one producer's.

The value is in **independence + diverse lenses + honest fusion**, not in raw model count. Three producers
with sharply different lenses beat five that all reason the same way.

## When to use / not use

- **Use** only when the user explicitly asks for multi-model input, fusion, a model panel, or names several
  models/a count for a planning task. It is opt-in because each run spends 3+ subagents.
- **Don't use** for ordinary work where a single plan (or the normal brainstorming/writing-plans flow) is
  enough. If the user just wants "a plan," give them one — don't fan out unprompted.

## The flow

```
1. Controller gathers common ground (the load-bearing facts everyone needs)
2. Spawn N producers IN PARALLEL — same context, different lens, independent analysis
3. Fuse: shared ground + adjudicated conflicts + unique catches + open questions
4. Present ONE final plan and STOP (user drives spec/implementation from there)
```

### Step 1 — Gather common ground first

Before fanning out, spend a little effort yourself establishing the **shared factual base**: the relevant
files, the key constraints, the real numbers, the existing patterns. Hand this to every producer.

Why this matters: if each producer discovers the codebase independently, they start from different (and
sometimes wrong) facts, their plans talk past each other, and fusion becomes apples-to-oranges. A shared
base makes their *disagreements meaningful* — a real difference of judgment, not of information. It also
saves each producer from repeating the same exploration.

Keep it factual, not prescriptive: give them the ground truth and the tensions to resolve, not your
preferred answer.

### Step 2 — Spawn producers in parallel

Spawn all producers in a **single message** (multiple Agent calls) so they run concurrently. Prefer a
read-capable planning agent type (e.g. `Plan`) — producers should read and reason about code but not edit it.

Each producer's prompt contains, in order:
1. The task.
2. The common-ground brief from Step 1 (files, facts, constraints, tensions) — labeled as a starting point.
3. **Its own lens** (see the lens library below) — this is what makes it independent.
4. The exact output format you want back (so fusion is mechanical, not a reconciliation of five shapes).
5. An explicit instruction: *"Do your own independent analysis. Treat my summary as a starting point, not
   gospel — verify against the actual code. Don't converge on what you think the other producers will say."*

**Model selection (default + override):**
- **Default producers:** three lenses on strong models — `opus` (correctness/robustness lens), `sonnet`
  (pragmatic / YAGNI / minimum-diff lens), `sonnet` (performance / scale / real-numbers lens). **Controller
  = your current session model** (you do the fusion inline; you are not one of the producers).
- **Override:** if the user names models, a count, or specific lenses, honor them. Add or drop producers
  to match.
- **Tool constraint — be transparent:** the Agent tool selects by *tier* only — `opus`, `sonnet`, `haiku`,
  `fable`. Specific minor versions (e.g. "opus 4.7" vs "sonnet 4.6" vs "sonnet 5") cannot be pinned. If the
  user asks for a minor version, map it to the nearest tier and say so plainly rather than pretending you
  pinned it. When you want three distinct *takes* but only have a few tiers, vary the **lens** per producer
  (two `sonnet` producers with different lenses still produce genuinely independent plans).

Always set the model explicitly on every Agent call — an omitted model silently inherits the session model,
collapsing your diversity.

### Step 3 — Fuse

When the producers return, synthesize rather than concatenate. Structure the fusion around four things:

- **Shared ground** — what all producers independently agree on. This is your high-confidence core; state it
  briefly and move on.
- **Adjudicated conflicts** — where producers diverge, *you decide* and give the reason. Don't just take the
  majority: weigh the arguments. A single producer can be right against the other two (especially the one
  whose lens is built to see that failure mode).
- **Unique catches** — a finding only one producer surfaced. These are often the highest-value output of the
  whole exercise (the correctness lens catching a bug the others missed; the performance lens producing real
  measurements that overturn everyone's assumptions). Never discard a unique catch just because it wasn't
  corroborated — evaluate it on its merits.
- **Open questions** — genuine decisions that are the user's to make (scope, priorities, risk tolerance).
  Surface these with the AskUserQuestion tool, with your recommendation first.

### Step 4 — Present one plan and stop

Deliver a single, coherent final plan: the fused architecture/approach, your key decisions with reasoning,
and the open questions. Then **stop** — this skill ends at the synthesized plan. The user drives what comes
next (writing a spec, writing-plans, implementation). Don't auto-run downstream steps unless asked.

## Lens library

Lenses are the engine of diversity. Pick lenses that pull in genuinely different directions for *this*
problem. Common ones:

- **Correctness / robustness** — invariants, edge cases, concurrency, partial failure, data integrity. "What
  breaks, and what silently corrupts?"
- **Pragmatic / YAGNI / minimum-diff** — reuse what exists, smallest safe change, ship fast, resist
  over-engineering. "What's the least we can build and still be correct?"
- **Performance / scale** — real object counts, query shapes, cold-start, big-N behavior. Insist on
  *measured* numbers over assumptions. "Does this hold at 100× the data?"
- **Security / abuse** — trust boundaries, injection, authz, data exposure. "Who can reach what they
  shouldn't?"
- **Operations / rollout** — migration order, feature flags, reversibility, observability. "How do we ship
  and roll back safely?"
- **User / product** — the human using it, failure UX, what they actually asked for.

Give each producer ONE dominant lens so their perspectives stay sharp and separable. You can name secondary
concerns, but a producer told to "consider everything" produces a blurry average.

## Quality principles

- **Independence is the asset.** Anything that makes producers converge (pasting one's output into another,
  telling them the "expected" answer, running them sequentially with shared state) destroys the value. Keep
  them blind to each other.
- **Fusion is judgment, not voting.** Your job is to build the best plan from the parts, resolving conflicts
  with reasoning. Majority-rule throws away the minority's best insight.
- **Protect unique catches.** The lone correctness finding or the lone real measurement is often *why* you
  ran the panel. Weigh it seriously even (especially) when only one producer raised it.
- **Give ground truth, not your answer.** Shared context should be facts and tensions, never your preferred
  conclusion — otherwise producers anchor to you and you get three echoes.
- **Be honest about model tiers.** Don't imply you pinned a minor version you can't. Diversity via lens is
  legitimate and often enough.

## Common mistakes

- Fanning out on a problem that only needed one plan (wasted subagents; use this only on genuinely hard,
  opt-in requests).
- Producers each re-discovering the codebase from scratch because you skipped the common-ground step —
  slow, and their plans don't line up.
- Spawning producers in separate messages (serial) instead of one message (parallel).
- Concatenating the producer outputs instead of fusing — handing the user three plans is not the deliverable;
  one synthesized plan is.
- Dropping a single-producer finding because it wasn't corroborated.
- Letting the skill run past the plan into implementation without the user asking.
