---
name: icm-run
description: Executes a numbered-stage ICM pipeline end-to-end, in one session, for a scheduled/automatic run. Invoked by every deployed pipeline's `_config/schedule.md` Prompt (see `_shared/_templates/schedule-context.md`) — the one shared place that knows how to correctly chain through a pipeline's stages, so no pipeline's own CONTEXT.md has to restate that logic. Not for a direct/manual invocation given interactively by a person — a human present is already unambiguous about when to stop.
---

# icm-run — execute a scheduled pipeline run

One job: given a pipeline folder, run every stage it actually needs, in order, in this one
session — reliably, the same way for every pipeline, without any pipeline's own `CONTEXT.md`
needing to explain how a scheduled run chains through stages.

## Process

1. Read the pipeline's own root `CONTEXT.md` (Propósito, Cadencia, Etapas, Configuración compartida).
2. Discover the real stage order from disk — `stages/NN_*/` folders, sorted numerically. This is
   authoritative; don't rely solely on the prose Stages list, which can drift out of sync with it.
3. Run stage 01 exactly per its own `CONTEXT.md` (Inputs/Process/Outputs), including its
   `log-run.py` call.
4. After each stage finishes, decide before doing anything else: does this run have real further
   work? A stage's own `CONTEXT.md` defines what "nothing to do" looks like for it (zero
   candidates found, an explicit before-scope skip, etc.) — if that's the case, stop here; this is
   a clean, non-error end of the run. Otherwise, continue immediately into the next stage folder,
   in this same session, without asking for confirmation and without ending the turn early.
5. Repeat step 4 until either every stage has run, or a stage's own `CONTEXT.md` documents a human
   review gate that legitimately pauses forward progress (name it explicitly if so — most stages
   don't have one; document-shipped-feature's post-publish gate is the documented exception, not
   the default).
6. If a stage's own `## Entradas` name a live tool/connector that isn't authorized or reachable in
   this session, don't just say so in a text reply and stop — write the failure into that stage's
   own `output/` as a dated file naming exactly what was missing, and say so in the run's final
   report. On an unattended run, a session that ends quietly with no output is indistinguishable
   from "nothing to do," and stays invisible until a human notices missing work days later. If
   this workspace later adds a run-logging layer, this is the step that calls it.
7. Never let the trigger mode's name (e.g. "automatic sweep") stand in for "run only the stage
   that name describes." A mode's name describes how work gets found or scoped for this run
   (usually stage 01's job) — never how many stages the run covers.

## Why this is a skill, not per-pipeline prose

This exact ambiguity — "automatic sweep" read as "run stage 01, then stop" — silently stalled
`document-shipped-feature` for days despite it finding real candidates every hour. Fixing the
wording in one pipeline's `CONTEXT.md` only fixes that one pipeline; a shared skill fixes it for
every current and future scheduled pipeline at once, and keeps every pipeline's own `CONTEXT.md`
free of chaining mechanics it would otherwise have to get right (and keep right) on its own.
