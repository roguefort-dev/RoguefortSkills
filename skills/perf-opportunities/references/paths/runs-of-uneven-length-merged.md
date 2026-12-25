# Runs of uneven length merged

Problem: Sort a list that consists of sorted stretches of different lengths.

Search words: timsort, merge sort, powersort, natural merge sort

## Versions

- **A**: each stretch is merged into the one sorted part at the front
- **B** `rayon-034`: neighbours are merged in rounds, two by two, whatever their lengths
- **C** `rayon-034`: a stack of stretches with a rule for their lengths: a stretch must be longer than the two behind it together
- **D** `cpython-011` + `rayon-034`: a stack of stretches; the depth of the border between two of them in an ideal tree says when to merge
- **E** `ffmpeg-005`: a heap of stretches by length, and the two shortest ones are merged each time. Not if equal items must keep their order. Not if there is no room for a second list.
- **F** `rocksdb-006`: one pass: a heap holds the first item of each stretch and gives the smallest. Not if there is no room for a second list.
- **G**: the sort of the standard library, which finds sorted stretches too (Rust: a stable merge sort that sorts short pieces by quicksort)

## Go straight to

- size: about a thousand items; order: stretches of equal or mixed lengths, one long stretch before short ones, or no order: **G**. Gain over A 3.6-29x, B 1.13-3.8x, C 1.07-2.8x, D 0.99-2.6x, E 1.17-5.3x, F 2.1-4.3x.
- size: about a thousand items; order: each stretch is longer, or each is shorter, than the one before: **C** (`rayon-034`). Gain over A 1.21-1.50x, B 1.01-1.07x, D 0.91-0.99x, E 0.97-1.15x, F 2.3-2.5x, G 0.98-1.27x.
- size: hundreds of thousands of items; order: up to a few hundred long stretches: **C** (`rayon-034`). Gain over A 1.29-28x, B 1.00-3.1x, D 0.93-1.00x, E 0.89-1.16x, F 2.0-3.1x, G 0.99-1.16x. Slower than E in "very uneven runs, 400000 items" (compiled for plain x86-64).
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 0.99-29x.

## Notes

- See the path `merge-runs-of-plain-numbers` if the borders of the sorted runs are known.
- See the path `linked-list-in-order` if the items hang in a linked list.
- Measured with whole numbers of 8 bytes and a cheap comparison. If a comparison is dear, the number of moves decides more.
- G is worth a test first: with a library sort that does not look for sorted stretches the result is another one.
- A merges the whole front again for each stretch: with thousands of short stretches its time grows with the square of the length.
- A to D merge two neighbours by copying only the shorter one aside, so they need room for half of the list. G can need room for as much as a second list.
- A large list without any order, or in thousands of short stretches, was not measured. With a thousand items and no order the library sort was the fastest.
