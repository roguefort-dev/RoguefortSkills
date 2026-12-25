# Strings of a column that start with a text

Problem: Find the strings of a column that begin with a given text.

Search words: starts with, like, string view

## Versions

- **A**: the bytes of each string are found through a list of positions and compared
- **B**: each string has an entry of 16 bytes; the bytes are compared where they lie, and the first four in the entry are not used. Needs a storage order of its own.
- **C** `duckdb-060`: the first four bytes in the entry are compared as one number under a mask; the rest only if they are equal. Needs a storage order of its own.

## Go straight to

- order: most strings differ in their first four bytes: **C** (`duckdb-060`). Gain over A 1.39-25x, B 1.16-14x.
  - If the storage order is given: **A**.
- order: all strings begin with the same bytes: **A**. Gain over B 0.97-1.04x, C 1.00-1.11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `strings-of-a-column-equal-to-a-text` if the whole string has to be equal.
- The mask leaves out the bytes behind the end of a text of less than four bytes.
- The given texts had 6 or 11 bytes.
