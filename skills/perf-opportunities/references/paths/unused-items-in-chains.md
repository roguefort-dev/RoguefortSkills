# Unused items in chains

Problem: Remove the unused variables of a program, where one that goes may leave others unused.

Search words: dead code, worklist, use count, fixpoint, cascade

## Versions

- **A**: all variables are passed over again and again until a pass removes nothing
- **B**: the same, from the last variable to the first
- **C** `ffmpeg-022`: a list of the unused ones; whoever becomes unused is added, and the newest is taken first
- **D** `sqlite-009`: the same list, the oldest is taken first
- **E**: one pass over the variables; an unused one is removed at once, and so is everything that this leaves unused, before the pass goes on
- **F** `ispc-033`: what is used from outside is marked, then everything that these need; what has no mark goes. Not if it is not known which variables are used from outside.

## Go straight to

- shape: hardly any chains; size: 100 to 10,000 variables; hits: up to a fifth of the variables is unused: **E**. Gain over A 1.16-11x, B 1.40-12x, C 0.67-1.41x, D 0.76-1.55x, F 2.1-28x. Slower than C in "100 variables, declared after use, 30% unused" (compiled for plain x86-64), D in "100 variables, declared after use, 30% unused" (compiled for plain x86-64).
- shape: hardly any chains; size: 500,000 variables; hits: up to a fifth of the variables is unused: **D** (`sqlite-009`). Gain over A 1.11-10x, B 1.29-10x, C 1.00-1.27x, E 0.88-1.62x, F 2.9-41x. Slower than E in "500000 variables, declared before use, 1% unused" (compiled with AVX-512).
- shape: long chains, about half of the variables unused; order: uses stand on the same side of what they use, or only 100 variables: **F** (`ispc-033`). Gain over A 1.25-446x, B 1.61-301x, C 1.40-2.3x, D 1.33-3.4x, E 1.30-1.65x.
  - If it is not known which variables are used from outside: **E**. Gain over A 0.93-283x, B 1.08-187x, C 0.88-1.40x, D 0.99-2.0x. Slower than C in "500000 variables, declared before use, long chains" (compiled for plain x86-64).
- shape: long chains, about half of the variables unused; order: any; size: 10,000 variables or more: **D** (`sqlite-009`). Gain over A 75-93x, B 72-85x, C 1.74-2.0x, E 1.80-2.4x, F 1.05-1.42x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.83-283x. Slower than A in "500000 variables, declared after use, 30% unused" (compiled for plain x86-64).

## Notes

- See the path `everything-reached-from-a-few-nodes` for the marking itself on large graphs.
- See the path `steps-over-parts-nobody-needs` if the question is when to remove them.
- See the path `passes-repeated-until-nothing-changes` if several different passes depend on each other.
- Variables that need each other in a ring stay with A to E, because their counters never reach zero. F removes them, too.
- A to E need the number of uses of each variable. The time includes the copy of these counters. F needs none.
- In a single pass A finds everything if each variable stands before those that it needs, and B if it stands behind them. In the other direction or in any order the number of passes grows with the length of the chains.
- One list for each round instead of one for all (`ffmpeg-022`) gave no gain over D that both builds show.
