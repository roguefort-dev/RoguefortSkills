# Pages missing in a cache

Problem: Read a range of pages through a cache, where some pages are there and the others must come from the disk.

Search words: buffer pool, coalesce, read-ahead, vectored, block cache

## Versions

- **A**: one request to the disk for each missing page
- **B** `rocksdb-140`: one request for each run of missing pages; the pages are copied out of the block
- **C** `rocksdb-140`: the same, but the pages stay parts of the block that was read. Takes more memory.
- **D** `rocksdb-140` + `rocksdb-143`: runs with at most 2 cached pages between them become one request
- **E** `rocksdb-140` + `rocksdb-143`: runs with at most 8 cached pages between them become one request

## Go straight to

- hits: no page is cached: **B** (`rocksdb-140`). Gain over A 6.2-7.0x, C 0.94-1.00x, D 1.01-1.05x, E 1.02-1.03x.
- hits: single cached pages lie between the missing ones: **D** (`rocksdb-140` + `rocksdb-143`). Gain over A 5.9-6.1x, B 6.0x, C 6.3x, E 0.98-1.06x.
- hits: all pages but one are cached: **A**. Gain over B 0.99-1.01x, C 1.00-1.02x, D 0.99-1.02x, E 0.96-1.02x.
- hits: runs of about eight cached and eight missing pages: **E** (`rocksdb-140` + `rocksdb-143`). Gain over A 3.7-4.0x, B 1.26-1.35x, C 1.26-1.34x, D 1.15-1.23x.
- Anything else: **E** (`rocksdb-140` + `rocksdb-143`), the best over all measured cases without special needs. Gain over A 0.99-6.8x.

## Notes

- See the path `blocks-in-a-row-from-a-file` if nothing is cached and one block follows the other.
- See the path `reads-a-decoder-will-make` if the wanted parts are not pages in a row.
- See the path `ranges-read-from-a-remote-file` if nothing is in a cache and the wanted parts have gaps between them.
- Reading over cached pages costs up to twice the bytes. It pays while a request costs more than the bytes in the gap: measure both on your disk.
- Pages that stay parts of the block keep the whole block in memory until the last one is dropped.
- Keep the page from the cache if it was changed there; the copy from the disk is older.
- Measured with ranges of 32 pages of 4 KB and one request after the other. A disk that gets many requests at the same time should lose less by small ones; that was not measured.
