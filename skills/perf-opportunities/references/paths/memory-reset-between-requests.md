# Memory reset between requests

Problem: Set a large private memory back to zero after each request, when only a part of its pages was written.

Search words: madvise, memset, dirty page, wasm

## Versions

- **A**: the whole range is given back to the system, which supplies zero pages at the next use
- **B**: the whole range is cleared by hand
- **C** `wasmtime-065`: the first 64 KB are cleared by hand, the rest is given back
- **D** `wasmtime-065`: the first 1 MB is cleared by hand, the rest is given back
- **E** `wasmtime-092`: the system lists the written pages, and only these are cleared
- **F**: each write sets a mark for its page; only marked pages are cleared. Not if the writes cannot be marked, for example because foreign code writes.
- **G** `jemalloc-126`: memory of up to 256 KB is cleared by hand, larger memory is given back
- **H** `mgba-209`: the memory is released and a new one is taken from the system. Not if the address of the memory must stay the same.

## Go straight to

- size: about 128 KB: **F**. Gain over A 40x, B 8.7-8.9x, C 17x, D 8.8-8.9x, E 23-24x, G 8.9-9.0x, H 44-45x.
  - If the writes cannot be marked, for example because foreign code writes: **B**. Gain over A 4.5-4.6x, C 1.91-1.97x, D 1.00x, E 2.6-2.7x, G 1.00-1.03x, H 5.0-5.1x.
- size: a few megabytes; shape: a small part of the pages written: **F**. Gain over A 25-122x, B 27-531x, C 25-97x, D 14-157x, E 14-49x, G 26-122x, H 26-146x.
  - If the writes cannot be marked, for example because foreign code writes: **E** (`wasmtime-092`). Gain over A 1.83-2.5x, B 1.94-11x, C 1.64-1.99x, D 0.81-3.2x, G 1.84-2.5x, H 1.84-3.0x. Slower than D in "4 MB, 60 pages written, mostly near the start, request and reset" (compiled with AVX-512).
- size: a few megabytes; shape: most pages written: **F**. Gain over A 16x, B 2.7x, C 16x, D 12x, E 10x, G 16x, H 16x.
  - If the writes cannot be marked, for example because foreign code writes: **B**. Gain over A 5.9-6.0x, C 5.9x, D 4.6x, E 3.8x, G 6.0x, H 5.9-6.0x.
- size: tens of megabytes; shape: a few written pages, close together: **F**. Gain over A 755-805x, B 4452-5148x, C 736-797x, D 778-833x, E 256-276x, G 759-808x, H 47-63x.
  - If the writes cannot be marked, for example because foreign code writes: **H** (`mgba-209`). Gain over A 12-17x, B 70-110x, C 12-17x, D 12-18x, E 4.0-5.9x, G 12-17x.
    - If the address of the memory must stay the same: **E** (`wasmtime-092`). Gain over A 2.9x, B 17-19x, C 2.9x, D 3.0x, G 2.9-3.0x.
- size: tens of megabytes; shape: written pages in many places: **F**. Gain over A 5.9-109x, B 6.6-491x, C 6.0-108x, D 5.8-91x, E 4.2-42x, G 5.9-110x, H 5.9-79x.
  - If the writes cannot be marked, for example because foreign code writes: **E** (`wasmtime-092`). Gain over A 1.42-2.6x, B 1.58-13x, C 1.44-2.6x, D 1.39-2.6x, G 1.41-2.6x, H 0.97-2.8x.
- Anything else: **E** (`wasmtime-092`), the best over all measured cases without special needs. Gain over A 1.42-2.9x.

## Notes

- See the path `memory-that-grows-in-small-steps` if the access rights of the memory take the time.
- The list of written pages needs support of the system, and the memory must be taken with that option. The times are from Windows.
- A write that misses its mark leaves data of one request for the next one: that is a hole in security, not only an error.
- Memory that is cleared by hand stays in use; memory that is given back does not. With many memories that wait for work, give them back.
