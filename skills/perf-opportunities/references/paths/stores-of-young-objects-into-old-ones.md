# Stores of young objects into old ones

Problem: A garbage collector with generations has to know which old objects refer to young ones, so each store of a reference may have to mark its place.

Search words: write barrier, generational, card table, remembered set

## Versions

- **A**: the place of the store and the target are both looked for in a list of address ranges, one after the other
- **B**: the same list, searched by halving
- **C** `dotnet-088`: a table with one byte for each region of 4 KB tells the generations of the place and of the target
- **D** `duckstation-099`: a table in two levels; the second level exists only for parts that need it
- **E**: the mark is always written, without any question. Not if a visit to a place that needs no mark is expensive.
- **F** `mgba-037`: the mark is read, and written only if it is not set. Not if a visit to a place that needs no mark is expensive.
- **G** `aeron-082` + `dotnet-088`: the store and all of its questions are left out if the same reference stands there already; else as C
- **H**: the table tells only that the target is not in the oldest generation; the place of the store is not looked up. Not if a visit to a place that needs no mark is expensive.

## Go straight to

- size: a heap of 4 MB, or one of 256 MB; hits: with 256 MB half of the targets are young, or most stores write the reference that is there: **E**. Gain over A 11-462x, B 7.8-22x, C 2.8-5.5x, D 3.8-11x, F 1.80-2.7x, G 2.9-6.3x, H 3.2-6.2x.
  - If a visit to a place that needs no mark is expensive: **C** (`dotnet-088`). Gain over A 2.8-130x, B 2.2-6.0x, D 1.14-3.4x, G 0.98-1.36x.

## Notes

- See the path `pointer-stores-reported-while-marking` if the collector marks while the program runs.
- See the path `mark-set-by-many-threads` if many threads set the same few marks.
- See the path `flags-of-changed-parts` if each store sets its mark, and the collecting of the marks counts too.
- See the path `places-in-old-pages-to-look-at-again` if every store is noted, and the form of the notes is open.
- See the path `links-of-consumed-nodes` if the program uses a collector and does not write one: a linked queue keeps dead nodes alive.
- G is right only if the mark was made when the reference was first stored, and if marks are not cleared while the reference still leads to a young object.
- Timed with one thread. When several threads write the same marks, F keeps the line of the cache shared; that was not timed.
- The visits of the later pass are not in the times. A to D and G mark only places that are needed. Of the marks of E and F about 14 to 37 of 100 were needed when 5 of 100 targets were young, and up to 63 of 100 when half were.
- G was not clearly ahead of C, not even when 9 of 10 stores wrote the reference that already stood there.
- With 256 MB, few young targets and few repeated stores, E was ahead of C in the build with AVX-512; without AVX2 the two changed their order between runs.
- Not exactly the same result: within extra marks: E, F and H mark places that need no mark, which a later pass visits for nothing.
