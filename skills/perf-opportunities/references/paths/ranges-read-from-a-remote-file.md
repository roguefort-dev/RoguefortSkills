# Ranges read from a remote file

Problem: Read many known parts of a file from a store that answers slowly (requests over a network).

Search words: coalesce, range request, object store, parquet, vectored

## Versions

- **A**: one request for each part
- **B** `rocksdb-140`: parts that touch each other are joined into one request
- **C** `rocksdb-140`: parts are joined across gaps of up to 100 KB
- **D** `rocksdb-140`: parts are joined across gaps of up to 512 KB
- **E** `rocksdb-140`: parts are joined across gaps of up to 3 MB
- **F** `rocksdb-140`: parts are joined across gaps of up to 512 KB, but no request gets larger than 8 MB, so that several run at once
- **G**: the file is read in whole blocks of 8 MB
- **H** `rocksdb-143`: blocks of 8 MB, cut at the first and last wanted byte; blocks without a wanted byte are left out

## Go straight to

- shape: parts that touch each other: **B** (`rocksdb-140`). Gain over A 1.19-3.4x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 3.4-5.8x, H 1.09-1.24x.
- shape: parts with gaps between them; use: about 30 ms to the first byte: **F** (`rocksdb-140`). Gain over A 1.00-10x, B 1.00-10x, C 1.00-3.8x, D 1.00-3.4x, E 0.83-3.4x, G 1.00-14x, H 0.82-1.42x. Slower than E in "ranges known: 200 pages of 8 KB, gaps up to 4 MB, 30 ms to the first byte: time in the model", H in "ranges known: 200 pages of 8 KB, gaps up to 4 MB, 30 ms to the first byte: time in the model".
- shape: parts with gaps between them; use: about 1 ms to the first byte: **A**. Gain over B 1.00x, C 0.82-5.9x, D 1.00-8.0x, E 1.00-20x, F 1.00-3.1x, G 1.40-35x, H 1.14-14x. Slower than C in "ranges known: 200 pages of 8 KB, gaps up to 200 KB, 1 ms to the first byte: time in the model".
- Anything else: **F** (`rocksdb-140`), the best over all measured cases without special needs. Gain over A 0.32-10x. Slower than A in "ranges known: 200 pages of 8 KB, gaps up to 200 KB, 1 ms to the first byte: time in the model".

## Notes

- See the path `parts-of-a-remote-file-with-an-index` if the places of the parts must first be read from the end of the file.
- See the path `pages-missing-in-a-cache` if some of the parts are in a cache already.
- See the path `columns-joined-by-chance-of-use` if some parts are needed only when a filter lets a row pass.
- See the path `reads-a-decoder-will-make` if a decoder asks for the parts one by one.
- Nothing was timed: the times are worked out. Assumed: a request waits 30 ms, or 1 ms, for its first byte and then gets 100 MB in a second; 8 requests run at once. Put in your own wait and speed: a gap is worth reading if that takes less time than the wait for one more request.
- Where a store takes money for each request or each byte, count these too: joined parts mean fewer requests and more bytes.
