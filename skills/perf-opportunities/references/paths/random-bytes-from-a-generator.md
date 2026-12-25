# Random bytes from a generator

Problem: Fill an array with random bytes from a fast generator that gives 64 bits at a time.

Search words: rng, bit field, xorshift

## Versions

- **A**: one call of the generator for each byte
- **B** `fnl-012`: the word is kept, and its eight bytes are handed out one by one
- **C** `fnl-012`: the whole word is stored as eight bytes

## Go straight to

- size: any: **C** (`fnl-012`). Gain over A 1.82-8.5x, B 1.30-5.5x.

## Notes

- See the path `random-flags-one-by-one` if single bits are wanted.
- See the path `few-random-bytes-at-a-time` if each request wants only a few bytes, or the bytes must be secret.
- See the path `random-choices-for-one-item` if a few small choices are made for each item.
- The last word is cut if the length is not a multiple of eight; its other bytes are lost.
- Not exactly the same result: within chance: the chances are the same, but the list differs from that of A for the same start of the generator.
