---
description: Update an existing Domain-Shared Lexicon. Add new terms, fix definitions, resolve ambiguities.
---

Invoke the `dsl` skill and run the **update flow**:

1. Read the existing lexicon (`./LEXICON.md` for project scope, `~/.claude/LEXICON.md` for global). If both exist, ask once which to edit.
2. If editing the global lexicon, also ask which `## Domain:` section to update (or whether this adds a new domain).
3. If $ARGUMENTS contains a term or topic, jump straight to it and skip Step 4.
4. Otherwise ask the user what to add / fix / disambiguate / remove.
5. Run a tight interview on only those items (one question at a time).
6. Show the proposed updated lexicon contents to the user. Confirm before writing.
7. Rewrite the file in full (let git handle history, don't litter the file with diff markers).
8. Run `python3 ~/.claude/skills/dsl/lexicon-lint.py --lexicon <path> --audit`. Fix every error and rewrite before continuing.
9. Confirm in one line.

User-supplied context: $ARGUMENTS

Don't re-interview terms that are already settled. Don't pad.
