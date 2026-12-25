# First parts of one shared list

Problem: Many owners share a list and each uses its first part; mark all entries that any owner uses.

Search words: watermark

## Versions

- **A**: each owner marks its whole part
- **B**: the same, but a mark is read first and written only if it is not set
- **C** `v8-027`: the list stores how much of it is marked already; an owner marks only what goes beyond that
- **D**: a first pass over the owners finds the longest part of each list, a second pass marks each list once

## Go straight to

- use: up to about 10 owners for each list: **D**. Gain over A 1.27-5.1x, B 1.49-6.1x, C 1.02-1.35x.
- use: hundreds of owners for each list: **C** (`v8-027`). Gain over A 3.5-24x, B 4.0-27x, D 0.94-1.38x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.27-21x.

## Notes

- The marks and the stored length carry the number of the round (`sqlite-052`), so nothing is cleared between rounds. Clear them once when the number wraps around.
- D goes over all lists, also over those that nobody uses.
- In B the branch often goes the wrong way if some of the entries are marked already and some not. Writing always is faster, also if nearly all are marked.
