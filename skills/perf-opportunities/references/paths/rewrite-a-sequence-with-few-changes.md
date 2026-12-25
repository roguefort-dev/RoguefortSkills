# Rewrite a sequence with few changes

Problem: Go through a sequence of records and replace those that pass a filter by none, one or several others.

Search words: splice, in-place, flat map

## Versions

- **A**: each record is tested and appended to a second list, which tests its room each time
- **B** `meshopt-086`: room for the largest possible output is made first; the records are written without a test
- **C** `curl-088`: the loop looks for the next record that passes and copies all records before it as one block
- **D** `curl-088` + `dolphin-163`: the same, with the fields of the filter in local variables
- **E** `embree-068`: the output is written over the part of the input that has been read, record by record; a second list is used only once the output grows past the read position. Not if the input is still needed afterwards.
- **F** `embree-068` + `curl-088`: the same, but the records between two hits are moved as one block. Not if the input is still needed afterwards.
- **G** `embree-013`: the whole input is tested first and copied as one block if nothing passes; else as D

## Go straight to

- rate: at most 1 in 100 records passes: **F** (`embree-068` + `curl-088`). Gain over A 1.20-2.1x, B 0.88-1.60x, C 0.93-1.55x, D 0.91-1.56x, E 1.11-2.1x, G 0.95-1.55x. Slower than B in "1 in 100, by two; 3000 records, ns per record" (compiled with AVX-512).
  - If the input is still needed afterwards:
    - Compiled for plain x86-64: **C** (`curl-088`). Gain over A 1.09-1.78x, B 0.88-1.35x, D 0.98-1.00x, G 0.95-1.06x. Slower than B in "nothing passes; 200000 records, ns per record" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **B** (`meshopt-086`). Gain over A 1.25-1.54x, C 0.99-1.39x, D 1.00-1.39x, G 0.99-1.38x.
- rate: 1 in 5 records passes; size: sequences of about 30 records: **E** (`embree-068`). Gain over A 1.49-1.96x, B 0.79-1.34x, C 1.20-1.47x, D 1.14-1.43x, F 0.98-2.2x, G 1.75-2.3x. Slower than B in "1 in 5, by none; 30 records, ns per record" (compiled with AVX-512).
  - If the input is still needed afterwards: **B** (`meshopt-086`). Gain over A 1.35-2.2x, C 1.03-1.79x, D 1.00-1.76x, G 1.52-2.9x.
- rate: 1 in 5 records passes; size: 3,000 records or more: **B** (`meshopt-086`). Gain over A 1.09-1.33x, C 1.02-1.26x, D 1.00-1.24x, E 0.91-1.31x, F 0.94-1.23x, G 1.00-1.23x.
- rate: nearly all records pass; shape: each one is replaced by one: **B** (`meshopt-086`). Gain over A 1.16-1.32x, C 1.46-1.72x, D 1.43-1.68x, E 0.96-1.30x, F 1.37-1.77x, G 1.46-1.90x.
- Anything else: **B** (`meshopt-086`), the best over all measured cases without special needs. Gain over A 1.09-2.2x.

## Notes

- See the path `stream-with-few-changed-places` if some places of a text get new values.
- B needs a true upper bound for the output, here two records for each one. Without it the writes run past the end.
- With E and F the input is lost if the work is stopped halfway.
- Records of 20 bytes were measured, in sequences of 30 to 200,000.
- Write the replacements as single values, one after the other. When they went through a small array and a loop or a block copy, most versions took much longer with nearly all records passing, and A was then faster than B in the build with AVX-512.
- With 1 in 5 records passing and 30 records in a sequence, the time of the same version differed by up to twice between two runs. E was among the fastest in all of them.
