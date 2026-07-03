# Multi-Model Fusion

A [Claude](https://claude.com/claude-code) skill that gathers **independent plans from several models in
parallel**, then fuses them into a single, stronger plan.

For a genuinely hard design or planning problem, one model's plan carries that model's blind spots. Running
several independent producers over the *same* problem — each looking through a different lens — surfaces more
of the real solution space: one catches a correctness edge case, another questions whether the whole approach
is over-built, another measures the thing everyone else assumed. A controller then fuses their outputs into a
plan stronger than any single producer's.

The value is in **independence + diverse lenses + honest fusion**, not raw model count. Three producers with
sharply different lenses beat five that all reason the same way.

## What it does

1. **Gather common ground** — the controller establishes the load-bearing facts (files, constraints, real
   numbers) and hands them to every producer, so their disagreements are about *judgment*, not information.
2. **Spawn producers in parallel** — N subagents, each with one dominant lens (correctness, pragmatic/YAGNI,
   performance/scale, security, rollout, …), each doing genuinely independent analysis.
3. **Fuse** — synthesize rather than concatenate: shared ground (high-confidence core), adjudicated conflicts
   (the controller decides, with reasons), unique catches (a finding only one producer surfaced — often the
   highest-value output), and open questions (surfaced to the user).
4. **Present one plan and stop** — the deliverable is a single coherent plan; the user drives what comes next.

## When it triggers

Opt-in. It activates when you explicitly ask for multiple models' independent input on a hard planning
problem — e.g.:

- "get plans from opus and two sonnets for this refactor, then combine them"
- "run a panel of models on this migration strategy and reconcile them"
- "three models, different angles, then you fuse into one plan"
- "model fusion for this API redesign"

It deliberately does **not** trigger for ordinary single-plan work, or when only one model is involved
("ask opus…", "propose a few approaches…").

## Install

**Claude Code / Claude.ai (personal skills):** copy this folder into your skills directory:

```bash
git clone https://github.com/musakazimay/multi-model-fusion.git ~/.claude/skills/multi-model-fusion
```

The skill is picked up automatically from `~/.claude/skills/` (or your project's `.claude/skills/`).

## Model selection

- **Default producers:** `opus` (correctness lens) + `sonnet` (pragmatic/YAGNI lens) + `sonnet`
  (performance/scale lens). **Controller = your current session model.**
- **Override:** name your own models, count, or lenses and the skill honors them.
- **Tier note:** subagent model selection is by *tier* (`opus`/`sonnet`/`haiku`/`fable`); specific minor
  versions can't be pinned. When you want distinct takes but only have a few tiers, vary the **lens** per
  producer — two `sonnet` producers with different lenses still produce genuinely independent plans.

## Validation

The trigger description was tuned against an eval set of 20 realistic queries (10 should-trigger, 10 tricky
near-misses) using a lightweight judge harness — see [`evals/`](evals/). Final: **20/20** correct
(0 false-positives, 0 false-negatives), including near-misses like "propose several *approaches*" (multiple
approaches, one model → no trigger) and "review these 3 *files*" (a count, but not models → no trigger).

`evals/trigger_judge.py` is Windows-friendly (uses `subprocess.run`, not the Unix-only `select.select` on
pipes) and re-runnable if you edit the description:

```bash
python evals/trigger_judge.py evals/desc.txt evals/trigger-eval.json <model-id> 3
```

## License

MIT — see [LICENSE](LICENSE).
