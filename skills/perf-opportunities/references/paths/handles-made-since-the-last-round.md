# Handles made since the last round

Problem: After each batch of new entries, visit the new ones, release those whose object is already dead, and leave the old entries alone.

Search words: weak reference, garbage collector, young

## Versions

- **A**: one list for all entries with a mark for the new ones; each round reads the whole list. Not if others keep the place of an entry, so that it must not move.
- **B** `v8-145`: new entries go to a list of their own; what survives a round is moved to the list of old ones. Not if others keep the place of an entry, so that it must not move.
- **C**: entries stay in blocks of 256 places, and the place of each new one is written to a list
- **D** `luajit-021`: only the block of a new entry is noted, once, and a bit is set for its place; a round tests the bit of every place of the noted blocks
- **E** `luajit-021`: the same, but the bits are read a word at a time and the set ones are found with a bit scan, so that only new places are looked at

## Go straight to

- size: about 1,000 new entries for each round: **B** (`v8-145`). Gain over A 1.50-4.4x, C 1.27-3.1x, D 1.53-4.3x, E 1.26-2.4x.
  - If others keep the place of an entry, so that it must not move: **E** (`luajit-021`). Gain over C 0.99-1.32x, D 1.08-1.88x.
- size: about 20 new entries for each round: **C**. Gain over A 6.3-7.0x, B 1.04-1.11x, D 1.46-1.61x, E 1.08-1.09x.
- Anything else: **E** (`luajit-021`), the best over all measured cases without special needs. Gain over A 0.64-6.4x. Slower than A in "1,000 new, few old, 5 in 100 stay" (compiled for plain x86-64).

## Notes

- Now and then a round over all entries is still needed, to release old ones that died.
- If an entry can also be released between two rounds, its place can be used again and stand in the list of C twice.
- Not exactly the same result: within the order in which the entries are visited.
