# Items of a source into one array

Problem: Collect all items of a source, seen only through "give me the next one", in one array of the right size.

Search words: size hint, iterator

## Versions

- **A**: an array that doubles, then a copy of the right size
- **B**: an array that doubles, cut to size in place
- **C** `brotli-072`: blocks of growing size, joined once at the end
- **D** `rayon-001` + `brotli-072`: the source is asked for its size; if it knows, one array of that size is filled item by item, else blocks
- **E** `rayon-001` + `brotli-072`: the same, but the source fills the whole array itself
- **F** `dotnet-132` + `rayon-001` + `brotli-072`: a source that is an array is copied at once, else as E
- **G** `tokio-043`: room for the largest number the source may give, cut afterwards. Takes more memory.
- **H** `duckdb-084`: one run counts, a second run writes. Not if the source can be read only once.

## Go straight to

- shape: an array, or an array whose items are changed one by one: **E** (`rayon-001` + `brotli-072`). Gain over A 1.28-17x, B 1.38-15x, C 1.02-14x, D 0.97-15x, F 0.94-1.22x, G 0.94-13x, H 1.53-26x.
- shape: a source that does not know its size (a filter, a generator): **C** (`brotli-072`). Gain over A 1.00-1.34x, B 0.84-1.39x, D 0.98-1.05x, E 0.97-1.04x, F 0.97-1.04x, G 0.88-1.35x, H 1.08-1.92x. Slower than B in "a generator, 1000000 items" (compiled with AVX-512), G in "60% of an array, 1000000 items" (compiled with AVX-512).
- Anything else: **E** (`rayon-001` + `brotli-072`), the best over all measured cases without special needs. Gain over A 1.01-17x.

## Notes

- See the path `chunks-of-items-from-a-source` if the caller wants chunks of a given size.
- D, E and F trust the size that the source gives: it must be exact.
