# Clamps from many helpers

Problem: Remove clamps and absolute values that change nothing from an expression that was put together from small helpers.

Search words: range analysis, peephole

## Versions

- **A**: nothing is removed
- **B**: two neighbouring operations of the same kind with constants are joined
- **C** `mesa-076`: the limits go down from the root; an operand outside of them goes
- **D** `luajit-077`: the range of each value comes up from the inputs; an operation that changes nothing in this range goes
- **E** `luajit-077`: only the sign comes up: absolute values and "at least 0" go if the value cannot be negative
- **F** `mesa-076` + `luajit-077`: limits down and ranges up in one pass

## Go straight to

- shape: clamps to usual limits (0 to 255 and the like); use: run the expression: **D** (`luajit-077`). Gain over A 2.2-2.3x, B 2.1x, C 1.68-1.71x, E 1.56-1.57x, F 0.91x.
- shape: clamps to any limits; use: run the expression: **F** (`mesa-076` + `luajit-077`). Gain over A 17-19x, B 16-17x, C 5.8-6.4x, D 1.11-1.16x, E 14-15x.
- use: the pass itself must be quick: **C** (`mesa-076`). Gain over A 1.13-3.7x, B 1.15-3.7x, D 1.12-3.4x, E 1.08-3.6x, F 1.03-1.22x.
- Anything else: **F** (`mesa-076` + `luajit-077`), the best over all measured cases without special needs. Gain over A 0.94-19x.

## Notes

- This was measured with whole numbers. With real numbers an input that is not a number passes a clamp in another way than its bare operand.
- The ranges of the inputs must hold for every input, and sums and squares must not overflow.
- The expression was run by a simple evaluator of trees, so each operation that goes counts. In compiled code a clamp costs less.
- C and F: the limits from above belong to one use of a value. A value that is used in several places needs a copy of its own, or the limits of all its uses together.
