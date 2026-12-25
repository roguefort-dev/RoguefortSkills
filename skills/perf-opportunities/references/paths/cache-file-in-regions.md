# Cache file in regions

Problem: A cache file of some GB on a disk holds pieces of 64 KB to 8 MB; choose what leaves when a new piece comes.

Search words: eviction, lru

## Versions

- **A**: an exact order of use and a list of holes; the oldest pieces leave until a hole is large enough
- **B**: regions of 16 MB are filled one after the other; the one that was read longest ago is cleared
- **C** `embree-026`: the same regions, cleared in turn
- **D** `velox-070`: the region with the lowest count of reads is cleared; all counts fade from time to time; a new region starts at 0
- **E** `velox-070`: the same, a new region starts with the average count

## Go straight to

- hits: the same pieces stay popular; use: few bytes shall come from far away (lowest share): **D** (`velox-070`). Gain over A 1.00-1.02x, B 1.03-1.05x, C 1.10-1.12x, E 1.07-1.09x.
- hits: popular pieces change slowly; use: few bytes shall come from far away (lowest share): **A**. Gain over B 1.03x, C 1.06x, D 1.70x, E 1.05-1.06x.
- hits: popular pieces and a long scan; use: few bytes shall come from far away (lowest share): **D** (`velox-070`). Gain over A 1.00-1.02x, B 1.01-1.03x, C 1.07-1.08x, E 1.04-1.07x.
- hits: all pieces are asked for alike; use: few bytes shall come from far away (lowest share): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x.
- hits: any; use: few writes shall begin elsewhere on the disk (lowest share): **C** (`embree-026`). Gain over A 1145-1175x, B 254-262x, D 188-266x, E 254-262x.

## Notes

- See the path `results-stored-in-a-full-cache` if each entry is a file of its own.
- These are counted shares, not times.
- B to E keep one record for each region instead of one for each piece and hole.
- With counts that start at 0 a new region is cleared at once when popular pieces change.
- Not exactly the same result: within which pieces are still there.
