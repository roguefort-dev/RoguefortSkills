# Runs in a changing set

Problem: Keep a set of numbers as bits, and say after each batch of changes how many runs of neighbouring numbers it has.

Search words: popcount, run count, roaring

## Versions

- **A**: for each member the set is asked whether the number before it is a member too
- **B** `croaring-050`: each word is compared with itself shifted by one bit, and the bits that start a run are counted
- **C** `harfbuzz-035`: a running number of runs; each change looks at the two neighbours of the number

## Go straight to

- size: a dozen changes or more for each page of 512 bits between two questions: **B** (`croaring-050`). Gain over A 8.4-14x, C 3.3-5.2x.
- size: fewer changes than pages between two questions: **C** (`harfbuzz-035`). Gain over A 40-247726x, B 1.31-8422x.
- Anything else: **C** (`harfbuzz-035`), the best over all measured cases without special needs. Gain over A 1.85-247726x.

## Notes

- See the path `number-of-members-of-a-changing-set` if the number of members is wanted.
- In B the last bit of each word must be carried into the next one.
- C is right only if a change that changes nothing is left out.
