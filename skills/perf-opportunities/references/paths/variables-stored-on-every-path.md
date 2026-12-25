# Variables stored on every path

Problem: Find the reads of a variable that are certain to come after a store, on every path that leads to them.

Search words: definite assignment, dataflow, dominator, ssa

## Versions

- **A**: one walk over the graph for each variable
- **B** `curl-015`: one pass with a long set of bits for each block, one bit for each variable
- **C** `cpython-001` + `curl-015`: one pass for each group of 64 variables; the state of a group is one word
- **D** `cpython-001`: one pass for the first 64 variables; the others are followed only inside their block. Not if with more than 64 variables every read that can be proved must be proved.

## Go straight to

- size: about 10 variables, 12 blocks: **A**. Gain over B 1.51-1.66x, C 1.34-1.43x, D 1.34-1.44x.
- size: about 50 variables, 150 blocks: **C** (`cpython-001` + `curl-015`). Gain over A 1.76-1.94x, B 1.29-1.35x, D 0.97-1.00x.
- size: hundreds of variables or more, 1,500 blocks or more: **D** (`cpython-001`). Gain over A 6.9-71x, B 7.8-59x, C 4.7-35x.
  - If with more than 64 variables every read that can be proved must be proved: **C** (`cpython-001` + `curl-015`). Gain over A 1.37-2.0x, B 1.34-1.69x.
- Anything else: **C** (`cpython-001` + `curl-015`), the best over all measured cases without special needs. Gain over A 0.70-2.0x. Slower than A in "12 blocks, 10 variables" (compiled for plain x86-64).

## Notes

- See the path `values-alive-at-each-block` if the question is which values are still needed later.
- See the path `facts-spread-over-a-flow-graph` if another kind of fact is spread along the flow.
- With 300 variables the short form proved about three quarters of all reads, with 2,000 about six in ten. Up to 64 variables both forms with one word are the same.
- Not exactly the same result: within the number of reads that are proved: the version that follows only 64 variables proves fewer, the others the same.
