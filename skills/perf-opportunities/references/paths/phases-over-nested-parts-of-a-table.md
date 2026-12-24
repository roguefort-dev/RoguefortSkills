# Phases over nested parts of a table

Problem: Several phases loop over nested parts of one table.

## Versions

- **A**: each phase tests every entry for its level
- **B**: the levels in an array of their own, 16 tested at a time
- **C** `libvips-064`: a list of entries for each phase
- **D** `entt-049`: a packed table for each phase
- **E** `astcenc-074`: the table sorted by level, so each part is the start of it
- **F**: (making the order) a sort by level
- **G** `astcenc-074`: (making the order) a pass for each level
- **H** `astcenc-074`: (making the order) places counted, then filled
- **I** `filament-002`: (making the order) a partition for each border
- **J** `embree-012`: (making the order) entries set aside for one phase only

## Go straight to

- parts nested in each other: **E** (`astcenc-074`). Faster than A 1.32-9.0x, B 1.44-2.4x, C 0.86-1.53x, D 0.95-1.3x. Slower in some cases than C (most in "256 entries, first levels rare, phase 0", plain x86-64).
- making the order, build with AVX2 or better: **G** (`astcenc-074`). Faster than F 2.5-8.4x, H 0.96-1.67x, I 1.31-2.8x.
- making the order for one phase only: **J** (`embree-012`). Faster than F 3.4-13x, G 1.17-1.68x, H 1.47-3.8x, I 1.24-1.63x.

## Notes

- When the parts are not nested, a packed table for each phase (`entt-049`) is as fast as the sorted table but takes the memory once for each phase.
