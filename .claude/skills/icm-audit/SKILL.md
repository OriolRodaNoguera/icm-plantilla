---
name: icm-audit
description: Walks this ICM workspace and checks it against ICM conventions — the "walk test." Flags drift such as stale routing tables, missing human review gates, stages doing more than one job, fabricated config values, or non-text state. Reports findings; does not silently fix anything. Use periodically, before trusting the structure, or after several icm-extend runs.
---

# icm-audit — the walk test

The test: act as an agent with no memory of this workspace. Starting only from the root `CLAUDE.md`, walk down through `CONTEXT.md` files exactly as routing directs, into whichever department/pipeline is under review. If at any point you cannot tell where you are, what to do next, or what state things are in — purely from the files, with no guessing — that is a finding.

This skill only reports. It does not edit files, "clean up" drift, or fabricate missing values. Use `icm-extend` (with the human) to actually fix anything found here.

Most people reading this report are not engineers — write findings in plain language (what's wrong, in a sentence a non-technical person would understand), not in ICM jargon. Save the rule-name/technical reference for a parenthetical, not the headline.

## Background

`.claude/skills/_shared/references/` has the underlying theory this checklist is built from: `core.md` (five principles), `forms.md` (is this workspace even using the right shape — a Pipeline audit doesn't fully apply to a Record library or Context map), and `paper-notes.md` (includes the source-integrity check below).

## What to check, walking top to bottom

**Routing integrity**
- Does every folder that exists on disk appear in its parent's routing `CONTEXT.md`? Does every entry in a routing table correspond to a folder that actually exists?
- Root `CONTEXT.md` in sync with actual department folders; each department `CONTEXT.md` in sync with its actual pipeline folders.
- Not just routing tables — every relative link and bare path mention anywhere in the workspace. Don't eyeball the `../` count; actually resolve each one from the referencing file's own directory (see `reference-integrity.md`'s "verify mechanically" note). Flag both directions: a link that doesn't resolve, and a file that was deleted or moved without checking who still pointed at it.

**Template conformance**
- For every department/pipeline/stage `CONTEXT.md` that's new or was touched since the last audit, compare its actual shape against the matching blank template in `_shared/_templates/` (`department-context.md`, `pipeline-context.md`, `stage-context.md`) — not just "does it have the right section names," but literal conformance: heading format (a stage's `# NN_folder-name — job` vs. some other style), the "One job:" line, table column names, and whether an optional section (e.g. `## Human review gate`) is present or omitted per the template's own rule for when it belongs.
- Flag drift even when every file reads fine in isolation on its own — this is exactly the kind of thing that isn't wrong reading any single file, but shows up as two pipelines scaffolded the same week using two different conventions because neither was diffed against the template (this workspace's own history: `finance` and `customer-success`'s stage folders used hyphens where the template and `product` used underscores, and only got caught by an explicit audit pass, not by reading any one pipeline).
- Where an entire pipeline/department drifted the same way in every instance (not just one outlier), that's a signal the template itself may be stale relative to what's actually being built — flag both the instances and whether the template needs updating, not just the instances.

**Stage contracts**
- Does every stage folder have a `CONTEXT.md` with `## Entradas` / `## Proceso` / `## Salidas` (this workspace's contracts are in Spanish; the headings are the ones in `_shared/_templates/stage-context.md`)?
- Does every stage do one job? Read the Process section — if it bundles two failure modes or two consumers (a fetch from a live system and a reconciliation; a write and a notification), flag it as a one-stage-one-job violation; two verbs alone are not two jobs (`icm-extend`'s gate 1).
- Does every stage have an `output/` folder?

**Scheduled-run execution (for anything deployed — has a `_config/schedule.md`)**
- Does its Prompt invoke the shared `icm-run` skill (per `_shared/_templates/schedule-context.md`), rather than bespoke "run end to end" prose written freehand for this one pipeline? A pipeline reinventing its own chaining instructions is a template-conformance violation now, not just a style choice — `icm-run` is what actually guarantees a scheduled run doesn't silently stop mid-pipeline.
- Cross-check against real run history if this workspace has any: per-stage run counts over the last 1-2 weeks, from whatever run log exists (a logging layer isn't part of the starter kit — if one has been added since, use it; if not, fall back to the timestamps on files in each stage's `output/`). A pipeline whose stage 01 shows many clean runs while every later stage shows zero (or far fewer) is stalling mid-pipeline — flag it even if its `schedule.md` looks correct, since this is runtime behavior, not a documentation-shape problem. In the workspace this starter was extracted from, this check is what first caught both a pipeline silently stopping after stage 01 and a pipeline going quiet because a connector was unauthorized.

**Human review gates**
- For any stage whose Process involves interpretation, categorization, matching, or judgment: is there a `## Revisión humana` section naming who reviews it and when? Flag stages that make judgment calls with no named gate.
- Is the gate's cadence consistent with what the pipeline's own `CONTEXT.md` claims (e.g. pipeline says "weekly review" — does the stage doing the judgment work actually say so too)?

**Factory vs. product hygiene**
- Anything in `_config/` or `references/` that looks like it changes every run (dates, specific transaction IDs, one-off results)? That belongs in `output/`, not the factory.
- Anything in `output/` that looks like it should be stable config reused every run? That's product folders being used as config — flag it.

**No fabricated values**
- Any `_config/` file that looks "finished" with specific-looking values (tolerances, IDs, mappings) — check whether they were ever confirmed by a human, versus quietly filled in to make the pipeline look runnable. If you can't tell from the file history/conversation, flag it as unverified rather than assume it's fine.

**Reference direction**
- Does any `_shared/`, `_config/`, or `references/` file name which specific stage/pipeline currently uses it ("used by X," "stages 02-03 are its first consumers," "see the open question in Y's CONTEXT.md")? Flag it — references must point one way, consumer → shared. A shared file describes its own content only; it never tracks its own consumers, since that goes stale the moment a second consumer appears or the first one changes.

**Stale content**
- Any file where a correction was made but the superseded text is still sitting nearby (old and new numbers, old and new process steps) instead of being replaced? Flag it — see `core.md`'s Library rules.

**Decision-process residue**
- A `CONTEXT.md`/`_config` file should state the current, final fact — not the deliberation that produced it. Flag: "Settled"/decision-log sections, "confirmed with [person] on [date]" attribution tags, "Correction: this was previously written as X, that was wrong" meta-narrative, or any mention of an alternative that was considered and rejected (e.g. a "no dry-run" note that only makes sense next to the dry-run option it's negating). Once a decision is made, the rejected alternative and the who/when of deciding are noise in a living contract — that history belongs in commit messages or a PR description, not in the file itself.
- Don't over-strip this: a genuine design **rationale** — the *why* behind a rule, especially one that documents real data checked and cites concrete evidence to stop the rule being re-litigated later (e.g. `inactive-accounts-check/_config/thresholds-and-rationale.md`'s "Why this logic" section, or a trigger rule citing the specific real tickets that proved a mechanism) — is not residue and should stay. The test: does this sentence describe *what's true and why*, or does it describe *the meeting that established it*? Keep the former, cut the latter.

**Plain-text interface**
- Any stage relying on state that isn't a markdown/text file in the workspace (e.g. an external database as the only record of what happened, a script's in-memory cache)? Flag it — the filesystem should be the state machine.

**Token discipline**
- Don't estimate sizes by eye: run `.venv/bin/python3 _shared/scripts/presupuesto_de_contexto.py` (with `--solo <path>` for a scoped audit) and report its errors, its warnings and the `RESULT` line. A file over budget is usually scope creep in that folder; for a reference, `_config/` or shared file the warning names its fattest section, for a `CONTEXT.md` find it by reading.
- What the counter can't see, judge with the cut rule in `_shared/presupuesto-de-contexto.md` («Qué se queda»): flag sentences in the five fat classes, respecting its two limits, and sentences in the six forms of «Qué confunde», same file.

**Source-integrity signal (from the original paper, §6.3)**
- Look at recent commit history / PR history for a stage's output or config. If the same kind of correction has happened more than once at the same stage (the same number is always wrong, the same phrasing always gets edited) — that's not "just edit it again," that's a sign the stage's `CONTEXT.md` or `_config/` is missing a rule. Flag it by name: "this looks like a recurring correction — the source, not just the output, may need updating."

## Output format

Report findings as a flat list, each with: the file/folder path, what's wrong, and which ICM rule it violates (reference the specific point from `icm-extend`'s gate). End with a one-line summary: clean, or N findings needing a human decision. Do not propose to auto-fix — surface it and stop.
