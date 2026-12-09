---
name: icm-review
description: Interactive logic shakedown for an automation in this workspace — walks it piece by piece with the human, verifies documented rules against the real live systems it touches, and fixes contradictions on the spot. Pairs with icm-extend (which gates creation) and icm-audit (which checks structure, not logic). Use once a new automation looks done, whenever someone asks to "review it again" / "make sure it's working as expected," or after a change big enough that old assumptions might not hold anymore.
---

# icm-review — the logic shakedown

`icm-extend` gates *building* something. `icm-audit` checks the *shape* is still ICM-compliant. Neither one asks "does this automation actually do the right thing" — that requires someone who knows the business walking through the actual rules with an agent that will push back, verify, and fix. That's this skill.

This is not a report-only skill like `icm-audit`. Fix things as you find them, in conversation, the same session.

## The two loops

Run these in order. Don't skip the second one — a review conversation edits files, and editing files is exactly how the last review introduced a fresh structural bug (a folder move silently dropped every `output/` folder; `icm-audit` caught it afterward, nothing in the review conversation itself would have).

### Loop 1 — walk it, piece by piece, with the human

1. Identify the automation's pieces (its pipeline `CONTEXT.md`, then each stage in order, then `_config/` files as they come up naturally). Do not explain them all up front.
2. Explain **one piece at a time**, in 3–4 short paragraphs max, in plain language — what it does, not its migration history or how it was validated in the past. Then **stop**. Wait for the human before moving to the next piece. If they say "continue" with no comment, treat the piece as confirmed and move on — don't re-litigate it.
3. At every piece, actively look for reasons to doubt it, don't just narrate it:
   - Contradicts another piece already covered (two files disagreeing about who decides something, a date/amount/currency rule stated two different ways).
   - An edge case with no stated handling ("what happens if this doesn't match," "what if two of these show up at once").
   - A rule that reads like it was inferred rather than confirmed — say so plainly rather than presenting it with unearned confidence.
   - If the automation touches a live system this session has a real connector for (an MCP tool, an API), **use it** — pull a couple of real records and check the documented rule actually holds. This is the single highest-value thing this skill does; a rule that sounds plausible on paper can be flatly wrong about the real data (in this workspace's own history: a currency field that turned out to already be converted, a "date decides the month" rule that turned out to be off by over a week on real invoices). Don't just ask the human to confirm what a file says — go check. For a stage that writes to a live system, this is also where its first real write happens, with the owner present and the system's state read afterwards (the vault's `git status`, the Drive folder): the sprint proved it with a dry run or on a copy, and the real write is not a sprint.
   - A reference to a personal skill (`~/.claude/skills/...`) — check whether it's actually been ported into this repo already (grep for "ported from `<skill>`" in `_shared/` and department `_shared/` folders) before trusting the personal-skill path is still the right pointer; if it has, the reference is stale and should point at the repo file instead. Separately, for any dependency that's genuinely still personal-skill-only, confirm it's actually installed on whatever machine runs this automation unattended — don't assume. (Real incident from the workspace this starter was extracted from: a deployed pipeline kept citing two personal-skill paths long after one of them had been ported into the repo; the scheduled runs kept reporting the skill "missing" and improvising a workaround instead of failing loudly.)
   - A sentence that doesn't change what the model does in this run — history, evidence, a full command inside a contract, a rule repeated from another file, an explanation, text meant for the person: judge it with «Qué se queda» in `_shared/presupuesto-de-contexto.md` and cut it with the human; a sentence the model could not apply, with «Qué confunde» in the same file.
   - For an automation deployed on a `_config/schedule.md` cadence, check whether every stage's query against a live external system is actually bounded to roughly the run window (or otherwise incremental/cursor-based), not an unbounded "today"/"all" scan. An unbounded window means every later run in the same day re-scans and re-checks work an earlier run already did, and cost grows through the day instead of staying flat. (Real incident from the workspace this starter was extracted from: a stage searched an unbounded `completed:today` window on a 5-minute cadence — a single run re-checked 94 tickets it had already seen, and the cumulative cost across every automation sharing the org's quota started causing rejected runs.)
4. When the human corrects something, especially a foundational rule (a "golden rule," a core assumption every stage depends on):
   - Trace every file that assumption touches — other stages' Inputs/Outputs, shared `_config/`, `references/`, and (check for this specifically) any meta-skill file elsewhere in this workspace that names this automation as a worked example. A correction that only touches the one file it started in is very likely incomplete.
   - If the old version was described as "validated" or "confirmed," say explicitly that this claim no longer holds and needs re-doing — don't let a stale confidence claim survive next to a rule that just changed underneath it.
   - Apply the core.md rule this workspace already has for this: an update leaves nothing stale behind. Old and new versions of the same fact sitting in one file, or in two files that now disagree, is a defect this same skill should have caught.
5. When something is genuinely the human's call and not inferable from the files (a threshold, a naming convention, "is this a shortcut" a business judgment) — ask, in plain language, and don't guess on their behalf. When they explicitly hand you discretion instead of giving you a precise number, say so in the config file rather than inventing a precise-looking value or leaving a "TODO" that misrepresents an intentional judgment call as an unresolved one.

## Talking to a non-technical requester

Most people who ask for this are not engineers. Explain findings the way you would to someone who built the business logic but didn't write the files — plain language first, the technical/file-path reference as a parenthetical. If they use an approximate or garbled term for something, don't ask them to rephrase — confirm your interpretation back in plain words instead.

### Loop 2 — audit the result

Once the human is done walking the pieces (or says to wrap up): invoke `icm-audit` on whatever was touched. A review conversation edits files live; that's exactly the kind of change `icm-audit`'s checklist (routing integrity, stale content, stage contracts, output/ folders existing) is built to catch. Fix what it finds before reporting done — don't hand the human a list of new findings from the pass that was supposed to leave things clean.

**Any time this session added, moved, or deleted a file, mechanically verify every relative link that touches it — don't eyeball the `../` count.** Read `reference-integrity.md` in the same references folder as `core.md` and actually apply it: enumerate every referrer to the old/new path, then test each one by resolving it from the referencing file's own directory (e.g. `ls` the target path from there), not by inspecting the string. This workspace's own history has both directions of this bug: a stale reference left behind after a delete, and a freshly-written link that was off by one directory level from the start. Both are the kind of thing that looks fine on a read-through and only breaks in CI or for the next reader.

## Once both loops are done

Same git discipline as `icm-extend`: follow `_shared/references/git-workflow.md` ([link](../_shared/references/git-workflow.md)) — batch the fixes from this session into commits on a branch, never push to `main` directly, and merge only on the approver's word in the chat. Report back what changed, what's still open (genuinely unresolved TODOs vs. deliberate judgment calls — don't conflate the two), and what the human still needs to decide or supply.

## Pairing with icm-extend

`icm-extend`'s own closing steps should point here: once a newly-scaffolded automation is committed, invoking this skill before calling the work done is what actually catches whether the new automation's logic makes sense, not just whether its folder shape does. If `icm-extend`'s SKILL.md doesn't yet say this, that's a gap in that file, not a reason to skip this step.
