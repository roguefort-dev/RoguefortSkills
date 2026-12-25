# Rows of uneven length in threads

Problem: Share the rows of a packed table among threads, when the rows may differ in length.

Search words: csr, load balance, nonzero

## Versions

- **A**: the same number of rows for each thread; a remainder is spread
- **B**: the same number of rows for each thread, the last one also takes the whole remainder
- **C** `eigen-122`: the same number of rows, and one more for each of the first threads until the remainder is used up
- **D** `eigen-119`: equal shares of the items: the borders are searched in the array of row starts
- **E** `eigen-119`: the same, but each row counts as 4 items more than it has
- **F** `ffmpeg-222`: a shared counter hands out one row at a time
- **G** `ffmpeg-222`: a shared counter hands out 64 rows at a time
- **H** `highway-100`: each thread has its own range and counter, 16 rows at a time; when it is done it takes from the ranges of the others
- **I** `rayon-061`: one large piece for each thread; a piece is halved again only after it was stolen

## Go straight to

- shape: rows of nearly the same length: **A**. Gain over B 1.00-1.01x, C 0.99-1.00x, D 0.99-1.03x, E 1.00-1.03x, F 1.73-4.5x, G 0.85-1.05x, H 0.85-1.05x, I 0.85-1.72x. Slower than G in "4 threads, 100000 rows, alike" (compiled for plain x86-64), H in "4 threads, 100000 rows, alike" (compiled for plain x86-64), I in "4 threads, 100000 rows, alike" (compiled for plain x86-64).
- shape: only one to three equal rows for each thread: **A**. Gain over B 2.7-3.6x, C 0.98-1.01x, D 0.99-1.02x, E 0.99-1.02x, F 0.99-1.04x.
- shape: lengths differ (longer towards the end, a few long rows, or many empty ones): **E** (`eigen-119`). Gain over A 0.97-7.1x, B 1.00-7.1x, C 0.95-7.1x, D 0.91-1.18x, F 3.3-7.8x, G 0.89-2.1x, H 0.89-1.28x, I 0.90-4.5x. Slower than G in "8 threads, 100000 rows, longer towards the end" (compiled with AVX-512), H in "4 threads, 2000 rows, longer towards the end" (compiled with AVX-512).
- shape: one row holds about half of all items: **A**. Gain over B 1.00x, C 1.00-1.01x, D 0.97-1.15x, E 0.97-1.15x, F 1.00-1.09x, G 0.85-0.97x, H 0.88-0.98x, I 0.88-1.00x. Slower than G in "4 threads, 100000 rows, one with half of all" (compiled with AVX-512), H in "4 threads, 100000 rows, one with half of all" (compiled for plain x86-64), I in "4 threads, 100000 rows, one with half of all" (compiled with AVX-512).
- Anything else: **E** (`eigen-119`), the best over all measured cases without special needs. Gain over A 0.87-7.1x. Slower than A in "4 threads, 2000 rows, one with half of all" (compiled for plain x86-64).

## Notes

- See the path `rows-of-a-triangle-in-threads` if each row is longer than the one before by a fixed amount, as in a triangle.
- `eigen-119` needs the running total of the row lengths, which a packed table has as its row starts; without it a shared counter needs no preparation.
- No version splits a row: if one row holds half of all items, the thread that gets it decides the time.
- The times are for threads that already wait in a loop; if they have to be started or woken first, small tables gain less.
