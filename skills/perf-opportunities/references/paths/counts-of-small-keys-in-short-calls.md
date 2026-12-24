# Counts of small keys in short calls

Problem: A function gets a short list of 16-bit numbers and says how many different ones there are and how often the most frequent one occurs.

## Versions

- **A**: a new hash map in each call
- **B**: one hash map, cleared in each call
- **C**: a sorted copy of the numbers, equal neighbours counted
- **D** `duckdb-001`: a table with 65,536 counters, cleared in each call
- **E** `eigen-020`: the table stays; numbers seen for the first time go on a list, and their counters are set back at the end
- **F** `eigen-020` + `eigen-021`: the same, but the whole table is cleared if very many were seen
- **G**: the table stays; at the end the input is walked again to set its counters back
- **H** `luajit-020`: the table stays; each counter also holds the number of the call, and an old number counts as zero

## Go straight to

- size: about 8 numbers in a call: **H** (`luajit-020`). Gain over A 8.9-20x, B 4.2-6.1x, C 2.3-3.5x, D 87-142x, E 1.16-1.68x, F 1.09-1.71x, G 0.97-1.06x.
- size: about 60 numbers in a call or more; hits: only about a dozen different ones: **E** (`eigen-020`). Gain over A 7.5-11x, B 7.4-7.9x, C 3.3-4.5x, D 0.75-31x, F 1.00x, G 0.92-2.5x, H 0.91-2.4x. Slower than D in "400000 numbers in a call, 12 different: ns per number" (compiled for plain x86-64).
- size: about 60 to 1,000 numbers in a call; hits: drawn from hundreds of different ones or more: **H** (`luajit-020`). Gain over A 20-28x, B 7.4-14x, C 4.4-9.1x, D 2.8-34x, E 1.15-1.66x, F 1.16-1.65x, G 1.05-1.34x.
- size: 20,000 numbers in a call or more; hits: drawn from hundreds of different ones or more: **D** (`duckdb-001`). Gain over A 11-30x, B 10-18x, C 9.8-19x, E 1.24-1.81x, F 1.24-1.52x, G 1.29-1.77x, H 1.07-1.28x.
- Anything else: **H** (`luajit-020`), the best over all measured cases without special needs.

## Notes

- See the path `counts-for-small-batches-of-blocks` if the counts themselves are read, for a table of any size.
- The table takes 256 KB for each thread that calls the function.
- H: here 12 bits hold the call and 20 bits the count: the table must be cleared once in 4,095 calls, and a call may have at most about a million numbers.
- An empty list: C answers 1 and 1, the others 0 and 0. Test for it first.
