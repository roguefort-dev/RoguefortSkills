# Hot numbers not known before

Problem: Wrap 64-bit numbers into shared objects that never change, when a few numbers come again and again but nobody knows which.

Search words: boxing, intern, small integer

## Versions

- **A**: a new object for each use
- **B** `caffeine-032`: an array of 1,024 objects; the hash of the number picks one place, and a miss replaces what is there
- **C** `caffeine-032`: the same with 16,384 places. Takes more memory.
- **D**: a hash table of all objects made so far, emptied when it holds 50,000. Takes more memory.

## Go straight to

- hits: nearly all uses name one of a few hundred numbers that came a short time before: **D**. Gain over A 5.8-6.2x, B 1.84-1.93x, C 1.11-1.23x.
  - If memory is tight: **B** (`caffeine-032`). Gain over A 3.0-3.2x.
- hits: nearly all uses name one of several thousand numbers that came before: **D**. Gain over A 5.1x, B 5.5-5.6x, C 2.1-2.2x.
  - If memory is tight: **A**. Gain over B 1.07-1.09x.
- hits: about half of the uses name a number that came a short time before:
  - Compiled for plain x86-64: **A**. Gain over B 1.03x, C 0.98x, D 0.93x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 1.12x, B 1.15x, C 1.07x.
    - If memory is tight: **A**. Gain over B 1.03x.
- hits: no number comes again: **A**. Gain over B 1.08-1.09x, C 1.45-1.54x, D 1.77-1.81x.
- Anything else: **B** (`caffeine-032`), the best over all measured cases without special needs. Gain over A 0.92-3.2x.

## Notes

- The same object can stand for several uses, so nobody may compare objects by their address or change them.
- The arrays here belong to one thread. The objects in them stay alive until they are replaced.
- If the hot numbers are known to be small, `redis-067` makes fixed objects for all of them once.
- The hash table (D) was timed with a cheap hash. A hash that resists chosen keys, which many libraries take by default, is slower.
