# Several running values behind a pointer

Problem: For each sample a short inner loop updates four running values in an array behind a pointer.

Search words: local variable, aliasing, accumulator

## Versions

- **A**: an inner loop with a count that comes from outside; each step reads and stores through the pointer
- **B**: the same loop, but the pointer is marked as the only one (restrict in C, &mut in Rust). Not if someone else can read or change the values while the loop runs, or if they can overlap the samples.
- **C** `mesen2-008`: the four updates are written out one below the other, still through the pointer. Not if the number of values is not known when the program is compiled.
- **D** `mesen2-008` + `mimalloc-024`: the same, and the values and factors are single variables that are stored once behind the loop. Not if the number of values is not known when the program is compiled. Not if someone else can read or change the values while the loop runs, or if they can overlap the samples.

## Go straight to

- size: about sixteen samples for each call: **D** (`mesen2-008` + `mimalloc-024`). Gain over A 4.2-5.5x, B 3.7-14x, C 2.0-2.6x.
  - If the number of values is not known when the program is compiled:
    - Compiled for plain x86-64: **B**. Gain over A 1.15x.
      - If someone else can read or change the values while the loop runs, or if they can overlap the samples: **A**.
    - Compiled with AVX-512 allowed: **A**. Gain over B 2.5x.
- size: a thousand samples or more for each call: **C** (`mesen2-008`). Gain over A 2.5x, B 2.5-4.7x, D 0.97-1.00x.
  - If the number of values is not known when the program is compiled: **A**. Gain over B 1.00-1.87x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `running-state-behind-a-pointer` if the values are members of a structure.
- B can be slower than A, probably because the compiler makes wide code for a loop that runs only four times.
- If the count varies but is mostly four, test for four before the outer loop and keep A for the rest.
