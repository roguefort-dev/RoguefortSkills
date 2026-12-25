# Slot for a word in a match table

Problem: Work out where a compressor looks up the next bytes in its table of earlier positions.

Search words: hash function, multiply-shift, lz4, crc, match finder

## Versions

- **A** `zlibng-031`: four bytes times a constant, shifted right by an amount that depends on the size of the table
- **B** `zlibng-031`: the same product, a constant shift, then a mask for the size
- **C** `zlibng-031`: the same, but the mask leaves an offset in bytes, so that nothing is scaled
- **D** `abseil-085`: the checksum instruction on four bytes, then a mask. Not if the processor lacks the checksum instruction (SSE4.2).
- **E** `abseil-085`: the same, the mask leaves an offset in bytes. Not if the processor lacks the checksum instruction (SSE4.2).
- **F** `lz4-002`: five bytes of a 64-bit load times a constant, shifted by the size of the table
- **G** `lz4-002` + `brotli-054`: five bytes, cut out by a constant that was shifted beforehand; constant shift, then a mask in bytes

## Go straight to

- shape: text, or records with repeated fields; use: speed counts: **F** (`lz4-002`). Gain over A 1.08-1.35x, B 1.13-1.37x, C 1.08-1.35x, D 1.07-1.32x, E 1.05-1.31x, G 0.98-1.02x.
- shape: random data, long runs or short periods; use: speed counts: **A** (`zlibng-031`). Gain over B 0.97-1.05x, C 0.97-1.02x, D 0.96-1.13x, E 0.94-1.03x, F 0.97-1.11x, G 0.97-1.04x.
- shape: text; use: the size of the output counts (fewest percent): **A** (`zlibng-031`). Gain over B 1.00x, C 1.00x, D 0.99-1.00x, E 1.00x, F 1.01-1.03x, G 1.01-1.03x.
- shape: records with repeated fields; use: the size of the output counts (fewest percent): **F** (`lz4-002`). Gain over A 1.01-1.03x, B 1.01-1.03x, C 1.01-1.03x, D 1.01-1.03x, E 1.00-1.03x, G 1.00x.
- Anything else: **A** (`zlibng-031`), the best over all measured cases without special needs.

## Notes

- See the path `search-that-finds-few-matches` for the step to the next place after a try without success.
- See the path `table-of-recent-positions` if what the table holds is open.
- F and G miss matches of exactly four bytes.
- F and G load 8 bytes: there must be room to read behind the last place.
- None of these is safe against input that is made to collide; here that costs matches, not correctness.
- The constant shift of B, C and G leaves the bits for 16,384 slots: a larger table needs a smaller shift.
- Not exactly the same result: within the size of the output: every output unpacks to the input, but the matches that are found differ.
