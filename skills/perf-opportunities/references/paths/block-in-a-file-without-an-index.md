# Block in a file without an index

Problem: Find the block with a given sample in a file of blocks of different sizes, each of which starts with the number of its first sample.

Search words: seek, interpolation search, flac

## Versions

- **A**: block after block is read from the front
- **B**: the range of bytes is halved until the block is found
- **C** `flac-006`: the place is estimated from the sample numbers and places of both limits, and each look gives a new limit
- **D** `flac-006`: the same, but aimed a little before the estimate, because a jump lands on the next block behind it
- **E** `flac-006`: aimed early; after 5 jumps every second jump halves the range
- **F** `rocksdb-014`: the estimate, but a halving step after each step that did not halve the range
- **G** `flac-006`: a table with a place for every 10 seconds, then the estimate between two entries. Not if there is no room or no time for a table of places.
- **H** `croaring-003`: steps that double from the last place, then halving

## Go straight to

- shape: even density, or blocks of different length spread over the whole file, or a file of a few blocks (fewest KB): **E** (`flac-006`). Gain over A 6.9-10645x, B 5.8-9.1x, C 1.34-2.2x, D 1.00-1.02x, F 2.8-5.7x, G 1.10-2.2x, H 5.0-11x.
- shape: the density drifts slowly along the file (fewest KB): **G** (`flac-006`). Gain over A 5671-5864x, B 5.9-6.4x, C 2.4-2.9x, D 2.2-2.8x, E 3.0-3.9x, F 4.0-5.1x, H 5.4-7.3x.
  - If there is no room or no time for a table of places: **D** (`flac-006`). Gain over A 2027-2682x, B 2.3-2.7x, C 1.04-1.09x, E 1.36-1.38x, F 1.82-1.84x, H 1.93-3.3x.
- shape: a long stretch of tiny blocks, then large ones (fewest KB): **F** (`rocksdb-014`). Gain over A 7.6-145x, B 1.33-1.84x, C 4.5-4.9x, D 3.5-3.6x, E 1.64-1.92x, G 3.6-3.7x, H 0.78-1.82x. Slower than H in "10 minutes of silence, then loud, up to 10 seconds from the last place: read" (compiled for plain x86-64).

## Notes

- Bytes and jumps were counted in a model, no time was measured. Reading from the front needs one jump but reads most of the file.
- After a long silent stretch plain estimates (`flac-006` without halving) can take more than 100 jumps.
- A jump has to find the next start of a block in the bytes behind it (B to H). Test what looks like a start: the same bytes can stand inside a block.
