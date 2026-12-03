# Writing ast-grep rules for the scanner pilot

An offline scanner shortlists code where a performance technique still applies. For families with a recognizable syntactic before-shape, a syntax-tree rule is the cheapest and most exact candidate generator. Your job is to write those rules and measure them.

## Inputs

- Family specifications: `<repo root>\.cache\work\pilot\catalog.md`. Write rules only for the families whose `shape` is `syntactic` in `<repo root>\.cache\work\pilot\families.json`.
- Audited C/C++ snippets: `<repo root>\.cache\work\pilot\rules-dev\<family>\<label>\*.c|.cpp`. `applies` snippets show the slow shape (the rule should match), `already` snippets show it resolved (the rule should not match), `no` snippets are look-alikes where the change does not apply (the rule should ideally not match). Snippets are excerpts and may not be complete translation units; ast-grep tolerates that.
- A real Rust/TypeScript code base for checking how noisy a rule is: `C:\Users\kato\Documents\projects\Wavetable` (read-only; use `native/` for Rust and `src/` for TypeScript).
- ast-grep: `<repo root>\.cache\venv\Scripts\ast-grep.exe` (version 0.51). Pattern syntax: metavariables `$X` match one node, `$$$` match a list; a rule file can combine `pattern`, `kind`, `inside`, `has`, `not`, `all`, `any`, `constraints`. Test a rule with `ast-grep scan --rule <file.yml> <path>` or a quick pattern with `ast-grep run --lang rust --pattern '...' <path>`.

Do not read or scan anything under `<repo root>\.cache\repos\spectral-studio`. That project is held out for evaluation.

## What to write

For each syntactic family, write rules for **C** (checked against the audited snippets), **Rust** and, where the family's `typescript` field is not null, **TypeScript**. A family may need several rules per language (one file per rule). Aim for rules a reviewer would want to see: they should catch the before-shape, not every loop. Bind repeated parts with the same metavariable (for an element-copy loop, `$DST[$I] = $SRC[$I]` with the loop's index `$I`) so renamed variables still match and unrelated code does not.

When a family's evidence is too semantic to express as a rule in a language, say so in the coverage file instead of writing a rule that fires everywhere.

Save each rule as `<repo root>\.cache\work\pilot\rules\<family>--<lang>--<n>.yml` with fields `id` (same as the file stem), `language` (`c`, `cpp`, `rust` or `typescript`), `rule`, and `message` (one sentence naming the family). Use `language: cpp` for rules meant to work on both C and C++ snippets only if the C parser cannot handle them.

## Measure and report

Write `<repo root>\.cache\work\pilot\rules\coverage.tsv` with the Write tool, one line per family and language, tab-separated, with this header:

```
family	language	rules	applies_matched	applies_total	already_matched	already_total	no_matched	no_total	wavetable_hits	note
```

- The `applies`/`already`/`no` columns count snippet files matched by at least one of the family's rules (C rules only; leave Rust/TypeScript rows at `-` for these columns).
- `wavetable_hits` is the number of distinct matches in Wavetable (`native/` for Rust, `src/` for TypeScript); `-` for C.
- `note`: what the rules cover, and what they deliberately miss.

Reply with only the coverage table.
