# Lexicon

<!--
  This file is consumed by the dsl skill. Keep it focused on terms and meanings.
  No design decisions, no architecture, no how-to. Just vocabulary.

  TWO FORMS:

  1. PROJECT form (./LEXICON.md): drop the `## Domain:` wrapper. Every term
     in this file applies to this project unconditionally. Start with the
     first `###` subgroup below.

  2. GLOBAL form (~/.claude/LEXICON.md): wrap each domain in its own
     `## Domain: <name>` section with explicit `Applies when:` signals. The
     AI loads only matching sections at session start. Keep this form below.
-->

## Domain: <domain name>

**Applies when:**
- Project deps include: `<lib-a>`, `<lib-b>`
- README mentions any of: `<keyword1>`, `<keyword2>`, `<keyword3>`
- File extensions present: `.<ext>`
- Directory names contain: `<dir>/`
- Explicit override: a line `domain: <domain-name>` anywhere in the project's `./CLAUDE.md` or as the first line of `./LEXICON.md`

### <subgroup, e.g. Order lifecycle>

<!--
  Definition rules (checked by `lexicon-lint.py --audit`):
    - one sentence, 25 words or fewer
    - no semicolons
    - never use the term inside its own definition
  Add a part-of-speech marker, **Tap** *(v.)*, when a word is both noun and
  verb. Those are two entries, not one.
  Aliases are a linted banned-word list: only list words someone would
  genuinely reach for to mean this term.
-->

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Term A** | One-sentence definition. | synonym1, synonym2 |
| **Term B** | One-sentence definition that may reference **Term A**. | other-name |

### <another subgroup, e.g. People>

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Term C** | One-sentence definition. | alias |

### Relationships

- A **Term B** belongs to exactly one **Term A**.
- **Term A** produces one or more **Term B**.

### Flagged ambiguities

- `account` was used to mean both **Customer** and **User**. These are distinct: **Customer** places orders, **User** is an authentication identity that may or may not represent a **Customer**.

### Example dialogue

> **User:** When a **Customer** places an **Order**, do we create the **Invoice** immediately?
>
> **Domain expert:** No. An **Invoice** is only generated once a **Fulfillment** is confirmed. A single **Order** can produce multiple **Invoices** if items ship as separate **Shipments**.
>
> **User:** So if a **Shipment** is cancelled before dispatch, no **Invoice** exists for it?
>
> **Domain expert:** Right. The **Invoice** lifecycle is tied to **Fulfillment**, not to **Order**.
