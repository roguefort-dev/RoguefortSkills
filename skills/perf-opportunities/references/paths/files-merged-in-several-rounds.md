# Files merged in several rounds

Problem: There are more sorted files than one merge can take; merge some of them first, so that a last merge can take the rest.

Search words: merge sort, fan-in, external sort, spill

## Versions

- **A**: as many files as possible are merged from the front of the list, until one merge can take the rest
- **B**: whole rounds: every file is merged once in each round
- **C** `datafusion-120`: an early merge takes only as many files as are needed for the last merge to be full
- **D**: as many as possible, but the smallest files first
- **E** `datafusion-120`: only as many as the last merge needs, the smallest files first
- **F** `datafusion-120`: the first merge is small, so that all later ones are full
- **G** `datafusion-120`: the first merge is small, all later ones are full, and the smallest files go first
- **H** `croaring-086`: always the two smallest files, until one merge can take the rest

## Go straight to

- size: any; use: bytes read and written count (fewest bytes): **G** (`datafusion-120`). Gain over A 1.00-1.89x, B 1.00-1.92x, C 1.00-1.64x, D 1.00-1.83x, E 1.00-1.04x, F 1.00-1.61x, H 1.00-2.6x.

## Notes

- See the path `merge-width-under-a-memory-budget` if memory sets the limit and not a fixed number of inputs.
- Every version but the whole rounds (B) changes the order of the files; equal keys then need the number of their file to stay in order.
