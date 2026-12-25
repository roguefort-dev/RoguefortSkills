# Rules that ask for sets of ids

Problem: Try rules in order, where the first id that a rule wants is given as a set of ranges, so that each test is a search.

Search words: opentype, ligature, coverage, first key, shaping

## Versions

- **A** `harfbuzz-004`: the set of each rule is searched
- **B** `harfbuzz-005`: if the id is not in the set, the rules behind it with the same set are stepped over one by one
- **C** `clickhouse-011`: the same, but the end of each run of rules with the same set is stored. Not if the rules come in a form that has no room for the end of each run.
- **D**: the number of the last set and its answer are kept, and a rule with the same set uses them

## Go straight to

- order: runs of rules with the same set; hits: few sets hold the id: **C** (`clickhouse-011`). Gain over A 1.69-6.5x, B 0.98-1.68x, D 1.01-2.0x.
  - If the rules come in a form that has no room for the end of each run: **B** (`harfbuzz-005`). Gain over A 1.70-3.9x, D 1.02-1.20x.
- order: runs of rules with the same set; hits: half of the sets hold the id: **D**. Gain over A 1.45-2.6x, B 1.13-1.47x, C 1.16-1.38x.
- order: each rule has another set than the one before: **A** (`harfbuzz-004`). Gain over B 1.03-2.4x, C 1.08-2.6x, D 1.04-1.07x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.93-3.3x.

## Notes

- See the path `rules-tried-in-order` if a rule names one id.
- B and C search again for the next rule of a run after a hit whose other tests failed; D does not.
