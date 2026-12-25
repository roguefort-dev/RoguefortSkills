# One value put in place of another

Problem: In a program with many uses of values, replace some values by others, pair after pair.

Search words: replace all uses, union-find, forwarding, ssa

## Versions

- **A**: all uses are looked at for each pair
- **B** `mesa-013`: first and last use of each value are known; the blocks between them are looked at
- **C** `mesa-013`: the same, with the uses of all blocks in one array, so that one loop goes over the range. Needs a storage order of its own.
- **D** `kafka-067`: a list of places for each value is made first; only these places are written, and the lists of a pair are joined
- **E** `box2d-011`: a table says what each value has become; one pass at the end writes all uses. Not if the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair.

## Go straight to

- rate: some dozen pairs; shape: the uses of each value stand near each other: **C** (`mesa-013`). Gain over A 4.4-92x, B 2.8-5.9x, D 2.2-21x, E 0.64-6.2x. Slower than E in "1000 uses, 30 pairs, 0% of the uses far away" (compiled for plain x86-64).
  - If the storage order is given: **E** (`box2d-011`). Gain over A 1.62-16x, B 0.69-4.4x, D 3.3-3.7x. Slower than B in "300000 uses, 30 pairs, 0% of the uses far away" (compiled with AVX-512).
    - If the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair: **B** (`mesa-013`). Gain over A 0.74-22x, D 0.77-4.9x. Slower than A in "1000 uses, 30 pairs, 0% of the uses far away" (compiled with AVX-512), D in "1000 uses, 30 pairs, 0% of the uses far away" (compiled for plain x86-64).
- rate: some dozen pairs; shape: about 1 in 10 uses stands far away:
  - Compiled for plain x86-64: **E** (`box2d-011`). Gain over A 14-16x, B 2.4-7.7x, C 0.88-4.2x, D 3.3-3.5x. Slower than C in "300000 uses, 30 pairs, 10% of the uses far away" (compiled for plain x86-64).
    - If the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair: **C** (`mesa-013`). Gain over A 3.9-17x, B 1.60-2.7x, D 0.85-4.0x. Slower than D in "1000 uses, 30 pairs, 10% of the uses far away" (compiled for plain x86-64).
      - If the storage order is given: **D** (`kafka-067`). Gain over A 4.3-4.6x, B 0.67-2.2x. Slower than B in "300000 uses, 30 pairs, 10% of the uses far away" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`mesa-013`). Gain over A 2.8-4.6x, B 5.4-7.4x, D 5.7-8.7x, E 1.62-2.4x.
    - If the storage order is given: **E** (`box2d-011`). Gain over A 1.66-1.89x, B 2.6-4.5x, D 3.4-3.6x.
      - If the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair: **A**. Gain over B 1.37-2.6x, D 1.88-2.0x.
- rate: one pair for about 20 uses; shape: the uses of each value stand near each other: **E** (`box2d-011`). Gain over A 46-320x, B 14-181x, C 1.09-4.0x, D 3.0-3.8x.
  - If the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair: **C** (`mesa-013`). Gain over A 43-93x, B 4.8-129x, D 0.88-3.1x. Slower than D in "20000 uses, 1000 pairs, 0% of the uses far away" (compiled for plain x86-64).
    - If the storage order is given: **D** (`kafka-067`). Gain over A 14-106x, B 4.2-48x.
- rate: one pair for about 20 uses; shape: about 1 in 10 uses stands far away: **E** (`box2d-011`). Gain over A 30-306x, B 42-1629x, C 8.0-774x, D 3.0-6.0x.
  - If the program is read between two replacements, or a value that was replaced comes back as the new value of a later pair: **D** (`kafka-067`). Gain over A 9.5-101x, B 14-271x, C 2.6-129x.
- Anything else: **D** (`kafka-067`), the best over all measured cases without special needs. Gain over A 0.46-106x. Slower than A in "1000 uses, 30 pairs, 0% of the uses far away" (compiled with AVX-512).

## Notes

- See the path `uses-moved-to-another-value` if the number of uses of the new value is asked after each replacement.
- After a pair, the range of the new value must cover both ranges, or later pairs miss uses.
- The time to make the lists of D is counted. It pays off sooner if the lists are there anyway.
- Chains of pairs (a becomes b, b becomes c) need the table of E to be followed to its end.
- E is wrong if a replaced value comes back: after the pairs a to b and c to a, its table also turns c into b. A ring of pairs has no end that could be followed.
- Leave out pairs of a value with itself; they damage the lists of D.
- A was measured with all uses in one array, like C. If each block holds its uses apart from the others, A is slower than the figures say.
