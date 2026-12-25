# Phases over nested parts of a table

Problem: Several phases loop over nested parts of one table.

Search words: entity, loop fusion

## Versions

- **A**: each phase tests every entry for its level
- **B**: the levels in an array of their own, 16 tested at a time
- **C** `libvips-064`: a list of entries for each phase
- **D** `entt-049`: a packed table for each phase. Takes more memory.
- **E** `astcenc-074`: the table sorted by level, so each part is the start of it. Needs a storage order of its own.

## Go straight to

- shape: parts nested in each other: **E** (`astcenc-074`). Gain over A 1.32-9.2x, B 1.43-2.4x, C 0.84-1.53x, D 0.95-1.37x. Slower than C in "256 entries, first levels rare, phase 0: ns per phase" (compiled for plain x86-64).
  - If the storage order is given: **D** (`entt-049`). Gain over A 1.33-8.5x, B 1.42-2.2x, C 0.81-1.52x. Slower than C in "256 entries, first levels rare, phase 0: ns per phase" (compiled with AVX-512).
    - If memory is tight: **C** (`libvips-064`). Gain over A 1.03-7.3x, B 1.15-2.3x.

## Notes

- See the path `table-ordered-by-level` for making that order.
- When the parts are not nested, a packed table for each phase (`entt-049`) is as fast as the sorted table but takes the memory once for each phase.
- Sums of real numbers can differ in the last digits in E, because the order is another one.
- C, D and E hold only while the levels stay the same; in D a changed entry must be changed in every table.
- B needs a loop of its own for the entries behind the last 16.
- Not exactly the same result: within the order in which a phase meets its entries: E sorts them by level.
