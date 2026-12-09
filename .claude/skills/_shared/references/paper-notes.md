> Notes taken directly from the original paper — not from any derivative skill/repo. Fetched and read 2026-08-27 from arXiv.

# Notes from the original manifesto

**Interpretable Context Methodology: Folder Structure as Agentic Architecture**
Jake Van Clief, David McDermott — Eduba, University of Edinburgh
arXiv:2603.16021 (submitted March 2026), CC BY 4.0.
The paper's own abstract calls the method the "Model Workspace Protocol" — same thing, earlier/alternate name. `core.md` and `forms.md` in this folder are a later distillation by a derivative skill (`icm-architect`); this file covers what's in the paper itself that those didn't carry over.

## Control surface: framework vs. ICM (Table 1)

The paper's actual argument for *why* to choose ICM over a multi-agent framework, dimension by dimension:

| You need to... | Framework approach | ICM approach |
|---|---|---|
| Change stage order | Edit orchestration code, redeploy | Rename or reorder folders |
| Modify a prompt | Edit agent configuration in code | Edit a markdown file |
| Add or remove a stage | Write a new agent class, update orchestrator | Add or delete a folder |
| Inspect intermediate state | Add logging, build a dashboard | Open the folder, read the files |
| Hand off to another person | Document environment, dependencies, setup | Copy the folder |
| Who can make changes | Developer | Anyone with a text editor |
| Error recovery mid-pipeline | Built-in retry, fallback, exception handling | Manual re-run of the failed stage |
| Conditional branching | Programmatic routing on agent output | Human decides between stages |
| Concurrent execution | Native parallel agent coordination | Sequential by design |
| External service integration | Programmatic API calls, auth management | Local scripts or MCP connections |

The first six rows are where ICM wins outright for sequential, human-reviewed work. **The last four rows are honest weaknesses, not spin** — this is exactly why `_config/review-policy.md`-style human decision points exist in this workspace instead of pretending ICM does automated branching or built-in error recovery: it doesn't, by design.

## The Source Integrity / Edit-Source Principle (paper §6.3) — not yet enforced by tooling, but worth applying by hand

The paper's review gates (what we call the human review gate) let a human edit *output* before the next stage runs. That's necessary but the paper argues it's not sufficient: **editing output fixes this one run; editing the source fixes every future run.**

Concretely: if a script/stage keeps getting corrected the same way, run after run (e.g. the same kind of number always wrong, the same phrasing always adjusted) — that's diagnostic information pointing at a fixable problem in the *source*: an underspecified stage contract, a missing rule in `_config/`, a reference file that needs a stronger example. Treating it as "just edit the output again this week" lets a recurring, fixable defect masquerade as one-off correction forever.

This isn't something the current tooling detects automatically (the paper names this as unsolved future work — "output provenance," "cross-stage trace verification," none of it implemented anywhere, including here). It has to be done by a human noticing the pattern. `icm-audit` in this workspace has a checklist item for exactly this — see its SKILL.md.

## Honest empirical status — don't oversell this when defending a decision

The paper is upfront that its evidence is thinner than it might read:
- Practitioner observations (the U-shaped editing pattern: heavy at stage 1, light in the middle, heavy at the final stage) come from **self-reported conversations with an invite-only community of 33-52 people**, not instrumented measurement or controlled study.
- All testing was done with **a single model family** (Claude Opus/Sonnet). Whether the five-layer hierarchy or the token-budget numbers generalize to other model families is explicitly named as untested.
- **No controlled comparison** has been run between ICM's staged loading and a monolithic prompt on the same task — the claim that scoped context improves output quality rests on related literature ("lost in the middle") and practitioner judgment, not a measured effect size in this paper.

None of this invalidates the method — it's a young, honestly-scoped protocol, not a disproven one. But when arguing for an ICM structural choice against pushback, cite the *mechanism* (folder-as-state, plain-text interface, layered loading) rather than implying this is settled, measured science.

## Where this workspace's shape doesn't match the paper's example pattern, and why that's fine

The paper's own worked examples (script-to-animation, slide-deck production) are **content pipelines**, where the U-curve holds because stage 1 is creative direction-setting and stage 3 is alignment-checking against that direction. A finance reconciliation pipeline doesn't have that shape — stages 01–02 (fetch) carry no judgment at all, and the judgment concentrates entirely in stage 03 (reconcile) with the review gate sitting after 04/05. That's a legitimate different distribution of where judgment lives, not a deviation from ICM — the paper's own principles (one job per stage, review gate where a human actually needs to check) still hold; only the *shape* of which stage carries the judgment differs by domain. Don't force every pipeline in this workspace into the content-pipeline U-curve just because that's what the paper illustrates.
