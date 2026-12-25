# Answers spread until nothing changes

Problem: Each entry of a table is won if one of its successors is won; find all won entries, beginning with a few known ones.

Search words: fixpoint, worklist, propagation, retrograde

## Versions

- **A**: the table is swept from front to back until nothing changes; the known entries stand at the end
- **B**: the same with entries numbered in no order
- **C** `stockfish-023`: the same table, swept from back to front. Not if nothing is known about where the known entries lie.
- **D** `stockfish-023`: the entries are numbered from the known ones outwards, then swept from front to back. Not if nothing is known about where the known entries lie. Needs a storage order of its own.
- **E** `box2d-001`: every entry stands behind all those it depends on; one single sweep. Not if some entries depend on each other in a circle, or no complete order is known. Not if nothing is known about where the known entries lie. Needs a storage order of its own.
- **F** `ffmpeg-022`: a list of the entries just won; from each one to its predecessors; the known entries at the end of the table. Not if the lists of predecessors would have to be made first. Takes more memory.
- **G** `ffmpeg-022`: the same with entries numbered in no order. Not if the lists of predecessors would have to be made first. Takes more memory.
- **H** `ffmpeg-022`: the same, the time to make the lists of predecessors included. Takes more memory.

## Go straight to

- size: any: **E** (`box2d-001`). Gain over A 25-30x, B 41-49x, C 1.33-1.67x, D 1.37-1.64x, F 11-15x, G 15-22x, H 15-29x.
  - If some entries depend on each other in a circle, or no complete order is known: **C** (`stockfish-023`). Gain over A 17-19x, B 28-31x, D 0.94-1.03x, F 7.7-9.3x, G 11-14x, H 10-19x.
    - If nothing is known about where the known entries lie: **F** (`ffmpeg-022`). Gain over A 1.98-2.4x, B 3.3-3.7x, G 1.37-1.49x, H 1.36-2.0x.
      - If the lists of predecessors would have to be made first: **H** (`ffmpeg-022`). Gain over A 0.99-1.78x, B 1.65-2.7x.
        - If memory is tight: **A**. Gain over B 1.51-1.69x.

## Notes

- See the path `cheapest-form-of-shared-values` if each entry has a cost made from the costs of others (a sum, or the lowest).
- See the path `facts-spread-over-a-flow-graph` if a fact is more than yes or no and is joined where paths meet.
- See the path `functions-that-call-a-marked-function` if a mark goes backwards along the calls of functions.
- See the path `passes-repeated-until-nothing-changes` if whole passes over a program are repeated, not single values.
- See the path `values-needed-behind-a-block` if a set of values travels along the edges and not only a yes.
- See the path `nodes-visited-until-stable` if the value of a node can change several times.
- The order must be there already: the time to find it is not in the figures for C, D and E.
- This holds for answers that only change in one direction (from "not known" to "won"). If an answer can be taken back, the order of the sweeps may change the result.
- Successors were four numbers in the entry itself. If working out the successors is dear, the list (F to H) gains more.
