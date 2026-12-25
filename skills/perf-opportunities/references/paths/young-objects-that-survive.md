# Young objects that survive

Problem: Empty a full area for new objects: move the living ones, first to a spare area or directly to the area for old objects.

Search words: scavenge, nursery, young generation, copying collector

## Versions

- **A**: an object is copied to the spare area first and to the old area when it survives a second time
- **B**: every object that survives goes to the old area at once. Takes more memory.
- **C** `v8-169`: after a round in which many survived all survivors of the next round go to the old area at once
- **D** `v8-170`: a page of which 7 in 10 bytes live is handed over as a whole; other objects are copied. Not if the area for new objects cannot consist of separate pages.
- **E** `v8-169` + `v8-170`: both. Not if the area for new objects cannot consist of separate pages.
- **F** `v8-165`: data that is known to stay is made in the old area; the rest is copied as in A. Not if the program cannot say which data will stay.

## Go straight to

- rate: 1 object in 20 survives: **A**. Gain over B 0.94x, C 1.00x, D 1.04x, E 1.03-1.04x.
- rate: 9 objects in 10 stay, always or by turns, as when a program loads its data: **D** (`v8-170`). Gain over A 1.66-2.1x, B 1.27-1.54x, C 1.36-1.56x, E 0.98-1.02x.
  - If the area for new objects cannot consist of separate pages: **C** (`v8-169`). Gain over A 1.22-1.38x, B 0.93-0.99x.
- rate: half of the objects survive one round and die then: **B**. Gain over A 1.27-1.29x, C 1.26-1.28x, D 1.19-1.21x, E 1.20-1.22x.
  - If memory is tight: **A**. Gain over C 0.99-1.00x, D 0.94x, E 0.95x.
- shape: a few large results stay, the rest dies: **F** (`v8-165`). Gain over A 1.65-1.66x, B 1.31-1.32x, C 1.63-1.65x, D 1.36-1.37x, E 1.35-1.36x.
  - If the program cannot say which data will stay: **B**. Gain over A 1.26x, C 1.24-1.25x, D 1.03-1.04x, E 1.03x.
    - If memory is tight: **D** (`v8-170`). Gain over A 1.21x, C 1.20x, E 0.99-1.00x.
      - If the area for new objects cannot consist of separate pages: **A**. Gain over C 0.99x.
- use: dead data in the old area counts (fewest MB): **A**. Gain over B 1.18-49x, C 0.96-1.69x, D 1.19-15x, E 1.19-15x, F 1.03x.
- Anything else: **C** (`v8-169`), the best over all measured cases without special needs. Gain over A 1.00-1.38x.

## Notes

- See the path `size-of-the-young-area` if the size of the area is the question.
- Dead data in the old area was counted but not swept. A sweep costs time later, most of all in B.
- Links from old objects to new ones were not tracked. Every version needs a list of them.
