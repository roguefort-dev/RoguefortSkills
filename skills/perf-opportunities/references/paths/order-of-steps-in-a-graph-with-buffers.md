# Order of steps in a graph with buffers

Problem: Run a graph of processing steps, each of which reads the output of one or two others and writes a buffer.

Search words: depth-first, reference count, buffer reuse, topological sort

## Versions

- **A**: the steps run level by level, and each has a buffer of its own
- **B** `kfr-015`: each step runs right after its inputs (depth first), and each has a buffer of its own
- **C** `supercollider-068`: level by level; a buffer whose last reader has run is given to the next step, the last one freed first. Not if a step writes an output before it has read all inputs at that place.
- **D** `kfr-015` + `supercollider-068`: depth first, and buffers are used again in the same way. Not if a step writes an output before it has read all inputs at that place.

## Go straight to

- use: the number of buffers counts (fewest buffers): **D** (`kfr-015` + `supercollider-068`). Gain over A 5.4-1536x, B 5.4-1536x, C 1.02-171x.
  - If a step writes an output before it has read all inputs at that place: **A**. Gain over B 1.00x.
- use: time counts; size: blocks of about 64 samples:
  - Compiled for plain x86-64: **A**. Gain over B 0.95-1.01x, C 0.92-1.01x, D 0.92-1.00x.
  - Compiled with AVX-512 allowed: **C** (`supercollider-068`). Gain over A 0.95-1.35x, B 1.04-1.28x, D 1.04-1.27x.
    - If a step writes an output before it has read all inputs at that place: **A**. Gain over B 0.86-1.11x. Slower than B in "512 chains of 8, blocks of 64" (compiled with AVX-512).
- use: time counts; size: blocks of 512 samples or more:
  - Compiled for plain x86-64: **C** (`supercollider-068`). Gain over A 1.01-1.40x, B 1.00-1.30x, D 0.95-1.01x.
    - If a step writes an output before it has read all inputs at that place: **A**. Gain over B 0.92-1.06x.
  - Compiled with AVX-512 allowed: **D** (`kfr-015` + `supercollider-068`). Gain over A 1.34-2.5x, B 1.12-2.3x, C 1.00-1.23x.
    - If a step writes an output before it has read all inputs at that place: **B** (`kfr-015`). Gain over A 1.01-1.63x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Order and buffers are worked out once for each graph, not for each run.
- If a step cannot work in place, C and D are still possible: give its input buffers back only after its output has got one. That takes a little more memory.
- Each step was a single multiplication and addition for each sample, on one thread. With heavier steps the order and the buffers matter less for the time.
