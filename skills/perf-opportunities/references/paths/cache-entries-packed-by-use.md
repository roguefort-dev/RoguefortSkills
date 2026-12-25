# Cache entries packed by use

Problem: Entries of a cache on disk are packed when they are stored, and the caller waits for it.

Search words: async, background, compress

## Versions

- **A**: every new entry is packed with the strongest setting while the caller waits
- **B** `duckstation-181`: a quick setting for every entry, for good
- **C** `duckstation-181` + `wasmtime-082`: quick first; after 8 uses a helper packs the entry again with the strongest setting. Not if no thread is idle beside the callers.
- **D** `duckstation-181` + `wasmtime-082` + `dragonfly-101`: the same, but at most 3 entries wait for the helper. Not if no thread is idle beside the callers.
- **E** `duckstation-181`: quick first, and a helper packs every entry again at once. Not if no thread is idle beside the callers.

## Go straight to

- use: the caller waits for a new entry: **B** (`duckstation-181`). Gain over A 64x, C 1.00x, D 1.00x, E 1.00x.
- use: the time of all callers together, new entries and uses: **B** (`duckstation-181`). Gain over A 5.9-46x, C 0.97-1.00x, D 0.97-1.00x, E 0.96-0.99x.
- Anything else: **B** (`duckstation-181`), the best over all measured cases without special needs. Gain over A 5.9-64x.

## Notes

- This is a counted model with assumed speeds for packing, unpacking and the disk.
- C to E save disk space, not time: E keeps the files as small as A, but packs also what is never used again; C and D pack only what is used often.
- The new file must take the place of the old one in one step.
- Not exactly the same result: within the size on disk: every version gives the same entry after unpacking.
