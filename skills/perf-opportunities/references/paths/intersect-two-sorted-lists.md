# Intersect two sorted lists

Problem: Find the common entries of two sorted lists.

## Versions

- **A**: one walk through both lists with branches
- **B**: one walk without branches
- **C** `croaring-003`: the longer list is searched with doubled steps from the last place
- **D** `croaring-003`: a walk that starts to skip ahead after 8 losses in a row
- **E**: blocks of the longer list skipped by their last entry
- **F** `sqlite-015`: a few steps, then a search
- **G** `croaring-060`: blocks of 8 compared all with all, no branches
- **H** `croaring-060`: blocks of 8, with branches
- **I** `croaring-060` + `croaring-042`: blocks of 8, one loop body for each outcome

## Go straight to

- lists of similar length (up to about 4 to 1): **I** (`croaring-060` + `croaring-042`). Faster than A 1.28-8.1x, B 2.6-5.3x, C 0.92-9.2x, D 1.19-8.4x, E 2.4-8.9x, F 1.6-9.1x, G 0.66-1.74x, H 0.96-1.67x. Slower in some cases than G (most in "runs, 1048576 and 1048576 entries", plain x86-64). Without AVX2 and with entries in runs, G is up to 1.5x faster.
- one list 60 times longer or more: **C** (`croaring-003`). Faster than A 1.95-300x, B 4.7-801x, D 0.87-2.2x, E 0.32-9.6x, F 1.66-14x, G 0.89-545x, H 1.36-545x, I 0.85-545x. Slower in some cases than D (most in "runs, 1024 and 1048576 entries", plain x86-64), E (most in "even, 16384 and 1048576 entries", all instructions), G (most in "even, 16384 and 1048576 entries", plain x86-64), I (most in "even, 16384 and 1048576 entries", plain x86-64). With evenly spread entries and 64 to 1, skipping blocks (E) is up to 3.1x faster.
- entries in runs, one list about 16 times longer: **C** (`croaring-003`). Faster than A 2.7-5.5x, B 6.4-13x, D 1.03-1.17x, E 2.5-4.5x, F 1.77-3.0x, G 1.25-5.8x, H 1.93-4.0x, I 1.29-3.3x.
- entries spread evenly, one list about 16 times longer: **E** (as described above). Faster than A 2.5-2.8x, B 4.7-5.2x, C 1.92-2.8x, D 2.9-3.5x, F 3.5-4.4x, G 0.86-2.2x, H 1.32-1.67x, I 0.86-1.23x. Slower in some cases than G (most in "even, 65536 and 1048576 entries", plain x86-64), I (most in "even, 256 and 4096 entries", plain x86-64).

## Notes

- The versions that compare blocks need lists without repeated values.
- E: before looking into a block of the longer list, compare its last entry with the wanted one, and skip the whole block while it is smaller.
