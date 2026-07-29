---
description: Start a structured session to build a Domain-Shared Lexicon (project or global). Interview, ingest material, or scan the codebase.
---

Invoke the `dsl` skill and run the **initialization flow**:

1. Detect existing lexicons. If a `./LEXICON.md` (or `~/.claude/LEXICON.md` for global scope) already exists, ask the user once: `extend the existing lexicon` / `start a new one (overwrite)` / `cancel`. Default and recommended is `extend`. Defer to the update flow.
2. Ask the user once for the scope: `project` / `global-new-domain` / `global-add-to-existing`.
3. Ask the user once for the extraction method: `interview` / `ingest` / `scan` / `hybrid`.
4. Run the chosen flow per the skill's Step 2 (interview, one question at a time, using `AskUserQuestion` where available).
5. Show the proposed lexicon contents to the user. Confirm before writing.
6. Wire up the matching `CLAUDE.md` per the skill's Step 4. If `CLAUDE.md` doesn't exist yet (project or global), propose creating it. Show the snippet before writing.
7. Run `python3 ~/.claude/skills/dsl/lexicon-lint.py --lexicon <path> --audit`. Fix every error and rewrite before continuing. Report the audit line verbatim.
8. Confirm in one line.

User-supplied context (optional): $ARGUMENTS

Stay within scope: terms and their meanings only. No ADRs, no design docs, no refactors.
