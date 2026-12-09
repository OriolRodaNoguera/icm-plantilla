---
name: icm-build
description: Executes one sprint of an initiative planned under `_desarrollo/` — resumes from the sprint file, builds under this workspace's rules for scripts, contracts and tests, proves every claim with fresh output before calling it done, and closes with a pull request. Use for "continúa el sprint," "ejecuta el sprint N," "sigue con la iniciativa X," or as soon as `icm-cto` has an initiative planned. Invoke it with the Skill tool; reading this file is not invoking it. Not for deciding what to build (`icm-cto`), not for shaping structure (`icm-extend`), not for running a pipeline on a new episode, which is operation.
---

# icm-build — execute a sprint

One job: take the next sprint of an initiative from `pendiente` to `hecho`, leaving on disk everything a session with no memory needs to continue or to trust the result.

## Resume — the state is what's on disk

1. Read `_desarrollo/<slug>/plan.md`, then its `sprints/`. The first sprint not in `hecho` is the one. If it's `en curso`, its `## Hecho` says exactly where it stopped.
2. Before redoing anything, check the files: `output/` folders, scripts, tests, the branch. A step whose result is on disk has finished even if no session reported it. An agent once died at the session limit with its output already written and complete.
3. Read [`_shared/aprendizajes.md`](../../../_shared/aprendizajes.md). The build rules below are its short form; the evidence lives there.
4. `git status`. Uncommitted work from a previous session is resolved first — committed to the sprint's branch or reverted with a note in the sprint file.
5. New sprint: create its file from [`_shared/_templates/sprint.md`](../../../_shared/_templates/sprint.md), set `Estado: en curso` and the branch name, create the branch from `main`.

## Build rules

1. **Migrating something that exists:** regression test first, with the old method's real inputs and outputs as fixtures; adapt only after it passes. The code is the source; documentation is rewritten from it, and every divergence found becomes a `TODO` for whoever decides. `grep` imports and `sys.path` in both directions before moving a file; apply [`reference-integrity.md`](../_shared/references/reference-integrity.md).
2. **Script first; the model only for prose, or where no script rule separates the cases.** Summing, counting, comparing, matching, validating is Python — including the classification a rule can do, tried on every real case at hand before any model is asked. The model does what a script cannot: write prose for a person, or decide what a measured script rule gets wrong. When it decides, it writes the smallest file that holds that decision — a key on the script's proposal, a map of borders, a category per segment, never a copy of the input — which a script applies and checks against data the model did not read; prose is checked by its validator and by the person at its gate. Moving a model step to a script is a legitimate sprint; the reverse needs the measurement, hits and misses on real input, or a precedent in `_shared/aprendizajes.md` («Cuando el criterio es el significado del texto, ningún umbral lo sustituye», «Decidir si una frase cambia el estado del mundo es interpretación, no coincidencia de patrones»).
3. **A value read by a person and by a script lives in both places, with one test that ties them.** A `_config/*.md` table and a script constant drift apart otherwise.
4. **A validator never skips silently.** A check that can't run is a warning or an error stating what was looked for and what was found. Paired files are located by derived name; more than one candidate is an error.
5. **Explicit input and output flags; paths relative to the repo root; secrets by variable name** from `_shared/credentials/`, never by value.
6. **A generated view is checked column by column with real input.** A file that generates without error can still have an empty column nobody sees.
7. **Contracts are stamped from `_shared/_templates/`,** routing is updated in the same pass, and a value nobody has decided is a `TODO`, never a plausible number. `_config/` holds the rule; the case and the figures behind it go to `aprendizajes.md`.
8. **Surgical.** Only what the sprint names. An out-of-scope finding goes to `_desarrollo/backlog.md`, not into this branch. A changed contract migrates every consumer in the same sprint — `grep` the old key or name before calling it done.
9. **Tests after every change** to a script or a schema: the test command the pipeline's own `CONTEXT.md` or `README.md` names. A test or eval that no longer runs is fixed or deleted in the same change, never left pointing at a dead folder.

## Verify before claiming anything

No `[x]`, no `hecho`, no "works" without fresh evidence, written into the sprint's `## Verificación` with the date:

- Name the command that proves the claim, run it now, read the whole output and the exit code, then write what was observed — not what was expected. "Debería funcionar", "parece que", "probablemente" are not verification.
- Tests green is the floor. Anything that touches a stage also needs one real run on real input: the test cases the plan names in `## Diseño` («Casos de prueba»), already on disk in the main checkout, never the week's new input — a one-file fix with no plan names them in the sprint file or the PR description, the reference cases of `_desarrollo/CONTEXT.md` unless there is a reason. Record the figures that matter (counts, durations, warnings, sizes) and compare the output with the expected one, the approved output or the previous iteration's: byte for byte for a script; for a model stage, the properties the contract fixes (times, counts, limits, the validator), with a control run under the old contract when the contract changed (`aprendizajes.md`, «Una ejecución real con modelo se compara con un control, no con la salida versionada»). Every difference is explained in `## Verificación`; the owner accepts them in the review. When the test cases cannot distinguish the change, add constructed cases that do, and write what the episodes could not show («Un episodio real puede no distinguir dos reglas»). A synthetic or minimal input is not a real run; a new input is not a verification either, it is operation. A stage that writes to a live system (a shared drive, a database, an external repo) is verified with its dry run or on a copy, and the proof is the system's state afterwards (the vault's `git status`, the Drive folder listed) unchanged; the first real write happens with the owner present, in the `icm-review` that closes the initiative, not in a sprint. The run's brief also asks for the rules it could not apply or found ambiguous; each one is a defect of the instruction, fixed in this sprint or sent to `backlog.md`.
- A first run that needed no fixes usually means the input wasn't representative. Check that before believing it.
- What another agent or subagent reported is a claim, not evidence. Look at the file.

## Close the sprint

1. Against `## Diseño` of the plan: every step built is in the script/model table as it was built, every stage boundary is in the stage table with its reason, and the sprint that produces the deliverable gives it the format, fields and length of the approved example. A step that changed side, or a stage the table did not have, goes back to `icm-cto` when it changes the deliverable, another stage or a shared file; otherwise it goes into «Decisiones tomadas en este sprint» with the measurement rule 2 asks for — never silently. A plan older than that section has none: then the sprint writes the rows for what it built into its decisions, without reopening the plan.
2. Code review of the diff for scripts and tests: the built-in `/code-review`. Fix what's confirmed; note what's deferred in the sprint file.
3. Context budget: `.venv/bin/python3 _shared/scripts/presupuesto_de_contexto.py --solo <path>` on every factory file or folder touched, with no errors (a load or entry-chain error shows under every file that adds to it; warnings are read, not required to be zero). The fix for "sobre tope" is cutting by the rule in `_shared/presupuesto-de-contexto.md`, not a new exception; if the sprint adds or raises one anyway, the sprint file says which and why.
4. Cold read, on any sprint that writes a contract, a reference, a `_config/`, a routing or a `_shared/` file: a subagent with a clean context, told not to read `_desarrollo/` or `.claude/`, walks from `AGENTS.md` to the stages touched and lists the contradictions between files it loaded together, the paths that don't resolve, the assumptions it made and the questions it couldn't answer. Judge each finding with «Qué confunde» in `_shared/presupuesto-de-contexto.md`; fix it before the PR or send it to `backlog.md`; write the count into `## Verificación`. A sprint's own audit is not this: the session that wrote the files already knows what they mean.
5. `icm-audit` on everything touched. A build session edits contracts and links; that's how structure breaks while logic is being fixed. Resolve every relative link mechanically from its own directory.
6. Reread `AGENTS.md`, root `CONTEXT.md` and `README.md`. Fix what this sprint made untrue — a sprint that changes the state of the workspace and leaves those three unchanged is how the next session starts with a lie.
7. Copy the sprint's `## Aprendizajes` into `_shared/aprendizajes.md` under the right topic, in that file's form (rule, what happened, what is done now).
8. Git per [`git-workflow.md`](../_shared/references/git-workflow.md): commit with the why, push, open the PR, write its link into the sprint file, set `Estado: hecho`. The PR's «Presupuesto de contexto» check runs the budget script on the merge with `main`; red means cut in this PR, never in a follow-up. Then ask the approver for the word and merge on it, as that file says — never without it. If this sprint completed or changed an automation, `icm-review` with the owner precedes calling the initiative done — that is `icm-extend`'s own closing rule.

## Report back

What was built; the verification as observed, not as intended; what's pending and why, separating a genuinely unresolved `TODO` from a deliberate judgment call; what the owner still has to supply before the next sprint or the next run.

Report on the automation, never on an episode's content. A date, a claim or a word inside an output is an editorial matter that the pipeline's own human review handles; it goes neither into this report nor into the sprint's pending list. The build session builds.
