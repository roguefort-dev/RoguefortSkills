# Wide names in a table of bytes

Problem: Look up names that stand in a text of 16-bit units in a table that holds its names as bytes, and add the new ones.

Search words: utf-16, atom, latin-1, string pool

## Versions

- **A**: each name is converted into a new block of memory; then its bytes are hashed, one step for each letter, and compared
- **B** `duckstation-244`: the hash is computed from the 16-bit units, one step for each letter, and stored names are compared unit by unit; bytes are made only for a new name
- **C** `abseil-107`: the bytes go into an array of 128 on the stack; a block of memory is taken only for longer or new names
- **D** `abseil-061`: a new block for each name, but the hash takes 8 bytes at a time. Not if the hash of the table cannot be changed.
- **E** `abseil-107` + `abseil-061`: the array on the stack, 8 units turned into bytes at once, and the hash of 8 bytes at a time. Not if the hash of the table cannot be changed.

## Go straight to

- size: names of about 8 letters: **B** (`duckstation-244`). Gain over A 2.8-3.1x, C 1.16-1.27x, D 2.7-2.9x, E 1.13-1.44x.
- size: names of 40 to 90 letters: **E** (`abseil-107` + `abseil-061`). Gain over A 3.1-4.1x, B 2.7-3.4x, C 2.0-2.9x, D 1.87-2.3x.
  - If the hash of the table cannot be changed: **C** (`abseil-107`). Gain over A 1.40-1.54x, B 1.17-1.36x.
- Anything else: **C** (`abseil-107`), the best over all measured cases without special needs. Gain over A 1.40-2.5x.

## Notes

- See the path `entry-that-is-mostly-there` if the key has the right form already and only the owned copy is to be avoided.
- Test first that all units of a name fit into a byte. Without that test two different names can become the same bytes.
- B needs a hash that gives the same number for units and for bytes. A hash that takes several bytes at once does not.
- 1 name in 50 was new.
