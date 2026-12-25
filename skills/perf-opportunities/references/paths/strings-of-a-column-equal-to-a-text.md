# Strings of a column equal to a text

Problem: Find the strings of a column that are equal to a given text.

Search words: string equality, dictionary, memcmp, string view

## Versions

- **A**: byte by byte until a difference
- **B**: the lengths are compared, then the bytes with the compare function of the library
- **C** `duckdb-060`: each string has an entry of 16 bytes with its length and first four bytes, which are compared as one number; up to 12 bytes stand in the entry as a whole. Needs a storage order of its own.
- **D** `curl-002`: a stored hash of 32 bits is compared, then the text. Not if no hash is stored with each string.

## Go straight to

- order: most strings differ in their first four bytes; hits: about 1 string in 100 is equal: **C** (`duckdb-060`). Gain over A 2.5-14x, B 3.4-17x, D 0.77-2.4x. Slower than D in "equal: 10,000 strings of about 8 bytes, differ early, 1% match, in order" (compiled with AVX-512).
  - If the storage order is given: **D** (`curl-002`). Gain over A 2.6-10x, B 3.4-13x.
    - If no hash is stored with each string: **A**. Gain over B 0.80-3.1x. Slower than B in "equal: 10,000 strings of about 40 bytes, differ early, 1% match" (compiled for plain x86-64).
- order: all strings begin with the same bytes: **D** (`curl-002`). Gain over A 7.8-16x, B 5.9-13x, C 4.5-12x.
  - If no hash is stored with each string: **C** (`duckdb-060`). Gain over A 1.30-1.74x, B 1.09-1.31x.
    - If the storage order is given: **B**. Gain over A 1.20-1.52x.
- order: most strings differ in their first four bytes; hits: about half of the strings are equal: **C** (`duckdb-060`). Gain over A 2.4-34x, B 1.27-27x, D 1.00-18x.
  - If the storage order is given: **D** (`curl-002`). Gain over A 1.31-3.1x, B 1.24-1.48x.
    - If no hash is stored with each string: **B**. Gain over A 1.05-2.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `strings-of-a-column-that-start-with-a-text` if only the beginning has to be equal.
- See the path `equality-of-short-texts` if two single texts are compared.
- Equal hashes do not prove equal texts: D must compare the text too.
- The hash of the given text is made once for each search; making the hashes of the column is not in the times.
