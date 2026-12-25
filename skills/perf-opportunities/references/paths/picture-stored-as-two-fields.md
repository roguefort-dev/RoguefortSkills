# Picture stored as two fields

Problem: Copy an interlaced picture; the rows of both fields (even rows and odd rows) already lie in turn, without a gap, in one block of memory.

Search words: memcpy, contiguous, video

## Versions

- **A**: the rows of the first field are copied one by one, then those of the second
- **B** `flycast-130`: the whole picture is copied as one block

## Go straight to

- size: 480 to 4,800 rows of 1,440 bytes: **B** (`flycast-130`). Gain over A 1.05-1.81x.

## Notes

- With 480 rows the gain was small, with 4,800 rows it was clear.
- This holds only if no gap lies between the rows. Two fields that stand in memory of their own were not timed.
