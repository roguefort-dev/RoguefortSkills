# Changed lines of two texts

Problem: Find a shortest list of deleted and inserted lines between two versions of a text.

Search words: diff, common prefix, myers, edit distance

## Versions

- **A** `curl-015`: every line of both texts is looked up in a table and gets a number; the search compares numbers
- **B**: no table: the search compares the texts of the lines
- **C** `git-045` + `curl-015`: equal lines at the start and the end are cut off first, only the rest gets numbers
- **D** `git-045` + `curl-015`: all lines get numbers, then equal ends are cut off
- **E** `git-045` + `zstd-084` + `curl-015`: equal ends are found on the bytes of both texts in words of 8 bytes and moved back to the border of a line; the rest gets numbers
- **F** `git-045` + `zstd-084`: the same cut, then the search compares the texts of the lines

## Go straight to

- shape: changes in one part of the text, or none: **F** (`git-045` + `zstd-084`). Gain over A 8.4-72x, B 4.9-38x, C 5.3-38x, D 8.3-71x, E 1.00-1.47x.
- shape: about 30 changes spread over the whole text: **B**. Gain over A 1.70-1.85x, C 1.64-1.85x, D 1.66-1.83x, E 1.56-1.79x, F 0.91-0.96x.
- Anything else: **F** (`git-045` + `zstd-084`), the best over all measured cases without special needs. Gain over A 1.86-72x.

## Notes

- See the path `changed-items-of-two-lists` for the search itself, and if much of the text has changed.
- See the path `edit-distance-of-short-texts` if only the number of changes between two short texts is wanted.
- All versions use the search along diagonals (`v8-010`), which is quick only if there are few changes. With many changes each line is compared often, and numbers for the lines may pay again.
- As measured they return only the number of changes. For the list itself keep the state of each round.
- When the end is moved back to the border of a line, both texts must have a border there.
- Not exactly the same result: within the choice of the list: there can be several with the smallest number of changes.
