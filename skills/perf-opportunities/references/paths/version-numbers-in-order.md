# Version numbers in order

Problem: Compare or sort versions that are lists of one to five numbers; a missing number counts as zero.

Search words: semver, sort key, normalized key, package manager, tuple

## Versions

- **A**: the shorter list is thought to end in zeros; number by number
- **B**: lists of equal length take a loop of their own first
- **C**: the same with the comparison of the library for slices
- **D** `duckdb-005`: each version was turned into bytes once, with the high byte first and without zeros at the end; the bytes are compared
- **E** `melonds-028`: four numbers were packed into one word of 64 bits once; versions that do not fit take the general way
- **F** `melonds-028`: sorting: if all versions fit, a list of keys with their places is sorted; else the list is sorted with the comparison before
- **G** `melonds-028` + `highway-006`: sorting: if all fit, key and place are one number of 128 bits; else as before

## Go straight to

- use: two versions are compared; rate: at most 1 in 100 does not fit into four numbers below 65,535: **E** (`melonds-028`). Gain over A 2.6-2.9x, B 2.6-3.9x, C 2.6-3.9x, D 3.2-3.4x.
- use: a list is sorted; rate: at most 1 in 100 does not fit into four numbers below 65,535: **F** (`melonds-028`). Gain over A 2.0-5.0x, B 2.2-6.0x, C 2.2-6.1x, D 2.1-5.1x, E 1.01-2.0x, G 0.83-1.09x. Slower than G in "sort 800, all of three parts" (compiled with AVX-512).
- use: any; rate: about 3 in 10 do not fit into four numbers below 65,535: **A**. Gain over B 1.24-1.34x, C 1.24-1.38x, D 1.11-1.50x, E 0.88-1.11x, F 0.88-1.09x, G 0.88-1.09x. Slower than E in "sort 800, 30% do not fit" (compiled for plain x86-64), F in "sort 800, 30% do not fit" (compiled for plain x86-64), G in "sort 800, 30% do not fit" (compiled for plain x86-64).
- Anything else: **E** (`melonds-028`), the best over all measured cases without special needs. Gain over A 0.90-2.9x.

## Notes

- See the path `version-texts-read` if the texts must be read first.
- See the path `sort-by-many-number-columns` if the parts lie in columns of whole numbers.
- See the path `sort-long-byte-keys` if the keys are long texts.
- Packed words and bytes were made when the version was read; that is not in the times. They take room next to each version.
- The key must keep 1.2 and 1.2.0 equal, and leave the largest value free as the sign for a version that does not fit.
