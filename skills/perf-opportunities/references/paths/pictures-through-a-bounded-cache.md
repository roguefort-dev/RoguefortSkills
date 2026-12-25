# Pictures through a bounded cache

Problem: Draw items whose finished pictures are kept in a cache with a limit in bytes.

Search words: glyph cache, lru, eviction, texture atlas, sprite

## Versions

- **A**: every picture goes into the cache; if there is no room, the cache is emptied
- **B** `skia-046`: pictures above a fixed size are made in a buffer that is used again and do not touch the cache; the cache is emptied when it is full. Not if the size of a picture is not known before it is made.
- **C** `mesen2-104`: every picture goes into the cache; the ones used longest ago are dropped until there is room, by a linked list in the order of use
- **D** `mesen2-104` + `skia-046`: large pictures pass by, and the ones used longest ago are dropped. Not if the size of a picture is not known before it is made.
- **E** `lmdb-013`: if there is no room, all entries are sorted by their last use and an eighth of the bytes is dropped
- **F** `lmdb-013` + `skia-046`: large pictures pass by, and an eighth is dropped if there is no room. Not if the size of a picture is not known before it is made.

## Go straight to

- shape: only small pictures: **C** (`mesen2-104`). Gain over A 1.07-1.20x, E 1.45-1.78x.
- shape: a few large pictures among small ones; hits: a large one hardly ever comes back while it is kept: **B** (`skia-046`). Gain over A 1.05-1.25x, C 1.04-1.37x, D 0.96-0.99x, E 1.35-1.92x, F 1.07-1.35x.
  - If the size of a picture is not known before it is made: **A**. Gain over C 1.00-1.13x, E 1.21-1.67x.
- shape: a few large pictures among small ones; hits: the same large ones come back again and again: **C** (`mesen2-104`). Gain over A 1.16-1.31x, B 6.2-11x, D 5.5-11x, E 1.35-1.58x, F 6.5-12x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Large means here 16 to 60 KB in a cache of 1 MB, and the limit for passing by is 4 KB.
- The more it costs to make a picture, the more the versions that drop the oldest gain, since they make the fewest bytes again.
- With only small pictures B, D and F run the same code as A, C and E, so they have no times there.
- A picture that is larger than the whole cache must always pass by: C would look for more to drop and never end.
