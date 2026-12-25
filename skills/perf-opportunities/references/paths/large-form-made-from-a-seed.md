# Large form made from a seed

Problem: Use a key that is stored as a short seed but is needed in a large expanded form.

Search words: key expansion, matrix, key schedule

## Versions

- **A**: the whole form is expanded into a buffer at each use
- **B**: one part after the other is expanded and used at once; the whole is never stored
- **C** `xxhash-004`: expanded once when the key is loaded, and kept. Takes more memory.
- **D** `eigen-030`: expanded part by part at the first use, stored at the second. Takes more memory.
- **E** `boringssl-080`: expanded once and kept with packed numbers, which are unpacked at each use. Takes more memory.

## Go straight to

- use: a key is used once: **A**. Gain over B 0.90-1.00x, C 0.91-1.01x, D 0.89-1.00x, E 1.45-3.6x. Slower than B in "cheap generator, a key used 1 times, for each use" (compiled with AVX-512), D in "cheap generator, a key used 1 times, for each use" (compiled with AVX-512).
- use: a key is used twice or more: **C** (`xxhash-004`). Gain over A 1.38-9.4x, B 1.24-9.3x, D 1.00-1.85x, E 1.45-3.3x.
  - If memory is tight: **A**. Gain over B 0.90-1.00x.
- use: many keys are expanded before their first use: **C** (`xxhash-004`). Gain over A 1.51-8.3x, B 1.32-8.3x, E 1.45-1.95x.
  - If memory is tight: **A**. Gain over B 0.88-0.99x. Slower than B in "cheap generator, 1,500 keys expanded before, for each use" (compiled with AVX-512).
- use: the memory for a key counts (fewest bytes): **A**. Gain over C 960x, E 690x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The expanded form of a secret key is a secret too and must be cleared with it.
