# Names same as last time

Problem: A source sends a list of names with values again and again; count which names came and which vanished since the last time.

Search words: staleness, mark, diff, scrape

## Versions

- **A**: a set with own copies of the last names, a set of the new ones, both compared
- **B**: the last text is kept, and two sets that point into the texts are built each time
- **C** `kafka-071`: the names are compared in order first; sets only if one differs
- **D** `kafka-071`: the same, and what is equal at both ends of the lists stays out of the sets
- **E** `victoriametrics-065`: the last text is kept compressed, unpacked for the two sets
- **F** `kafka-071` + `victoriametrics-065`: compressed text, names compared in order first
- **G** `box2d-014`: a sorted list of the hashes of the names; two lists are merged. Not if the vanished names themselves are wanted and not only their number.
- **H** `kafka-071` + `box2d-014`: one sum of all hashes is compared first, the sorted lists only if it differs. Not if the vanished names themselves are wanted and not only their number.

## Go straight to

- hits: the same names each time, in the same or another order; use: speed counts: **H** (`kafka-071` + `box2d-014`). Gain over A 2.8-3.5x, B 3.4-3.8x, C 1.90-3.7x, D 1.97-3.1x, E 5.4-7.4x, F 3.8-7.0x, G 1.07-1.24x.
  - If the vanished names themselves are wanted and not only their number: **D** (`kafka-071`). Gain over A 0.94-1.74x, B 1.08-1.91x, C 0.96-1.25x, E 1.73-3.6x, F 1.70-2.7x.
- hits: some names come or vanish each time; use: speed counts: **G** (`box2d-014`). Gain over A 2.3-2.7x, B 2.8-3.1x, C 2.8-3.7x, D 2.4-2.8x, E 4.5-5.6x, F 4.7-6.5x, H 0.99-1.05x.
  - If the vanished names themselves are wanted and not only their number: **A**. Gain over B 1.08-1.24x, C 1.07-1.58x, D 0.90-1.12x, E 1.77-2.3x, F 1.74-2.7x.
- use: the memory kept between two times counts (fewest bytes): **G** (`box2d-014`). Gain over A 12-13x, B 8.3-8.7x, C 8.3-8.7x, D 8.3-8.7x, E 2.2-2.5x, F 2.2-2.5x, H 1.00x.
  - If the vanished names themselves are wanted and not only their number: **E** (`victoriametrics-065`). Gain over A 4.8-5.9x, B 3.4-3.9x, C 3.4-3.9x, D 3.4-3.9x, F 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `descriptions-compared-again-and-again` if it is enough to know whether two lists differ.
- D, G and H need lists in which no name comes twice; otherwise they count it more than once.
- Not exactly the same result: within the risk that two different names have the same 64-bit hash (G and H).
