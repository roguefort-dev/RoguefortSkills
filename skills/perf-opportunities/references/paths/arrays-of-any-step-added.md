# Arrays of any step added

Problem: Add two arrays into a third one, where each array has its own step between items (1, 2, -1, 0 for one repeated value, or any other).

Search words: axpy, broadcast, contiguous

## Versions

- **A**: one loop in which all three steps are variables
- **B** `highway-063`: the steps are tested once; there are loops of their own for steps that are all 1 and for one repeated value
- **C** `highway-063`: the same, with more loops for steps 2 and -1
- **D** `fftw-027`: blocks of 256 items are first copied together, then added
- **E**: a general iterator is made on the heap for every call and asked through a pointer
- **F** `pebble-024`: a test for the plain case stands before the general iterator

## Go straight to

- shape: all arrays contiguous, one repeated value, or output in the place of an input: **B** (`highway-063`). Gain over A 0.83-5.3x, C 0.99-1.20x, D 1.00-6.7x, E 0.97-21x, F 0.86-1.13x. Slower than A in "10 items, in place" (compiled for plain x86-64), F in "4000000 items, second is one value" (compiled for plain x86-64).
- shape: one input has step 2, or both run backwards: **C** (`highway-063`). Gain over A 0.95-3.0x, B 0.96-3.0x, D 1.01-6.6x, E 1.27-19x, F 1.28-19x.
- shape: other steps, or a step in the output; size: up to some thousand items: **A**. Gain over B 0.96-1.05x, C 0.97-1.09x, D 0.98-4.9x, E 1.06-18x, F 1.07-18x.
- shape: other steps, or a step in the output; size: millions of items: **D** (`fftw-027`). Gain over A 1.14-1.33x, B 1.14-1.33x, C 1.14-1.33x, E 1.14-1.34x, F 1.14-1.34x.
- Anything else: **C** (`highway-063`), the best over all measured cases without special needs. Gain over A 0.83-4.9x. Slower than A in "10 items, in place" (compiled for plain x86-64).

## Notes

- The arrays may be the same one or separate ones. If they overlap in part, or the repeated value lies in the output, B to F can give other results than A.
