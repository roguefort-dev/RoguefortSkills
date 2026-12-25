# Users of each value that change

Problem: Keep for each value the list of its uses while operands are replaced one by one, and visit all uses of a value now and then.

Search words: use list, def-use, intrusive, ssa, linked list

## Versions

- **A**: a list for each value; a use is searched in it, removed, and the rest moves down
- **B**: the same, but the last entry fills the gap
- **C**: one ordered set of pairs of value and use
- **D** `harfbuzz-131`: a hash map for each value
- **E** `envoy-044`: links to the next and the previous use of the same value stand with each operand
- **F**: a list for each value, and each operand knows its place in it; the last entry fills the gap

## Go straight to

- size: any: **E** (`envoy-044`). Gain over A 1.89-114x, B 1.47-99x, C 11-41x, D 1.52-12x, F 0.93-3.8x.

## Notes

- A visitor that replaces the operand it stands on must read the next one before in E. In B and F it must walk from the end of the list, because the last entry moves into the gap.
- E follows links through memory on each visit. If long lists are visited much more often than changed, measure F too.
- The maps of D use a cheap hash for numbers. With the hash of a standard library, made against attacks, most of the time of D is the hash.
- Not exactly the same result: within the order in which the uses are visited.
