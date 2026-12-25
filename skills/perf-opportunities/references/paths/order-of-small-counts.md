# Order of small counts

Problem: Put candidates in the order of a small whole number (a count below 128 or 512), equal ones in table order; often only the first few are used.

Search words: counting sort, bucket sort, hamming

## Versions

- **A**: a sort by comparison
- **B**: a counting sort with a counter for each possible number
- **C** `astcenc-013`: the numbers are halved first, since they are all even; then the counting sort
- **D** `astcenc-013`: the halved numbers are also stored in bytes before the counting sort
- **E** `libdeflate-004`: a counter for each small number, the large ones sorted by comparison
- **F** `highway-006`: number and place are joined in one integer, and those are sorted
- **G** `faiss-022`: a counting sort in place: each item goes round its cycle
- **H** `highway-006`: joined integers; the first few are selected, and only those are sorted
- **I** `faiss-006`: a short list for each number; once enough smaller ones are there, larger numbers are refused
- **J**: a counter for each number tells where the wanted few end; only smaller ones are placed

## Go straight to

- use: the whole order is wanted: **D** (`astcenc-013`). Gain over A 3.4-15x, B 0.94-2.4x, C 0.93-1.25x, E 1.24-13x, F 2.2-9.5x, G 2.2-5.0x.
- use: the first 8 of about 1,000 are wanted: **J**. Gain over A 4.8-23x, B 1.52-2.2x, C 1.47-2.2x, D 1.45-1.88x, H 1.43-2.0x, I 0.81-1.34x. Slower than I in "keys below 128, first 8 of 1024, nearly all large: ns per candidate" (compiled for plain x86-64).
- use: the first 64 of about 1,000 or more are wanted: **D** (`astcenc-013`). Gain over A 3.4-15x, B 0.94-1.37x, C 0.93-1.24x, H 1.22-2.8x, I 1.51-4.1x, J 0.89-2.4x. Slower than J in "keys below 128, first 64 of 1024, around a middle: ns per candidate" (compiled for plain x86-64).
- Anything else: **D** (`astcenc-013`), the best over all measured cases without special needs. Gain over A 3.3-15x.

## Notes

- See the path `best-hits-by-score-and-number` if the score has a large range.
- C, D, G, I and J halve the numbers, which works because these are all even; in general map the numbers that occur to 0, 1, 2 ... first.
