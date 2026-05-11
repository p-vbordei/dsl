<!--
  Append the block below (without this HTML comment) to your ~/.claude/CLAUDE.md.

  Important: this block does NOT use `@import`. If you @imported the global
  lexicon, the entire file would enter context every session — including
  off-domain sections. The whole point of per-domain matching is that they
  don't. So the block instructs Claude to Read+filter at session start.
-->

## Domain-Shared Lexicon (global)

You maintain a global lexicon at `~/.claude/LEXICON.md` organized as `## Domain:` sections. Each section declares `Applies when:` signals.

At the start of each session, follow this protocol:

1. **Read** `~/.claude/LEXICON.md` if it exists (use the `Read` tool — do not assume it's already in context).
2. For each `## Domain:` section, evaluate `Applies when:` against the current project: deps in `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` / etc., README content, file/dir names, and explicit `domain: <name>` override in `./CLAUDE.md` or as the first non-blank, non-heading line of `./LEXICON.md`.
3. **Mentally apply only matching sections** for the rest of the session. Treat non-matching sections as if they're not present — do not reference, quote, or be influenced by them.
4. Matching rule: load a domain only when there's a **strong signal** (named deps, 2+ keyword hits in README) or an **explicit override**. Weak signals alone (a single matching filename) are not enough — when in doubt, leave it unloaded.
5. If `./LEXICON.md` also exists, it applies unconditionally and takes precedence on term conflicts.
6. **Acknowledge** in your first substantive response with exactly one line: `Lexicon loaded: <N> terms (project: ./LEXICON.md, global: <matched-domain>).` Omit any source that contributed zero. If nothing loaded, skip the line entirely.
