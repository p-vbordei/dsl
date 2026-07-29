---
description: Extract domain terms from a file, URL, or pasted text and fold them into the lexicon.
---

Invoke the `dsl` skill and run the **ingest flow**:

1. Source: $ARGUMENTS (a file path, URL, or pasted text). If empty, ask the user once.
2. Read the source. For URLs use `WebFetch`. For binary formats (PDF, .docx) ask the user to convert or paste.
3. Extract domain-relevant noun phrases, acronyms with expansions, repeated capitalized terms, and `X is a Y` definitional patterns. Skip generic programming jargon unless it has domain-specific meaning here.
4. Present a short candidate list with proposed one-sentence definitions drawn from the source.
5. Let the user accept / edit / reject each (use `AskUserQuestion` where available).
6. Merge accepted terms into the lexicon (project or global, ask once if ambiguous).
7. Show the user the proposed lexicon contents and confirm before writing.
8. Rewrite the file, then run `python3 ~/.claude/skills/dsl/lexicon-lint.py --lexicon <path> --audit`. Fix every error before continuing.
9. Confirm in one line.

If the source is an existing `UBIQUITOUS_LANGUAGE.md`, `CONTEXT.md`, `GLOSSARY.md`, or similar, this is a migration: extract entries verbatim where possible, preserving definitions and aliases, then proceed normally.

Don't dump everything from the source. The lexicon is for terms with real ambiguity or genuine domain meaning, not for every noun you see.
