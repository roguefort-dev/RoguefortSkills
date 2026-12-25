# Small cache from number to number

Problem: Map numbers to numbers by a binary search over ranges, for keys that often come again.

Search words: direct-mapped, unicode, interval

## Versions

- **A**: a binary search for every key
- **B** `dolphin-023`: a hash map behind a lock keeps every answer, also that a key has no value. Not if the memory for answers must have a limit, or strangers can choose the keys.
- **C**: an array of 256 slots of 64 bits, each with the whole key and the value; the low bits of the key pick the slot
- **D** `harfbuzz-066`: 256 slots of 32 bits: the value and the rest of the key in one word
- **E** `harfbuzz-066` + `dolphin-023`: the same, and one stored number means that the key has no value
- **F** `harfbuzz-066` + `dolphin-023` + `fmt-026`: the same, and one test covers a wrong key and a key that is too large
- **G** `duckdb-094`: only the last key and its answer are kept
- **H** `envoy-091`: the last eight keys are kept in a list and searched from its start; a hit moves to the front

## Go straight to

- hits: a few dozen different keys: **C**. Gain over A 6.5-12x, B 1.38-2.7x, D 1.09-6.6x, E 1.14-2.5x, F 1.17-2.6x, G 6.6-12x, H 8.3-13x.
- hits: one or two thousand different keys: **B** (`dolphin-023`). Gain over A 3.7-9.0x, C 3.0-7.5x, D 3.1-8.2x, E 3.1-7.8x, F 3.1-8.1x, G 3.8-9.2x, H 5.2-10x.
  - If the memory for answers must have a limit, or strangers can choose the keys: **C**. Gain over A 1.09-1.26x, D 1.00-1.08x, E 1.00-1.06x, F 1.03-1.13x, G 1.12-1.29x, H 1.33-1.78x.
- hits: seldom the same key again: **B** (`dolphin-023`). Gain over A 2.9-6.5x, C 2.9-6.7x, D 2.9-6.6x, E 3.0-6.6x, F 3.1-6.8x, G 3.0-6.5x, H 3.9-7.3x.
  - If the memory for answers must have a limit, or strangers can choose the keys: **A**. Gain over C 1.00-1.03x, D 0.98-1.04x, E 1.02-1.05x, F 1.05-1.07x, G 1.00-1.03x, H 1.14-1.35x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.97-12x.

## Notes

- See the path `present-or-absent-in-a-small-cache` if only the question matters whether a key has a value.
- The answer for a key must not change, or all slots must be cleared.
- Keys with the same low bits push each other out of their slot. If keys come in steps of 256, pick the slot by a hash.
- C has no limit for keys. D, E and F hold keys of up to 21 bits and values of up to 16 bits; all others must go to the search each time.
- All was timed with one thread, so the lock of B was always free. Several threads would wait for it; the slots need none, since each is read and written as one word.
- The time of B is for a map that already holds all keys. Its hash was a cheap one: for keys chosen by strangers it needs one that resists them.
- An empty slot of D has all bits set. If the key with all bits set can come, it must go to the search each time.
