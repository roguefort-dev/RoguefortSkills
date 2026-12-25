# Counts of small keys in short calls

Problem: A function gets a short list of 16-bit numbers and says how many different ones there are and how often the most frequent one occurs.

Search words: distinct, mode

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

- size: about 8 numbers in a call: **H** (`luajit-020`). Gain over A 8.6-18x, B 4.2-5.5x, C 2.5-3.7x, D 95-143x, E 1.10-1.72x, F 1.12-1.76x, G 0.96-1.05x.
- size: about 60 numbers in a call or more; hits: only about a dozen different ones: **E** (`eigen-020`). Gain over A 1.93-8.0x, B 1.91-5.3x, C 3.3-4.6x, D 0.76-30x, F 0.99-1.02x, G 0.90-2.5x, H 0.91-2.4x. Slower than D in "400000 numbers in a call, 12 different: ns per number" (compiled for plain x86-64).
- size: about 60 to 1,000 numbers in a call; hits: drawn from hundreds of different ones or more: **H** (`luajit-020`). Gain over A 15-24x, B 4.6-8.2x, C 4.4-9.4x, D 2.9-34x, E 1.16-1.65x, F 1.15-1.67x, G 1.03-1.34x.
- size: 20,000 numbers in a call or more; hits: drawn from hundreds of different ones or more: **D** (`duckdb-001`). Gain over A 2.8-22x, B 2.7-8.2x, C 9.8-20x, E 1.25-1.80x, F 1.25-1.53x, G 1.30-1.79x, H 1.08-1.29x.
- Anything else: **H** (`luajit-020`), the best over all measured cases without special needs. Gain over A 1.24-24x.

## Notes

- See the path `counts-for-small-batches-of-blocks` if the counts themselves are read, for a table of any size.
- See the path `product-of-sparse-matrices` if rows of a matrix are added up instead of counted.
- The table takes 256 KB for each thread that calls the function.
- H: here 12 bits hold the call and 20 bits the count: the table must be cleared once in 4,095 calls, and a call may have at most about a million numbers.
- An empty list: C answers 1 and 1, the others 0 and 0. Test for it first.
