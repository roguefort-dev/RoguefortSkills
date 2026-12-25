# Present or absent in a small cache

Problem: Tell for keys that often come again whether a table of ranges has a value for them.

Search words: negative cache, bloom filter, interval

## Versions

- **A**: a binary search for every key
- **B** `dolphin-023`: a hash map behind a lock keeps every answer, also that a key has no value. Not if the memory for answers must have a limit, or strangers can choose the keys.
- **C** `harfbuzz-066` + `dolphin-023`: 256 slots of 32 bits with the rest of the key and the whole value, or a number that means no value
- **D** `harfbuzz-068` + `dolphin-023`: 256 slots of 16 bits: 15 bits of the key and one bit for the answer
- **E** `harfbuzz-068` + `dolphin-023`: 512 slots of 16 bits
- **F** `harfbuzz-068` + `dolphin-023`: 256 slots of 8 bits: 7 bits of the key and one bit for the answer
- **G** `harfbuzz-068` + `dolphin-023`: 1,024 slots of 8 bits

## Go straight to

- hits: a few dozen different keys; size: keys of 16 bits: **G** (`harfbuzz-068` + `dolphin-023`). Gain over A 8.9-15x, B 2.6-5.1x, C 1.62-2.4x, D 1.57-2.3x, E 1.01-1.13x, F 5.1-12x.
- hits: a few dozen different keys; size: keys of 21 bits: **E** (`harfbuzz-068` + `dolphin-023`). Gain over A 13-21x, B 2.4-3.7x, C 1.34-3.0x, D 1.30-3.0x, F 14-22x, G 14-21x.
- hits: a thousand different keys or more; size: keys of 16 bits: **B** (`dolphin-023`). Gain over A 2.9-4.4x, C 3.1-3.9x, D 3.1-3.9x, E 2.1-3.3x, F 3.1-3.9x, G 1.21-2.9x.
  - If the memory for answers must have a limit, or strangers can choose the keys: **G** (`harfbuzz-068` + `dolphin-023`). Gain over A 1.01-3.1x, C 1.10-2.6x, D 1.08-2.6x, E 1.06-1.72x, F 1.08-2.8x.
- hits: a thousand different keys or more; size: keys of 21 bits: **B** (`dolphin-023`). Gain over A 4.9-9.1x, C 5.1-7.7x, D 5.0-7.6x, E 5.0-6.7x, F 5.0-9.0x, G 5.0-8.8x.
  - If the memory for answers must have a limit, or strangers can choose the keys: **E** (`harfbuzz-068` + `dolphin-023`). Gain over A 0.96-1.42x, C 1.01-1.20x, D 0.99-1.19x, F 0.98-1.41x, G 0.97-1.39x.
- Anything else: **E** (`harfbuzz-068` + `dolphin-023`), the best over all measured cases without special needs. Gain over A 0.95-21x.

## Notes

- See the path `small-cache-from-number-to-number` if the value itself is needed.
- Keys with the same low bits push each other out of their slot. If keys come in steps of 256, pick the slot by a hash.
- The part of the key that the slot number does not hold must fit into the slot, with one bit pattern kept for an empty slot. Keys above that are never kept: with 1,024 slots of 8 bits these are keys from about 130,000 on.
- The answer for a key must not change, or all slots must be cleared.
- All was timed with one thread, so the lock of B was always free. Its map already held all keys.
