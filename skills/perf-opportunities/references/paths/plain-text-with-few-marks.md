# Plain text with few marks

Problem: Copy a text, drop each backslash and turn each line end into a space.

Search words: unescape, memchr, attribute

## Versions

- **A**: each character is looked at and appended on its own
- **B**: room is asked for once, each character is written, and the end moves on unless it is a backslash; no branch
- **C** `fmt-008` + `postgresql-135`: a table of 256 entries finds the next mark, and the characters before it are copied as a block
- **D** `fmt-008` + `postgresql-125`: the next mark is searched 16 characters at a time, and the characters before it are copied as a block
- **E** `fmt-008` + `postgresql-125`: 16 characters are read, tested and stored at once; the end moves on up to the first mark
- **F** `fmt-008` + `postgresql-125`: as E, but line ends are changed inside the vector, and only a backslash ends a run

## Go straight to

- hits: about every second character is a mark: **B**. Gain over A 2.4-3.3x, C 7.8-12x, D 8.0-12x, E 2.0-5.2x, F 1.10-1.68x.
- hits: marks are rare or absent, or nearly all of them are line ends: **F** (`fmt-008` + `postgresql-125`). Gain over A 1.93-22x, B 1.31-16x, C 1.50-52x, D 0.96-58x, E 0.94-61x.
- Anything else: **F** (`fmt-008` + `postgresql-125`), the best over all measured cases without special needs. Gain over A 1.59-22x.

## Notes

- See the path `unescape-into-a-new-text` if the character behind a backslash must be translated.
- E and F store 16 characters each time, so the target needs 16 characters of room behind the end.
- F needs marks that keep the length, such as one character for another; marks that change the length still end a run.
