# References copied with a record of changes

Problem: Copy references into an object or into local memory; for an object, a fence must come first and changed parts are marked for the collector.

Search words: write barrier, card mark, arraycopy

## Versions

- **A**: a helper stores each reference and asks each time whether the target lies in an object
- **B** `mesen2-007`: the kind of the target is asked once, and there is a loop for each kind; each reference is still tested for its mark
- **C** `mesen2-007`: the kind is asked once, the references are copied in a loop, and then the whole range is marked. Not if only parts with a young reference may be marked.
- **D** `mesen2-007` + `ffmpeg-092`: the same, but one block copy takes the place of the loop. Not if only parts with a young reference may be marked.
- **E** `ffmpeg-092`: nothing is asked: always a fence, a block copy and marks for the range. Not if only parts with a young reference may be marked.

## Go straight to

- size: any: **D** (`mesen2-007` + `ffmpeg-092`). Gain over A 1.58-15x, B 1.05-8.1x, C 1.04-1.55x, E 0.92-2.0x.
  - If only parts with a young reference may be marked: **B** (`mesen2-007`). Gain over A 1.12-11x.

## Notes

- If another thread reads the references while they are copied, the copy must move whole references, never single bytes.
- E marks parts of local memory, too: the table of marks must cover it.
- If source and target can overlap, the loops of A, B and C must begin at the right end; the block copy of D and E allows it.
- If there is nothing to copy, C, D and E must return before they mark: the last part would lie before the first.
- Not exactly the same result: within the marks: C, D and E mark every part that was written, also without a young reference in it, so the collector looks at more.
