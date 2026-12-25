# Order of two long lists

Problem: Find which of two lists of numbers comes first: the first unequal pair decides, or the length.

Search words: lexicographic, mismatch, memcmp

## Versions

- **A**: one loop that compares pair by pair and stops at the first unequal one
- **B**: blocks of 32 pairs are compared without a branch inside; only a block with an unequal pair is looked at closely
- **C**: 8 threads compare all pairs of their part, and the results are joined in order. Needs several free threads.
- **D** `rayon-003` + `rayon-002`: 8 threads search the first unequal pair; a thread stops when a pair further in front has been found. Needs several free threads.

## Go straight to

- hits: the first pairs differ, or one of the first ten: **A**. Gain over B 2.1-4.5x, C 123-247333x, D 115-270x.
- hits: the first unequal pair stands a few hundred places behind the start or later, but in the first tens of thousands, or lists of about a thousand pairs are equal; size: any: **B**. Gain over A 2.1-4.0x, C 5.0-279x, D 1.20-9.8x.
- hits: the lists are equal or differ after 50,000 pairs or more; size: a hundred thousand pairs or more: **D** (`rayon-003` + `rayon-002`). Gain over A 2.6-19x, B 1.26-5.6x, C 1.10-6.0x.
  - On one thread: **B**. Gain over A 1.70-4.0x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.22-4.0x. Slower than A in "1000 pairs, first pairs differ" (compiled for plain x86-64).

## Notes

- A pair with NaN has no order and decides too. A test with "less" and "greater" alone would pass over it; the blocks must test for "not equal".
- The threads had been started before and waited awake for a short time. Threads that must be started for each comparison were not timed.
- If nothing is known about the place, one can begin with a few blocks as in B and wake the threads only when these are equal. This mixture was not timed.
