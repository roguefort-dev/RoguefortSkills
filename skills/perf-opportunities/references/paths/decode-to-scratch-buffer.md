# Decode to scratch buffer

Problem: Decode a message whose decoded length is not known and hand it over in one piece.

Search words: decompress, output buffer, size estimate

## Versions

- **A**: decoded piece by piece into a fixed buffer, each piece appended to a new growing list
- **B**: a message that fits is handed over as a view of the fixed buffer; only a longer one goes to a new list. Not if the message must be kept after the next one was decoded.
- **C** `envoy-072` + `duckdb-078`: fixed buffer, then a list that keeps its memory between messages. Not if the message must be kept after the next one was decoded.
- **D** `envoy-072` + `duckdb-078`: decoded directly into the free end of the kept list, which doubles when it is full. Not if the message must be kept after the next one was decoded.
- **E** `rocksdb-066`: the decoded length stands in front of the message: one list of that size, decoded into it. Not if the sender does not write the decoded length.

## Go straight to

- size: all messages fit the fixed buffer (up to about 15 KB): **B**. Gain over A 1.13-3.3x, C 1.05-1.46x, D 0.99-1.04x, E 1.12-2.8x.
  - If the message must be kept after the next one was decoded: **A**. Gain over E 0.80-0.99x. Slower than E in "50 to 200 bytes, ns per message" (compiled for plain x86-64).
- size: some or all messages are larger than the fixed buffer: **D** (`envoy-072` + `duckdb-078`). Gain over A 1.22-2.9x, B 1.14-2.9x, C 1.06-1.07x, E 1.08-1.54x.
  - If the message must be kept after the next one was decoded: **E** (`rocksdb-066`). Gain over A 1.10-1.89x.
    - If the sender does not write the decoded length: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `results-of-uneven-size-to-keep` if many results are made and each is kept for a while.
- Refuse a length above your limit before you ask for memory (E), and stop decoding above it in all versions.
- With E test that the message ends exactly at the length that was sent: a wrong length must be an error, not a cut message.
- The kept list stays as large as the largest message so far: give it back after an unusually large one.
