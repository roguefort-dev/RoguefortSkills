# Sums of short columns

Problem: A compute kernel adds up each of very many short columns of a matrix that is stored row after row.

Search words: workgroup, subgroup, column sum

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a workgroup of 64 lanes for each column; the lanes join their parts in shared memory, with a barrier for each halving
- **B**: a workgroup for each column; the lanes join with one subgroup sum. Not if the lanes of a subgroup cannot exchange values directly.
- **C** `mesa-169`: a workgroup takes 2 columns, joined in shared memory
- **D** `mesa-169`: a workgroup takes 4 columns, joined in shared memory
- **E** `mesa-169`: a workgroup takes 16 columns, joined in shared memory
- **F** `mesa-169` + `ggmlvk-055`: a workgroup takes 2 columns, and the lanes fetch each other's parts directly. Not if the lanes of a subgroup cannot exchange values directly.
- **G** `mesa-169` + `ggmlvk-055`: the same with 4 columns. Not if the lanes of a subgroup cannot exchange values directly.
- **H** `mesa-169` + `ggmlvk-055`: the same with 16 columns. Not if the lanes of a subgroup cannot exchange values directly.
- **I** `ggmlvk-059`: each lane adds up a column by itself

## Go straight to

- size: any: **I** (`ggmlvk-059`). Gain over A 5.2-25x, B 3.3-16x, C 5.2x, D 1.40-3.0x, E 1.27x, F 5.8x, G 5.5-15x, H 5.0x.

## Notes

- See the path `jobs-smaller-than-a-subgroup` if the lanes of a job exchange numbers at every stage.
- See the path `row-sums` if each sum runs over a row that lies in one piece.
- See the path `short-lists-sorted-on-a-device` if the short lists are sorted, not summed.
- See the path `few-outputs-from-long-sums` if the rows are long and there are few of them.
- This holds for columns of 4 to 256 items in which neighbouring lanes read neighbouring items. If each lane reads a row that lies in one piece, neighbouring lanes read far apart, and longer rows need a workgroup for each row.
