# Hot numbers not known before

Problem: Wrap 64-bit numbers into shared objects that never change, when a few numbers come again and again but nobody knows which.

## Versions

- **A**: a new object for each use
- **B** `caffeine-032`: an array of 1,024 objects; the hash of the number picks one place, and a miss replaces what is there
- **C** `caffeine-032`: the same with 16,384 places. Takes more memory.
- **D**: a hash table of all objects made so far, emptied when it holds 50,000. Takes more memory.

## Go straight to

- hits: nearly all uses name one of a few hundred numbers that came a short time before:
  - Compiled for plain x86-64: **C** (`caffeine-032`). Gain over A 4.5-4.8x, B 1.00-1.30x, D 1.84-2.2x.
    - If memory is tight: **B** (`caffeine-032`). Gain over A 3.5-4.8x.
  - Compiled with AVX-512 allowed: **B** (`caffeine-032`). Gain over A 3.7-4.0x, C 0.92-1.06x, D 1.76-1.88x.
- hits: nearly all uses name one of several thousand numbers that came before: **C** (`caffeine-032`). Gain over A 1.78-1.88x, B 2.0-2.5x, D 1.32-1.33x.
  - If memory is tight: **A**. Gain over B 1.13-1.34x.
- hits: about half of the uses name a number that came a short time before: **A**. Gain over B 0.93-1.08x, C 1.07-1.26x, D 1.37-1.41x.
- hits: no number comes again: **A**. Gain over B 1.19-1.23x, C 1.61-1.79x, D 2.4-2.6x.
- Anything else: **B** (`caffeine-032`), the best over all measured cases without special needs.

## Notes

- The same object can stand for several uses, so nobody may compare objects by their address or change them.
- The arrays here belong to one thread. The objects in them stay alive until they are replaced.
- If the hot numbers are known to be small, `redis-067` makes fixed objects for all of them once.
