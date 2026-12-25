# Cache by identity with short lived objects

Problem: Results are kept in a cache of limited size under the number of their object, and many objects are made for one use only.

Search words: lru, admission, eviction, transient

## Versions

- **A** `lmdb-013`: every result is kept; when the cache is full, the eighth used longest ago leaves
- **B** `lmdb-013` + `skia-049`: objects made for one use carry a mark, their results are not kept. Not if nobody can say which objects are short-lived.
- **C** `lmdb-013` + `rocksdb-096`: a small table remembers numbers seen once; a result is kept only at the second request
- **D** `lmdb-013` + `fftw-011`: results of marked objects go into a table of their own that is emptied often. Not if nobody can say which objects are short-lived.

## Go straight to

- hits: no short-lived objects:
  - Compiled for plain x86-64: **A** (`lmdb-013`). Gain over B 1.00x, C 0.94x, D 0.98x.
  - Compiled with AVX-512 allowed: **C** (`lmdb-013` + `rocksdb-096`). Gain over A 1.10x, B 1.14x, D 1.13x.
- hits: 30 to 80 of 100 requests are for short-lived objects: **C** (`lmdb-013` + `rocksdb-096`). Gain over A 2.0-2.7x, B 0.95-1.13x, D 1.36-2.0x.
- hits: 30 of 100 are for short-lived objects, and half of the lasting ones carry the mark too: **B** (`lmdb-013` + `skia-049`). Gain over A 2.5-2.7x, C 1.23-1.37x, D 1.57-1.69x.
  - If nobody can say which objects are short-lived: **C** (`lmdb-013` + `rocksdb-096`). Gain over A 1.96-2.0x.
- Anything else: **C** (`lmdb-013` + `rocksdb-096`), the best over all measured cases without special needs. Gain over A 1.06-2.7x.

## Notes

- See the path `blocks-read-once-through-a-cache` if the short-lived entries come from scans over stored blocks.
- The number of an object must never be used again for another one while its result is in the cache, and an object that changes needs a new number.
