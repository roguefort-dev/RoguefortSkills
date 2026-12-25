# Fixed table with a default

Problem: Pick an entry of a fixed table by a key; unknown keys get a default.

Search words: jump table, bounds check, clamp

## Versions

- **A**: the key is compared with the table length first, with a branch to the default
- **B** `wasmtime-034`: the default is the last entry; the smaller of the key and the last position is used
- **C** `duckstation-160`: a table with an entry for each of the 256 keys, no test. Not if a key can have more than 256 values.

## Go straight to

- use: entries are numbers and all keys are known ahead: **B** (`wasmtime-034`). Gain over A 1.00-4.4x, C 0.99-1.00x.
- use: entries are numbers and each key depends on the last answer; hits: nearly all keys known, or nearly all unknown: **A**. Gain over B 1.26-4.5x, C 0.98-3.5x.
- use: entries are functions that are called: **A**. Gain over B 0.63-1.14x, C 0.62-1.03x. Slower than B in "functions, keys of 32 bits, all unknown, per call" (compiled with AVX-512), C in "functions, keys of 8 bits, all unknown, per call" (compiled for plain x86-64).
- use: entries are numbers and each key depends on the last answer; hits: about a third unknown, in no order; size: keys of one byte: **C** (`duckstation-160`). Gain over A 1.17-1.18x, B 1.29x.
  - If a key can have more than 256 values: **A**. Gain over B 1.09x.
- use: entries are numbers and each key depends on the last answer; hits: about a third unknown, in no order; size: larger keys: **A**. Gain over B 1.07-1.09x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- B needs a key without a sign: a negative number must become a large one.
