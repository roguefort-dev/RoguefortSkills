# Nested unions made into one

Problem: Turn unions that stand inside unions into one node with all inputs in order.

## Versions

- **A**: from the bottom up: each union joins the lists of its inputs into a new list and works out its own columns
- **B** `re2-067`: one walk with a stack of open nodes collects all inputs; one node is built at the end
- **C** `postgresql-004`: only the topmost union builds a node; the ones below add their inputs to its list

## Go straight to

- size: any; shape: chains and balanced trees: **C** (`postgresql-004`). Gain over A 5.3-98x, B 0.91-2.2x.

## Notes

- C calls itself for each level: very deep trees need the stack of B.
