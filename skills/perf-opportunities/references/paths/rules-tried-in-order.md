# Rules tried in order

Problem: At each place of a list of ids try the rules for this id in order; a rule wants one to three certain ids to follow, and the first rule that fits wins.

Search words: opentype, ligature, font, first glyph

## Versions

- **A**: every rule is tested in full, and each test looks for the next id that counts
- **B** `harfbuzz-005`: the same, but if the first wanted id of a rule fails, the rules behind it with the same first id are stepped over
- **C** `harfbuzz-004`: the next id that counts is found once and compared with the first wanted id of each rule in the loop
- **D** `harfbuzz-004`: the next two ids are found once and compared in the loop
- **E** `harfbuzz-004` + `harfbuzz-005`: as C, and rules with the same first id are stepped over one by one
- **F** `harfbuzz-004` + `harfbuzz-005`: as D, and rules with the same first id are stepped over one by one
- **G** `harfbuzz-004` + `clickhouse-011`: as C, but the end of each run of rules with the same first id is stored, so a failed run is left in one step. Not if the rules come in a form that has no room for the end of each run.
- **H** `harfbuzz-004` + `clickhouse-011`: the same with the next two ids. Not if the rules come in a form that has no room for the end of each run.
- **I** `harfbuzz-003`: each list of rules has a word with a bit for each first wanted id (its low six bits); the next id that counts is found once, and if its bit is not set, no rule is looked at; else every rule is tested in full as in A
- **J** `harfbuzz-004` + `harfbuzz-003`: the same word, then as D
- **K** `harfbuzz-004` + `harfbuzz-005` + `harfbuzz-003`: the same word, then as F

## Go straight to

- size: two rules for an id; hits: the next id seldom begins a rule: **I** (`harfbuzz-003`). Gain over A 1.61-2.5x, B 1.70-2.8x, C 1.06-1.16x, D 1.18-1.44x, E 1.08-1.25x, F 1.18-1.47x, G 0.98-1.06x, H 1.21-1.51x, J 0.93-1.05x, K 0.93-1.03x.
- size: two rules for an id; hits: most ids begin a rule: **C** (`harfbuzz-004`). Gain over A 1.12-1.15x, B 1.18-1.23x, D 1.01-1.05x, E 1.00-1.04x, F 1.02-1.08x, G 1.02-1.03x, H 1.06-1.11x, I 1.05-1.06x, J 1.00-1.08x, K 1.03-1.07x.
- size: 20 rules in runs with the same first id; hits: the next id seldom begins a rule: **J** (`harfbuzz-004` + `harfbuzz-003`). Gain over A 6.6-12x, B 2.9-5.2x, C 1.62-2.7x, D 1.55-2.8x, E 1.75-2.7x, F 1.70-2.5x, G 1.11-1.69x, H 1.20-1.73x, I 1.54-2.2x, K 0.98-1.03x.
- size: 20 rules in runs with the same first id; hits: most ids begin a rule: **D** (`harfbuzz-004`). Gain over A 2.3-3.0x, B 1.42-1.73x, C 1.10-1.20x, E 1.12-1.34x, F 0.99-1.12x, G 1.02-1.18x, H 0.92-1.03x, I 1.76-2.2x, J 0.93-1.07x, K 0.97-1.11x.
- size: 20 rules, each with another first id; hits: the next id seldom begins a rule: **J** (`harfbuzz-004` + `harfbuzz-003`). Gain over A 4.7-7.3x, B 5.7-9.3x, C 1.08-1.54x, D 1.12-1.65x, E 1.98-3.0x, F 1.75-3.1x, G 2.3-3.9x, H 2.4-3.7x, I 2.1-2.9x, K 1.13-1.48x.
- size: 20 rules, each with another first id; hits: most ids begin a rule: **C** (`harfbuzz-004`). Gain over A 2.4-3.0x, B 2.8-3.5x, D 1.00-1.06x, E 1.27-1.57x, F 1.22-1.60x, G 1.58-1.90x, H 1.61-1.98x, I 1.98-2.4x, J 0.98-1.06x, K 1.20-1.29x.
- size: 200 rules in runs with the same first id; hits: the next id seldom begins a rule: **J** (`harfbuzz-004` + `harfbuzz-003`). Gain over A 21-26x, B 4.7-5.6x, C 3.5-4.5x, D 3.4-4.5x, E 3.7-4.1x, F 3.6-4.0x, G 0.87-1.03x, H 0.87-0.98x, I 4.3-5.0x, K 0.84-1.06x. Slower than G in "200 rules in runs of 20, 5%, a third do not count, ns per id" (compiled with AVX-512), H in "200 rules in runs of 20, 5%, a third do not count, ns per id" (compiled for plain x86-64), K in "200 rules in runs of 20, 5% begin a rule, ns per id" (compiled for plain x86-64).
- size: 200 rules in runs with the same first id; hits: most ids begin a rule: **H** (`harfbuzz-004` + `clickhouse-011`). Gain over A 9.0-11x, B 2.6-3.2x, C 2.0-2.7x, D 1.63-2.2x, E 2.2-2.8x, F 1.73-2.3x, G 1.37-1.52x, I 6.0-7.3x, J 1.38-1.57x, K 1.49-1.68x.
  - If the rules come in a form that has no room for the end of each run: **J** (`harfbuzz-004` + `harfbuzz-003`). Gain over A 6.4-6.9x, B 1.86-2.1x, C 1.48-1.71x, D 1.15-1.37x, E 1.56-1.83x, F 1.23-1.51x, I 4.3-4.7x, K 1.06-1.08x.
- Anything else: **J** (`harfbuzz-004` + `harfbuzz-003`), the best over all measured cases without special needs. Gain over A 1.04-26x.

## Notes

- See the path `rules-that-ask-for-sets-of-ids` if a rule names a set and not one id.
- See the path `rules-for-a-tree-node` if the rules look at a tree.
- See the path `value-for-two-adjacent-ids` if the pair leads to one value.
- If a rule may count an id that others step over, the next id must not be found once for all rules.
- With two rules the versions with a target differ by little.
- The words and the ends of the runs were made before the clock started.
