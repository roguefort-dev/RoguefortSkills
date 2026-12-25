# Waiting versions by date

Problem: Take the newest of many waiting versions again and again, and put its parent in at the place of its date.

Search words: git, priority queue, revision walk, linked list, commit

## Versions

- **A**: a linked list in the order of the dates; a walk finds the place of each new one
- **B** `clickhouse-009` + `mgba-013`: a sorted array of 64-bit numbers, the date in the upper half, the number of the version in the lower; a binary search finds the place, and the entries behind it move. Not if equal dates must come out in the order in which they went in.
- **C** `clickhouse-009` + `mgba-013` + `sqlite-005`: the same, but the new date is first compared with the last few entries. Not if equal dates must come out in the order in which they went in.
- **D** `ffmpeg-005`: a binary heap of versions, whose dates are read from the records; entries swap on their way. Not if equal dates must come out in the order in which they went in.
- **E** `ffmpeg-005` + `folly-004`: the same, but the moving entry is held aside and written once. Not if equal dates must come out in the order in which they went in.
- **F** `ffmpeg-005` + `folly-004` + `mgba-013`: as E, with the same 64-bit numbers of date and version in the heap. Not if equal dates must come out in the order in which they went in.
- **G** `ffmpeg-005` + `folly-004` + `mgba-013` + `rocksdb-006`: as F, but the parent overwrites the top and sinks, instead of a removal and an insertion. Not if equal dates must come out in the order in which they went in.
- **H** `ffmpeg-005` + `folly-004` + `mgba-013` + `rocksdb-006` + `lucene-110`: as G, with three children for each entry. Not if equal dates must come out in the order in which they went in.
- **I** `ffmpeg-005` + `folly-004` + `mgba-013` + `rocksdb-006` + `lucene-110`: as G, with four children for each entry. Not if equal dates must come out in the order in which they went in.

## Go straight to

- size: 4 to 300 waiting: **G** (`ffmpeg-005` + `folly-004` + `mgba-013` + `rocksdb-006`). Gain over A 3.0-15x, B 1.12-2.7x, C 1.12-2.8x, D 1.30-2.2x, E 1.31-2.2x, F 1.10-1.37x, H 0.89-1.05x, I 0.80-1.02x. Slower than H in "300 waiting, a parent of any age" (compiled with AVX-512), I in "300 waiting, a parent of any age" (compiled with AVX-512).
  - If equal dates must come out in the order in which they went in: **A**.
- size: 10,000 waiting: **I** (`ffmpeg-005` + `folly-004` + `mgba-013` + `rocksdb-006` + `lucene-110`). Gain over B 5.3-22x, C 5.2-22x, D 2.1-2.7x, E 2.2-2.7x, F 1.10-1.44x, G 1.06-1.18x, H 0.97-1.05x.

## Notes

- See the path `implicit-heap-layout` if the heap holds plain numbers and its layout in memory is the question.
- See the path `queue-by-priority-then-age` if the key is a float and the oldest of equal entries comes first.
- The large steps are the heap itself, the date stored in the heap (F) and the top replaced in one step (G). The hole instead of swaps (E) gave nothing measurable here, and neither did the look at the last entry (C).
- Three or four children gained up to 1.26 times over G, only from 300 waiting on.
- A was not measured with 10,000 waiting.
- If equal dates must keep their order, put a running number into the lower half of the 64 bits; the versions with such numbers then need no more than that.
