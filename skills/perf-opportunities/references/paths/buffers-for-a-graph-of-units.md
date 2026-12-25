# Buffers for a graph of units

Problem: Operations stand in a list in the order of work, each writes a result that later ones read; give each result a buffer.

Search words: liveness, register allocation, memory planning

## Versions

- **A**: a buffer of its own for each result
- **B**: for each input a scan of all later operations looks for another reader; without one its buffer is free again. Not if the list has more than a few hundred operations: the plan takes quadratic time.
- **C** `caffeine-014`: one pass from the end finds the last reader of each result; its buffer is free after that
- **D** `supercollider-068`: readers are counted first; when the count of a result falls to 0, its buffer goes on a stack and is the next one taken
- **E** `supercollider-068`: the same with a queue, the buffer that is free longest is taken

## Go straight to

- size: up to a thousand operations; use: time of a run: **A**. Gain over C 0.92-1.23x, D 0.92-1.21x, E 0.95-1.06x.
- size: 20,000 operations; use: time of a run: **C** (`caffeine-014`). Gain over A 1.05-2.3x, D 1.00-1.15x, E 1.04-1.29x.
- size: any; use: memory counts (fewest buffers): **D** (`supercollider-068`). Gain over A 4.4-20x, B 1.00x, C 1.00x, E 1.00x.
- Anything else: **C** (`caffeine-014`), the best over all measured cases without special needs. Gain over A 0.81-2.3x. Slower than A in "1000 operations: run, blocks of 64" (compiled with AVX-512).

## Notes

- The result may land in the buffer of an input that is read for the last time: if an operation cannot work in place, give the inputs back only after its result has a buffer.
- Results that are wanted at the end count as read once more.
