#!/usr/bin/env python3
"""lexicon-lint: make LEXICON.md enforceable instead of aspirational.

    lexicon-lint.py --audit              check the lexicon's own hygiene
    lexicon-lint.py FILE [FILE...]       flag banned aliases in files
    cat notes.md | lexicon-lint.py -     ... on stdin
    lexicon-lint.py --selftest           run the built-in checks

Exit 1 when anything is found. Python 3 stdlib only, no install step.

The "Aliases to avoid" column is a banned-word list, and a banned-word list
nobody checks is counterfeit trust. This is the check.
"""
import argparse
import os
import re
import sys
from collections import namedtuple

Entry = namedtuple("Entry", "term pos definition aliases domain line")

MAX_DEF_WORDS = 25  # ASD-STE100 descriptive-sentence cap

DOMAIN_RE = re.compile(r"^##\s+Domain:\s*(.+?)\s*$")
POS_RE = re.compile(r"\s*\*?\((n|v|adj|adv)\.?\)\*?\s*$", re.I)
SEP_RE = re.compile(r"^[\s:|-]+$")
NOTE_RE = re.compile(r"\([^)]*\)")
SENTENCE_BREAK_RE = re.compile(r"[.!?]\s+\S")
SUPPRESS_RE = re.compile(r"lexicon-ok")  # trailing marker: this line is deliberate
DASH_RE = re.compile(r"[—–]")  # em dash, en dash. Forbidden, no exceptions.
DASH_FIX = "forbidden dash: use a period, a comma, a colon, or parentheses"


def clean_term(cell):
    """-> (term, part_of_speech). `**Tap** *(v.)*` -> ("Tap", "v").

    Part of speech is part of a term's identity: **Tap** *(v.)* and **Tap**
    *(n.)* are two entries, not a duplicate.
    """
    t = cell.replace("**", "").replace("`", "").strip()
    m = POS_RE.search(t)
    pos = m.group(1).lower() if m else ""
    return POS_RE.sub("", t).replace("*", "").strip(), pos


def parse_aliases(cell):
    cell = NOTE_RE.sub("", cell)  # "dross (different, on cold metal)" -> "dross"
    out = []
    for a in re.split(r"[,;/]", cell):
        a = a.replace("**", "").replace("`", "").replace("*", "").strip().strip(".")
        if not a or a in {"-", "—", "–"} or a.lower() in {"none", "n/a"}:
            continue
        out.append(a)
    return out


def parse_lexicon(text, domain=None):
    entries, current = [], None
    for lineno, line in enumerate(text.splitlines(), 1):
        m = DOMAIN_RE.match(line)
        if m:
            current = m.group(1)
            continue
        s = line.strip()
        if not s.startswith("|") or SEP_RE.match(s):
            continue
        if domain and current and domain.lower() not in current.lower():
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells[0].lower().replace("*", "") in {"term", ""}:
            continue
        term, pos = clean_term(cells[0])
        if not term:
            continue
        entries.append(Entry(
            term=term,
            pos=pos,
            definition=cells[1].strip() if len(cells) > 1 else "",
            aliases=parse_aliases(cells[2]) if len(cells) > 2 else [],
            domain=current,
            line=lineno,
        ))
    return entries


def alias_map(entries):
    """alias (lowercased) -> (as-written alias, canonical term).

    Aliases that collide with a canonical term are dropped here. `--audit`
    reports them, and linting on them would be nonsense.
    """
    terms = {e.term.lower() for e in entries}
    out = {}
    for e in entries:
        for a in e.aliases:
            if a.lower() in terms:
                continue
            out.setdefault(a.lower(), (a, e.term))
    return out


def blank_code(text):
    """Blank out code fences and inline code, preserving line numbers."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"```.*?```", blank, text, flags=re.S)
    return re.sub(r"`[^`\n]*`", blank, text)


def lint_text(text, amap, include_code=False):
    if not include_code:
        text = blank_code(text)
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if SUPPRESS_RE.search(line):
            continue
        for alias, term in amap.values():
            # naive plural: batch -> batches, run -> runs. Skips -ing forms on purpose.
            plural = r"(?:e?s)?" if " " not in alias and alias[-1:].isalpha() else ""
            pat = r"(?<![\w-])" + re.escape(alias) + plural + r"(?![\w-])"
            for m in re.finditer(pat, line, re.I):
                hits.append((lineno, m.start() + 1, f"'{m.group(0)}' -> use \"{term}\""))
        for m in DASH_RE.finditer(line):
            hits.append((lineno, m.start() + 1, f"'{m.group(0)}' {DASH_FIX}"))
    hits.sort()
    return hits


def audit(entries):
    """Structural contradictions -> errors. STE definition style -> warnings."""
    errors, warnings = [], []
    if not entries:
        return ["no terms found. Is this a lexicon?"], []

    seen, alias_owner = {}, {}
    for e in entries:
        scope = (e.domain or "", e.term.lower(), e.pos)
        where = f"line {e.line}: **{e.term}**" + (f" *({e.pos}.)*" if e.pos else "")
        if scope in seen:
            errors.append(
                f"{where} is defined twice (also line {seen[scope]})"
                + ("" if e.pos else ". If these are a noun and a verb, mark them *(n.)* and *(v.)*"))
        seen[scope] = e.line

    terms = {(e.domain or "", e.term.lower()) for e in entries}
    for e in entries:
        where = f"line {e.line}: **{e.term}**"
        for a in e.aliases:
            key = (e.domain or "", a.lower())
            if key in terms:
                errors.append(
                    f"{where} lists '{a}' as an alias to avoid, but '{a}' is itself "
                    f"a defined term. Pick one")
            owner = alias_owner.get(key)
            if owner and owner != e.term:
                errors.append(
                    f"{where} and **{owner}** both claim '{a}' as an alias to avoid. "
                    f"It cannot map to two canonical terms")
            alias_owner.setdefault(key, e.term)

        d = e.definition
        if not d:
            errors.append(f"{where} has no definition")
            continue
        plain = d.replace("**", "").replace("`", "")
        words = len(re.findall(r"[A-Za-z0-9][\w'-]*", plain))
        if words > MAX_DEF_WORDS:
            warnings.append(f"{where} definition is {words} words (cap {MAX_DEF_WORDS})")
        if DASH_RE.search(d):
            errors.append(f"{where} definition uses an em or en dash. {DASH_FIX}")
        if ";" in plain:
            warnings.append(f"{where} definition uses a semicolon. Write two terms or one sentence")
        if SENTENCE_BREAK_RE.search(plain.rstrip(".")):
            warnings.append(f"{where} definition looks like more than one sentence")
        if re.search(r"(?<![\w-])" + re.escape(e.term) + r"(?![\w-])", plain, re.I):
            warnings.append(f"{where} definition uses the term itself. Circular")
    return errors, warnings


def read_lexicon(path):
    if not os.path.exists(path):
        sys.exit(f"lexicon-lint: no lexicon at {path} (use --lexicon PATH)")
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="*", help="files to lint ('-' for stdin)")
    p.add_argument("--lexicon", default="LEXICON.md", help="lexicon path (default: ./LEXICON.md)")
    p.add_argument("--domain", help="restrict to one `## Domain:` section of a global lexicon")
    p.add_argument("--audit", action="store_true", help="check the lexicon itself, not other files")
    p.add_argument("--code", action="store_true", help="lint inside code blocks too")
    p.add_argument("--strict", action="store_true", help="treat audit warnings as failures")
    p.add_argument("--selftest", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args(argv)

    if a.selftest:
        return selftest()

    entries = parse_lexicon(read_lexicon(a.lexicon), a.domain)
    if a.domain and not entries:
        sys.exit(f"lexicon-lint: no `## Domain:` section matching {a.domain!r} "
                 f"in {a.lexicon}. A silent pass would be worse than this error")

    if a.audit or not a.files:
        errors, warnings = audit(entries)
        for w in warnings:
            print(f"{a.lexicon}: warning: {w}")
        for e in errors:
            print(f"{a.lexicon}: error: {e}")
        n_terms, n_aliases = len(entries), sum(len(e.aliases) for e in entries)
        print(f"{a.lexicon}: {n_terms} terms, {n_aliases} aliases, "
              f"{len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors or (a.strict and warnings) else 0

    amap = alias_map(entries)
    total = 0
    for f in a.files:
        if f == "-":
            name, text = "<stdin>", sys.stdin.read()
        else:
            if os.path.exists(a.lexicon) and os.path.exists(f) \
                    and os.path.samefile(f, a.lexicon):
                continue  # the lexicon lists its own aliases by design
            name = f
            with open(f, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        for lineno, col, msg in lint_text(text, amap, a.code):
            print(f"{name}:{lineno}:{col}: {msg}")
            total += 1
    print(f"{total} violation{'' if total == 1 else 's'} "
          f"in {len(a.files)} file{'' if len(a.files) == 1 else 's'}")
    return 1 if total else 0


def selftest():
    lex = """
## Domain: Smelting

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Heat** | A single batch of molten metal from one furnace cycle. | run, batch, melt |
| **Tap** *(v.)* | To open a furnace and drain a **Heat**. | drain, pour |
| **Slag** | Non-metallic byproduct floating on a **Heat**. | dross (different, on cold metal) |

## Domain: Cooking

| Term | Definition | Aliases to avoid |
|------|------------|-------------------|
| **Heat** | The temperature setting of a burner. | - |
"""
    e = parse_lexicon(lex)
    assert [x.term for x in e] == ["Heat", "Tap", "Slag", "Heat"], [x.term for x in e]
    assert (e[1].term, e[1].pos) == ("Tap", "v"), (e[1].term, e[1].pos)
    assert e[2].aliases == ["dross"], e[2].aliases  # parenthetical note dropped
    assert e[3].aliases == [], e[3].aliases  # "-" is not an alias
    assert e[3].domain == "Cooking"

    scoped = parse_lexicon(lex, domain="cook")  # substring, case-insensitive
    assert [x.term for x in scoped] == ["Heat"], [x.term for x in scoped]
    assert parse_lexicon(lex, domain="nope") == []

    errors, _ = audit(e)
    assert not errors, errors  # same term in two domains is fine

    amap = alias_map(e)
    hits = lint_text("The batch tapped late; we drained two runs.\n`batch` in code.", amap)
    msgs = " ".join(h[2] for h in hits)
    assert "'batch'" in msgs and "'runs'" in msgs, msgs  # naive plural catches "runs"
    assert msgs.count("'batch'") == 1, "inline code must be skipped"
    assert not lint_text("melting the charge", amap), "-ing forms are not flagged"
    assert not lint_text("a batch of files  # lexicon-ok", amap), "suppression marker"

    dash = lint_text("one thing — then another, and 3–5 more", amap)
    assert len(dash) == 2, dash  # em dash and en dash are both forbidden
    assert all("forbidden dash" in h[2] for h in dash), dash
    assert not lint_text("a well-known --flag and a-b", amap), "ASCII hyphens are fine"
    assert audit(parse_lexicon("| **A** | An x — a y. | b |"))[0], "dash in definition is an error"

    dupe = parse_lexicon("| **A** | x. | b |\n| **A** | y. | c |")
    assert any("defined twice" in x for x in audit(dupe)[0])

    pos = parse_lexicon("| **A** *(n.)* | x. | b |\n| **A** *(v.)* | y. | c |")
    assert not audit(pos)[0], "noun and verb entries are not duplicates"

    clash = parse_lexicon("| **A** | x. | b |\n| **B** | y. | z |")
    assert any("is itself a defined term" in x for x in audit(clash)[0])

    two = parse_lexicon("| **A** | x. | z |\n| **B** | y. | z |")
    assert any("cannot map to two" in x for x in audit(two)[0])

    _, warns = audit(parse_lexicon(
        "| **A** | An A that is an A; also " + "word " * 30 + ". Second sentence here. | b |"))
    assert len(warns) == 4, warns  # too long, semicolon, two sentences, circular

    print("selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
