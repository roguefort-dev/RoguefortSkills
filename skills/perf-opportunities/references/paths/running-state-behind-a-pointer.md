# Running state behind a pointer

Problem: A loop adds samples to a few running values (sum, weight, largest) that lie in a structure behind a pointer.

Search words: aliasing, accumulator, local variable, reduction

## Versions

- **A**: each step reads the values through the pointer and stores them again
- **B**: each access really goes to memory: volatile, or code that was compiled without optimisation
- **C** `ppsspp-127`: the values are kept in variables, but each step still stores them. Not if someone else can read or change the state while the loop runs, or if it can overlap the samples.
- **D** `dolphin-163` + `duckdb-103`: the values are copied into variables before the loop and stored once behind it. Not if someone else can read or change the state while the loop runs, or if it can overlap the samples.
- **E** `mimalloc-024`: no structure at all: single variables that start from zero, only for the values that are used, and the result is returned. Not if the state must live on behind the loop, or if it starts with values from before. Not if someone else can read or change the state while the loop runs, or if it can overlap the samples.
- **F**: the plain loop, but the pointer is marked as the only one (restrict in C, &mut in Rust), so that the compiler can do the rest. Not if someone else can read or change the state while the loop runs, or if it can overlap the samples.

## Go straight to

- size: about sixteen samples for each state: **E** (`mimalloc-024`). Gain over A 2.2x, B 3.5x, C 1.39-1.40x, D 1.08-1.13x, F 1.71-1.76x.
  - If the state must live on behind the loop, or if it starts with values from before: **D** (`dolphin-163` + `duckdb-103`). Gain over A 1.99-2.0x, B 3.1-3.2x, C 1.24-1.28x, F 1.57-1.58x.
    - If someone else can read or change the state while the loop runs, or if it can overlap the samples: **A**. Gain over B 1.56-1.57x.
- size: a thousand samples or more for each state: **C** (`ppsspp-127`). Gain over A 1.06-1.18x, B 4.0-4.1x, D 0.99-1.00x, E 0.99-1.00x, F 1.00-1.08x.
  - If someone else can read or change the state while the loop runs, or if it can overlap the samples: **A**. Gain over B 3.4-3.8x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `several-running-values-behind-a-pointer` if the values stand in an array with a loop over it.
- With many samples the additions, each of which waits for the one before, take most of the time in all versions but B.
- C stores after each step, so others can follow the values, but it does not see a change by others.
