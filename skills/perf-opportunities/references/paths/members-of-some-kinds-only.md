# Members of some kinds only

Problem: Visit the members of seven classes, each class kept as a set of bits; for the present kind of work some classes do not count.

Search words: movegen, bitboard, hoist, loop

## Versions

- **A**: all members are visited, and the class of each one is tested
- **B** `ppsspp-067` + `mgba-198`: the same, with the mask of the classes that do not count loaded once before the loop
- **C** `ppsspp-067`: classes that do not count are taken out before the loop over the members
- **D** `ppsspp-067`: the sets of all classes are masked without a branch and joined; one loop runs over what is left

## Go straight to

- hits: 10 to 50 of 100 members do not count: **D** (`ppsspp-067`). Gain over A 1.05-3.6x, B 1.06-3.7x, C 0.97-1.11x.
- hits: about 90 of 100 members do not count: **D** (`ppsspp-067`). Gain over A 1.87-2.7x, B 1.91-2.2x, C 1.39-1.97x.
- Anything else: **D** (`ppsspp-067`), the best over all measured cases without special needs. Gain over A 1.05-3.6x.

## Notes

- See the path `draws-that-change-a-few-settings` if flags tell which settings changed.
- See the path `wanted-members-of-a-set` if one large set is walked and few of its numbers are wanted.
- All kinds of work skipped the same classes here, so the loop of C over these classes always ran the same number of times.
- The compiler can load the mask once in A too. Between A and B there is no reason to choose.
