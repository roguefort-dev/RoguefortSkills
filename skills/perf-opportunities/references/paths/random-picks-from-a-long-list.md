# Random picks from a long list

Problem: Read 16 random records of a long list for each pixel of a picture.

Search words: noise, tile, ray, cache miss, coherence

## Versions

- **A**: each pick reads the record at a random place of the whole list
- **B**: the 16 places of a pixel are drawn first and fetched ahead, then read
- **C** `bevy-153`: for each picture 128 tiles with 1,024 random records each are copied; every block of 8 x 8 pixels picks from one tile. Not if pixels next to each other must not share their picks.
- **D** `bevy-153`: the same tiles hold only the numbers of the records, and the records are read from the list. Not if pixels next to each other must not share their picks.

## Go straight to

- size: a list that fits in the first cache (32 KB): **A**. Gain over B 1.31-1.45x, C 1.11-1.18x, D 1.05-1.15x.
- size: a list of a few megabytes: **C** (`bevy-153`). Gain over A 1.05-1.15x, B 1.25-1.42x, D 1.26-1.42x.
  - If pixels next to each other must not share their picks: **A**. Gain over B 1.08-1.35x.
- size: a list far larger than the caches: **C** (`bevy-153`). Gain over A 3.6-5.1x, B 3.3-4.1x, D 2.3-2.5x.
  - If pixels next to each other must not share their picks:
    - Compiled for plain x86-64: **B**. Gain over A 1.55x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.14x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `evenly-spread-points-scrambled` if the picks are points of an even pattern.
- With tiles, neighbouring pixels see the same records. If pixels are averaged afterwards, about twice the picks are needed for the same noise in a block, so only the gain with a very long list is left.
- The tiles must be filled anew for each picture; that time is included. The tiles of copied records take 4 MB here, those of numbers half a megabyte.
- Not exactly the same result: within the choice of the records.
