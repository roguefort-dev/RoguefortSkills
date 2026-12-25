# Cheapest form of shared values

Problem: Work out the cost of values, where the cost of one depends on the costs of others (a sum, or the cheaper one of two forms).

Search words: fixpoint, dynamic programming, relaxation, e-graph

## Versions

- **A**: all values are worked out in the order of their numbers, again and again until nothing changes
- **B** `stockfish-023`: a walk with a stack of its own finishes the needs of a value first, then the value; each value once
- **C** `esbuild-003` + `postgresql-004`: the same as a recursive function that marks finished values. Not if chains of needs can be long.
- **D** `ffmpeg-022`: a list of values to look at again: when a cost changes, all users of the value are put on it
- **E**: the open needs of each value are counted; values without any go first and count down those of their users

## Go straight to

- order: the numbers mostly follow the needs:
  - Compiled for plain x86-64: **B** (`stockfish-023`). Gain over A 1.59-8.8x, C 0.89-0.93x, D 1.37-2.0x, E 1.36-1.54x. Slower than C in "100 values, numbers nearly in order, per value" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`esbuild-003` + `postgresql-004`). Gain over A 1.76-9.0x, B 1.10-1.13x, D 1.59-2.1x, E 1.59-1.68x.
    - If chains of needs can be long: **B** (`stockfish-023`). Gain over A 1.55-8.2x, D 1.40-1.92x, E 1.40-1.53x.
- order: the numbers have nothing to do with the needs: **E**. Gain over A 2.3-25x, B 1.00-1.12x, C 0.90-1.09x, D 1.20-1.85x.
- order: one long chain, the last value has the lowest number: **E**. Gain over A 34-673x, B 1.08-1.15x, C 1.23-1.52x, D 1.51-1.57x.
- Anything else: **B** (`stockfish-023`), the best over all measured cases without special needs. Gain over A 1.55-615x.

## Notes

- See the path `answers-spread-until-nothing-changes` if an answer is only yes or no and one won neighbour is enough.
- See the path `facts-spread-over-a-flow-graph` if values depend on each other in loops and joining only goes towards "unknown".
- See the path `value-of-a-graph-with-shared-parts` if the values follow from the nodes below in a single step, and only one node is asked.
- B, C and E are right only if no value needs itself, directly or through others. A and D also find the lowest costs in a circle, as long as costs only add up.
- The recursive form (C) can run out of stack on a long chain.
- D and E need a list of the users of each value.
- A and D begin with the highest number as cost of every value: the addition must stop there and not wrap round.
