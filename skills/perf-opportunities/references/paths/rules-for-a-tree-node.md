# Rules for a tree node

Problem: For each node of a tree find the first rule of a list that fits its operation, size, children and constant.

Search words: pattern matching, peephole, optimizer

## Versions

- **A**: one rule after the other is tested in full
- **B** `nats-002`: a list of rules for each operation; the rules for every operation are tried apart, and the earlier one wins
- **C** `wasmtime-040`: the rules are copied into groups by operation and size, in their old order; a group is tried without these two tests
- **D** `re2-025`: three bit masks (operation, size, left child) are joined with AND, 64 rules at a time; only rules whose bit is left are tested
- **E** `wasmtime-040`: groups by operation, size and left child; equal groups are stored once. Takes more memory.
- **F** `envoy-005`: operation, size, children and the class of the constant make one number, and a hash table keeps the answer for each number that came before. Not if most combinations are new, or if strangers choose them and make the table grow. Takes more memory.

## Go straight to

- size: about a dozen rules: **E** (`wasmtime-040`). Gain over A 3.1-3.4x, B 2.4-2.7x, C 1.67-1.74x, D 1.21-1.24x, F 1.40-1.62x.
  - If memory is tight: **D** (`re2-025`). Gain over A 2.5-2.8x, B 1.97-2.2x, C 1.37-1.43x.
- size: a hundred rules or more: **F** (`envoy-005`). Gain over A 19-197x, B 4.6-46x, C 2.9-18x, D 2.9-14x, E 2.3-6.6x.
  - If most combinations are new, or if strangers choose them and make the table grow: **E** (`wasmtime-040`). Gain over A 7.9-31x, B 2.0-6.9x, C 1.26-2.9x, D 1.22-2.2x.
    - If memory is tight: **D** (`re2-025`). Gain over A 6.2-15x, B 1.61-3.2x, C 0.94-1.44x.
- Anything else: **D** (`re2-025`), the best over all measured cases without special needs. Gain over A 2.5-15x.

## Notes

- See the path `rules-for-trees-of-several-levels` if a rule also looks at the children of the children.
- See the path `rules-over-all-nodes` if all rules that fit are run and not only the first.
- See the path `rules-tried-in-order` if the rules want the items that follow in a list.
- The tables have to be made again when a rule changes. That was not timed.
- F can keep only what the rules ask for: here the constant counts as "below which limit" and not by its value.
