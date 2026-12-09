---
name: icm-cto
description: Engineering judgment for this workspace's automations — decides whether a proposed change is worth building, at what cost and risk, in what order, and turns what's accepted into an initiative with a plan and sprints on disk under `_desarrollo/`. MUST be invoked with the Skill tool — reading this file is not invoking it — before any file of a new or changed automation is written. Use when someone proposes an improvement or a new automation, asks "is X worth it," asks where development stands, or wants to open or close an initiative, in any language: "quiero añadir / mejorar X", "propongo", "¿vale la pena?", "nuevo pipeline", "nueva funcionalidad", "¿en qué punto está?". Not for building (that's `icm-build`), not for shaping a new department/pipeline/stage (that's `icm-extend`, which this skill hands to), not for running a pipeline.
---

# icm-cto — decide, prioritize, plan

`icm-extend` asks "what shape must this have." `icm-review` asks "is the logic right." `icm-audit` asks "is the structure still sound." None of them asks "is this worth building, what is the simplest version, and in what order" — and none of them leaves a plan a later session can pick up. That's this skill. Its output is files: a verdict in `_desarrollo/backlog.md`, or an initiative folder with a plan.

## Load first — never opine from memory

1. Root `CONTEXT.md`, then [`_desarrollo/CONTEXT.md`](../../../_desarrollo/CONTEXT.md) (initiatives in flight) and [`_desarrollo/backlog.md`](../../../_desarrollo/backlog.md) (what was already evaluated and parked).
2. [`_shared/aprendizajes.md`](../../../_shared/aprendizajes.md) — the rules this workspace learned the hard way. A proposal that re-opens one of them needs a reason.
3. `git status` and `git log --oneline -5`. Uncommitted work gets resolved before anything new is opened — it's the record leak this whole structure exists to prevent.
4. The actual contracts, `_config/`, scripts and tests the proposal touches. Read them; don't recall them.

## Evaluate each proposal

Answer four things, in plain language, and write the verdict down:

- **Value.** What improves and how it would be measured: output quality, the owner's time, reliability. Does it show on every run, or only in rare cases?
- **Cost & Risks.** Does it change a data contract (a JSON key, a file name, a schema)? Then `grep` every consumer in both directions — stages, scripts, tests, fixtures, and the external referrers `reference-integrity.md` warns about — and count the migration. Does it touch a stage that runs a model? Then there is no deterministic test; the only checks are a real run and the human gate, so the cost includes the owner's review time. Does it touch a shared script (a department's `_shared/scripts/`, or anything two pipelines import)?
- **Simple Alternative.** If a version exists with most of the value at a fraction of the risk, propose that one first. A script instead of a model step; fewer stages, when two steps share consumer, tool and failure mode and nobody looks between them; a rule in `_config/` instead of code; a validator warning instead of a new step.
- **Verdict.** `hacer ahora`, `luego`, or `no` — the Spanish tokens, because they get written into `backlog.md` and `plan.md`, which people read — with the why. `luego` and `no` go to `_desarrollo/backlog.md` as one line each, so the decision isn't lost and isn't re-argued next month.

Give the criterion and a recommendation, not a menu. Ask, in plain words, only when the answer would change the design — a threshold, who reviews, whether something is a shortcut or the real process. Don't guess on the owner's behalf; don't ask what the files already answer.

## If it adds structure, the gate comes first

A new department, pipeline, stage, `_config/` or `references/` file goes through `icm-extend`'s gate before any plan exists. The gate's answers are written into the initiative's `plan.md` (or a `gate.md` next to it), not kept in the conversation. A proposal that fails the gate is not planned around it.

## Open an initiative

An initiative is any accepted change that needs more than one session, or touches scripts, tests and contracts together. A one-file fix is not an initiative: it's a branch and a PR, and `icm-build`'s rules still apply to it.

1. Create `_desarrollo/<slug>/plan.md` from [`_shared/_templates/plan-de-iniciativa.md`](../../../_shared/_templates/plan-de-iniciativa.md). Copy, don't write freehand.
2. Fill `## Diseño` before cutting sprints, in its four blocks, not in prose. The final deliverable: file, format, who consumes it, and the approved example it must match in format, fields and length — in a migration, the last output of the old method the owner accepted, as the shape to match, not as truth for every value; with no approved example, producing one with the owner is S01, ahead of any scaffolding. Every input as a real instance opened in this session: a real file name, a JSON's real keys, a connector's real response — an input nobody opened is not known, and one that does not exist yet is written as such. One row per step saying script or model: the model only for prose written for a person, or where a measurement on real input (the script rule run on every real case at hand, hits and misses written down) or a precedent in `_shared/aprendizajes.md` shows no script rule separates the cases; when it classifies, matches, extracts or chooses, its output is the smallest file that holds that decision and a script applies and checks it against data the model does not read; prose is checked by its validator and by the person at its gate. The stage count with the reason for each boundary — a human gate, or a different consumer, tool or failure mode — and «cabría en N−1 si…» answered. The test episodes: one or two already on disk (the workspace's reference episodes are in `_desarrollo/CONTEXT.md`), each with the expected output it is compared against — the approved one, or the previous iteration's — and how. A step with no row does not enter a sprint. `## Diseño` changes the way it was written: by this skill, in the PR that needs the change.
3. Cut the work into sprints: one goal each, one or two sessions each, ordered by dependency and risk, not by arrival. Every sprint names what proves it done — a test, a run on the test episodes compared with its expected output, an observable check — and, if it touches a stage, which rows of `## Diseño` it builds. A change with no way to verify it does not enter a sprint. A sprint builds or changes the automation; running it on a new episode, delivering, catching up a backlog of episodes or finishing a delivery left half-done is operation: not a sprint, not in `_desarrollo/`. It is launched as the pipeline's own «Cadencia» says, and what it finds goes to `backlog.md`, to a one-file fix, or to a new initiative.
4. Decide up front which frozen fixtures or expected outputs the change will legitimately alter, and why. Regenerating a fixture to make a test pass is not verification.
5. Add the initiative's row to `_desarrollo/CONTEXT.md` in the same pass. A folder that exists and isn't in that table is a workspace that lies.
6. Hand over: execution is `icm-build`, one sprint at a time.

## "Where does development stand?"

Answer from disk: the `Estado` line of each sprint file, the PR links in them, `git log`, and the files actually present in `output/`. Never from what a session remembers, and never from what an agent reported — a stage whose output is on disk has finished even if nobody said so.

## Close an initiative

Every sprint `hecho` with its PR merged; `icm-audit` clean on everything touched; `_shared/scripts/presupuesto_de_contexto.py` clean, with no row in «Excepciones vigentes» naming the initiative that closes; `icm-review` done with the owner if the initiative built or changed an automation; `AGENTS.md`, root `CONTEXT.md` and `README.md` reread and still true; each sprint's `Aprendizajes` already copied into `_shared/aprendizajes.md`. Then the row in `_desarrollo/CONTEXT.md` moves to `hecha`. An initiative with anything open stays open, and a second one on the same automation doesn't start until it closes. It closes on the test episodes and, when it built or changed an automation, the review with the owner — never waiting for a new episode to arrive: the first weekly use is operation, and what it finds goes to `backlog.md`, to a one-file fix, or to a new initiative.

## Git

This skill writes files — the plan, the backlog, the index. They reach `main` the only way anything does: [`git-workflow.md`](../_shared/references/git-workflow.md).
