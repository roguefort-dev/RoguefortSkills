# Fixed set of numbers asked often

Problem: Look up the value of a 32-bit number in a set that never changes.

Search words: perfect hash, frozen, phf

## Versions

- **A**: the hash map of the library with a cheap hash
- **B**: open addressing in one array, half full, with a multiplicative hash
- **C** `highway-007`: each bucket of about two keys has a seed of one byte that sends its keys to free slots; one seed, one slot, one comparison
- **D**: halving in a sorted list
- **E** `haproxy-009`: one hash without any collision into a small table (256 places for 32 keys), its factor found by trying
- **F** `haproxy-009`: the same table, but whether the number is there goes into the answer as a mask, without a branch

## Go straight to

- size: 32 numbers; hits: all present: **F** (`haproxy-009`). Gain over A 1.72x, B 2.5-2.6x, C 1.20-2.5x, D 2.9-3.0x, E 1.00-1.01x.
- size: 32 numbers; hits: half absent:
  - Compiled for plain x86-64: **C** (`highway-007`). Gain over A 2.7x, B 2.8x, D 3.7x, E 1.71x, F 1.75x.
  - Compiled with AVX-512 allowed: **F** (`haproxy-009`). Gain over A 7.3x, B 6.8x, C 1.20x, D 8.9x, E 4.3x.
- size: 1,000 to 100,000 numbers; hits: all present:
  - Compiled for plain x86-64: **A**. Gain over B 1.39-2.6x, C 0.96-1.44x, D 4.0-6.4x.
  - Compiled with AVX-512 allowed: **C** (`highway-007`). Gain over A 1.45-1.85x, B 2.8-3.9x, D 5.6-13x.
- size: 1,000 to 100,000 numbers; hits: half absent: **C** (`highway-007`). Gain over A 2.7-6.1x, B 3.3-7.4x, D 6.3-20x.
- size: 4 million numbers; hits: all present:
  - Compiled for plain x86-64: **B**. Gain over A 1.72x, C 1.19x, D 16x.
  - Compiled with AVX-512 allowed: **C** (`highway-007`). Gain over A 2.5x, B 1.70x, D 32x.
- size: 4 million numbers; hits: half absent: **C** (`highway-007`). Gain over A 1.21-2.3x, B 1.98-4.3x, D 14-32x.
- use: the set is made anew again and again: **B**. Gain over A 1.22-3.6x, C 11-18x.
- use: memory (fewest bytes per number): **C** (`highway-007`). Gain over A 1.33-2.1x, B 1.60-3.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `fixed-set-of-texts-asked-often` if the keys are texts.
- See the path `values-of-known-keys-without-the-keys` if only keys of the set are asked for and the values are small.
- C, E and F must be made anew when a key is added. Each found place still has to be compared with the key.
- E and F were only tried with 32 keys: a factor without any collision gets hard to find for larger sets.
- The questions were asked in a plain loop. The card of C also describes hand-written vectors for many questions at once; that was not measured.
- With half of the numbers absent the mask of F brought nothing over E in the build for plain x86-64. Look at the machine code to see whether a branch is left.
