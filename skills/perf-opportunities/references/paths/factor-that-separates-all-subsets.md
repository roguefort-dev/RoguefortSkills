# Factor that separates all subsets

Problem: Search by trial a multiplier for each of 64 masks that sends all subsets of the mask to places in a table without a conflict.

Search words: epoch, memset, magic bitboard, perfect hash

## Versions

- **A**: random start; the whole table is cleared before each trial
- **B** `sqlite-052`: random start; beside each slot stands the number of the trial that wrote it, and nothing is cleared
- **C** `zstd-056` + `meshopt-009`: random start; after a conflict only the slots that the trial has written are cleared
- **D** `nginx-085`: a start for each mask that was found good before is in the source; the table is cleared before each trial. Not if the masks are not known when the program is written.
- **E** `nginx-085` + `sqlite-052`: good starts in the source, and trial numbers beside the slots. Not if the masks are not known when the program is written.
- **F** `nginx-085` + `zstd-056` + `meshopt-009`: good starts in the source, and only written slots cleared. Not if the masks are not known when the program is written.
- **G** `nginx-085`: the factors themselves are in the source; the tables are only filled. Not if the masks are not known when the program is written.

## Go straight to

- size: any: **G** (`nginx-085`). Gain over A 2495-2634x, B 1410-1493x, C 1730-1845x, D 50-53x, E 29-30x, F 35-37x.
  - If the masks are not known when the program is written: **B** (`sqlite-052`). Gain over A 1.76-1.77x, C 1.23-1.24x.

## Notes

- See the path `all-subsets-of-a-mask-in-a-list` for the list of the subsets.
- A, C, D and F take the value 0 as an empty slot, so no stored answer may be 0.
- When the counter of the trials wraps, the numbers beside the slots must be cleared once.
- In B and E the slots that the good factor does not reach still hold old answers. That is harmless as long as only subsets of the mask are looked up.
- A search by trial never ends if there is no such factor for this size of table: give it a limit, then take a larger table.
- D, E and F are right only with the same random numbers, masks and answers as when the starts were found.
- Not exactly the same result: within the factor that is found: another start of the random numbers finds another one, which is as good.
