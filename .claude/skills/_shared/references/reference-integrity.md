> Vendored from [RinDig/icm-architect](https://github.com/RinDig/icm-architect) (`references/reference-integrity.md`, MIT licensed), fetched 2026-08-27.

# Reference integrity — the move-safety gate

Restructure's walk test proves the *result* is navigable. It does not prove the *move* was safe. Before proposing a move, enumerate what points at the file. Apparent disuse is not proof.

**A delete is a move with no destination — it needs the same referrer check, arguably a stricter one.** There's no new path to redirect a referrer to; every referrer found either loses that content too or gets rewritten to stop pointing at it. Don't delete a file and only realize what still named it when CI (or the next reader) hits a dead link.

**Verify every path mechanically, never by eyeballing the `../` count.** Counting directory levels by reading the string is exactly how an off-by-one slips in — it looks right on the page and is wrong on disk. After writing or changing any relative link, actually resolve it: `cd` to the referencing file's own directory and `ls` the target (or an equivalent existence check), don't just read the path back.

## What to search

1. **In-vault** — other files in this workspace that name the path.
2. **Sibling-path** — relative `../` references. These break when you regroup folders even if nothing "outside" is involved.
3. **Symlink** — a moved target orphans the link; a moved link disappears.
4. **External** — other repos, deploy scripts, cron, issue trackers, agent configs that hardcode a path in. Nothing in the tree names these, so the walk test cannot see them. Ask the owner. Record what they name on the migration map.

A file with a live referrer is **held**, or moved only if every referrer is updated in the same change. It is not Dead until this comes back clean.

## Destination collision

Before any copy or rename, check whether the destination already exists **case-folded**. On Windows and macOS the filesystem is case-insensitive, so a rename the method itself uses — `CLAUDE.md` → `CONTEXT.md` — silently overwrites an existing `context.md`. A migration map built from a file inventory lists the two files separately. A parity check run *after* the copy cannot catch it: by then the destination is the source.

## Copy, verify, then remove

1. Copy to the new home.
2. Verify parity — file count and content hash (byte-for-byte for text). Zip-based office formats embed metadata; compare unzipped content, not the archive's outer hash.
3. Remove the original only after parity passes. Leave a pointer if anything referenced it.

## Durability

Confirm the workspace root is tracked or backed up before reorganizing inside it. Reorganizing files that live only in a temp dir or a gitignored path is rearranging deck chairs.

## Applied in this workspace

A finance reconciliation pipeline was migrated from a standalone skill living loose on someone's Desktop. We copied and verified (a live `find-col` call against the real spreadsheet succeeded) before touching the original — but only checked in-vault/sibling references (a grep of the Desktop folder), not the "External" category above: no check was done for a cron job, launchd plist, or other automation that might still point at the old script/credentials path. That check is still owed before the old copy is actually deleted.

A product pipeline's scaffolding shipped with a relative `_config/` link one directory level short in every stage that used it — written fresh, not broken by a move, and invisible on a read-through because the string looked plausible. Caught only by actually resolving each path from disk. Separately, deleting several empty placeholder files (`positioning.md`, `testimonials.md`, `sales-playbook.md`, `brand-voice.md`) left three other `CONTEXT.md` files pointing at paths that no longer existed, until each referrer was found and its section removed or rewritten in the same pass as the delete.
