# Drop cached results of group

Problem: Keep computed values in a cache, and drop those of a group when the input of that group changes.

Search words: invalidation, cache tag, epoch

## Versions

- **A**: a change empties the whole cache
- **B** `ares-077`: one number for the whole cache; a change adds one, and an entry made under another number is not valid
- **C** `sqlite-087`: a number for each group; a change adds one, and an entry is valid if it holds the number of its group
- **D** `duckstation-291`: a change walks over the keys of the group, which follow from a rule, and drops them. Not if the keys of a group cannot be worked out from the group.
- **E** `sqlite-088`: the number of its group is stored with each entry; a change compares it for all entries and drops those of the group
- **F** `sqlite-088`: each group has a list of its filled entries; a change drops these
- **G**: no cache, each value is computed again

## Go straight to

- use: a value costs about 5 ns; rate: fewer reads between two changes than a group has members; size: about 16 groups: **G**. Gain over A 1.48-28x, B 1.05-1.25x, C 1.05-1.25x, D 1.74-57x, E 2.0-296x, F 1.28-1.63x.
- use: a value costs about 5 ns; rate: more reads, or about 1,000 groups: **C** (`sqlite-087`). Gain over A 1.09-81x, B 0.89-4.0x, D 0.80-3.6x, E 0.98-852x, F 0.79-1.67x, G 1.51-4.3x. Slower than B in "256 entries in 16 groups, 10,000 reads for each change, cheap entries" (compiled with AVX-512), D in "16,384 entries in 1,024 groups, 10,000 reads for each change, cheap entries" (compiled with AVX-512), F in "262,144 entries in 1,024 groups, 10,000 reads for each change, cheap entries" (compiled for plain x86-64).
- use: a value costs much more than a look into the cache: **C** (`sqlite-087`). Gain over A 1.08-106x, B 1.01-104x, D 0.80-3.1x, E 0.98-161x, F 0.97-1.39x, G 1.00-134x. Slower than D in "256 entries in 16 groups, 10,000 reads for each change, dear entries" (compiled with AVX-512).
- Anything else: **C** (`sqlite-087`), the best over all measured cases without special needs. Gain over A 1.08-106x.

## Notes

- The numbers of B and C must not come round to an old value while an entry still holds it: use enough bits. An empty entry needs a number that is never valid.
- The value must be read and stored with the number that was valid before its computation began.
