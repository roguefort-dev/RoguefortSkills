# Space while large files are merged

Problem: Merge several large sorted files into one sorted result without running out of space on the disk.

Search words: external sort, disk space, reclaim, temporary files

## Versions

- **A**: the result is one new file; the inputs are deleted at the end
- **B** `scylladb-098`: the result is written in parts of fixed size; each input is a row of parts too, and a part is deleted as soon as the result has passed its last key
- **C** `rocksdb-027`: a slice of about 5% of the keys is merged at a time; a slice grows until no input part reaches over its end
- **D** `rocksdb-027`: slices of 5% that cut through the input parts; a part is deleted when its last slice is done

## Go straight to

- use: the free space counts; shape: the inputs are rows of parts (fewest % extra space): **B** (`scylladb-098`). Gain over A 4.6-392x, C 4.6-392x, D 1.00-20x.
- use: the free space counts; shape: each input is one file (fewest % extra space): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- use: the number of files counts (fewest files): **A**. Gain over B 200-1600x, C 200-1600x, D 200-1600x.

## Notes

- Nothing was timed: a model counted the space, the rows written and the files, for 4 or 16 inputs of equal size.
- In C the parts of the inputs overlapped everywhere in the model, so a slice grew over all keys. C is for inputs whose parts often end at the same keys.
- The largest part of the inputs decides how much space B needs. Keep the parts small and of even size.
- After a crash in the middle some inputs are gone and the result is not whole. Write down which parts count before you delete anything, and keep deletion marks until the old rows they hide are gone.
- A part that a reader still has open must stay, and its space is free only later.
