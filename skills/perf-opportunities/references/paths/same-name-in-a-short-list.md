# Same name in a short list

Problem: Find a name in a list of a few to 200 names; the texts lie somewhere else in memory.

Search words: linear search, perfect hash, hash table, first byte

## Versions

- **A**: the lengths are compared, then the bytes
- **B** `sqlite-099`: lengths, then the addresses, then the bytes
- **C** `sqlite-099`: lengths, then the last byte of both names, then all bytes
- **D** `duckdb-060`: length and first four bytes of a name stand in the list as one word that is compared first
- **E** `sqlite-003`: length and hash of a name stand in the list as one word that is compared first. Not if a hash of the searched name is not there and would have to be made for each search.
- **F** `sqlite-003` + `sqlite-099`: the same, and equal addresses save the comparison of the bytes. Not if a hash of the searched name is not there and would have to be made for each search.
- **G** `sqlite-003`: the same word, but the hash of the searched name is made at each search
- **H** `envoy-079`: every different name got a number when it was read; the list holds numbers, and only these are compared. Not if the searched name has no number yet.
- **I** `envoy-079`: the list holds numbers; the searched name is looked up in a hash table of all names first to get its number

## Go straight to

- size: about four names; shape: the names begin differently: **H** (`envoy-079`). Gain over A 2.1-7.2x, B 2.1-7.2x, C 1.58-7.1x, D 1.09-6.1x, E 1.09-5.9x, F 1.06-6.3x, G 2.5-7.1x, I 6.1-8.2x.
  - If the searched name has no number yet: **D** (`duckdb-060`). Gain over A 1.18-1.99x, B 1.17-1.94x, C 1.14-1.45x, E 0.98-1.02x, F 0.97-1.05x, G 1.16-2.5x, I 1.29-7.0x.
- size: about four names; shape: the names begin alike: **H** (`envoy-079`). Gain over A 2.3-7.2x, B 2.2-7.1x, C 1.64-7.1x, D 2.3-7.2x, E 1.10-6.0x, F 1.06-6.4x, G 2.7-7.0x, I 6.1-8.0x.
  - If the searched name has no number yet: **E** (`sqlite-003`). Gain over A 1.20-2.1x, B 1.19-2.0x, C 1.15-1.52x, D 1.20-2.1x, F 0.97-1.07x, G 1.17-2.5x, I 1.34-6.8x.
    - If a hash of the searched name is not there and would have to be made for each search: **C** (`sqlite-099`). Gain over A 1.00-1.42x, B 1.00-1.39x, D 1.01-1.41x, G 0.98-1.76x, I 1.12-4.7x.
- size: 20 to 200 names; shape: the names begin differently: **H** (`envoy-079`). Gain over A 3.5-5.1x, B 3.6-5.2x, C 3.1-4.4x, D 1.20-2.3x, E 1.18-2.3x, F 1.11-2.3x, G 1.26-2.7x, I 1.49-4.2x.
  - If the searched name has no number yet:
    - Compiled for plain x86-64: **D** (`duckdb-060`). Gain over A 1.68-4.1x, B 1.69-4.1x, C 1.54-3.3x, E 0.94-0.99x, F 0.94-1.48x, G 1.12-1.59x, I 1.19-2.4x.
    - Compiled with AVX-512 allowed: **E** (`sqlite-003`). Gain over A 1.69-4.1x, B 1.69-4.1x, C 1.62-3.7x, D 0.95-1.56x, F 0.87-1.02x, G 1.06-1.44x, I 1.23-2.5x. Slower than F in "20 names, different beginnings, not there" (compiled with AVX-512).
      - If a hash of the searched name is not there and would have to be made for each search: **D** (`duckdb-060`). Gain over A 1.69-3.0x, B 1.69-3.0x, C 1.62-2.7x, G 0.68-1.51x, I 1.23-2.6x. Slower than G in "200 names, different beginnings, not there" (compiled with AVX-512).
- size: 20 to 200 names; shape: the names begin alike: **H** (`envoy-079`). Gain over A 3.5-5.0x, B 3.6-5.1x, C 3.1-4.5x, D 3.5-5.4x, E 1.19-2.3x, F 1.11-2.4x, G 1.27-2.7x, I 1.52-4.0x.
  - If the searched name has no number yet: **E** (`sqlite-003`). Gain over A 1.67-4.2x, B 1.67-4.2x, C 1.57-3.7x, D 1.69-4.5x, F 0.87-1.62x, G 1.06-1.67x, I 1.20-2.4x. Slower than F in "20 names, equal beginnings, not there" (compiled with AVX-512).
    - If a hash of the searched name is not there and would have to be made for each search: **G** (`sqlite-003`). Gain over A 1.43-3.9x, B 1.43-3.9x, C 1.37-3.5x, D 1.44-4.2x, I 0.82-1.90x. Slower than I in "200 names, equal beginnings, not there" (compiled for plain x86-64).
- Anything else: **G** (`sqlite-003`), the best over all measured cases without special needs. Gain over A 0.80-3.9x. Slower than A in "4 names, different beginnings, not there" (compiled for plain x86-64).

## Notes

- See the path `same-name-as-before` if the name is compared with one other name.
- See the path `fixed-set-of-texts-asked-often` if the list never changes.
- See the path `numbers-for-names` to give the numbers.
- See the path `few-fields-by-name` if the list of names is new for each request, so that building it counts.
- D helps only if the names begin differently; with names that begin alike it is no faster than A. Fill the word with zeros if a name has less than four bytes.
- The hash and the numbers only say "not equal" or "perhaps": after equal hashes the bytes must be compared. Equal numbers prove equal names.
- The work to number the names or to keep their hash was not timed in E, F and H.
- The searched name never had the address of the name in the list here, so the tests of the addresses in B and F could not gain.
- C needs a name of at least one byte, or a test for empty names.
