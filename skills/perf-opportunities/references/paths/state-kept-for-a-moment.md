# State kept for a moment

Problem: A program saves its state of 8 MB in 2,000 pieces through one stream, to take it back later in the same run.

Search words: snapshot, savestate, memcpy, buffered write, virtual call

## Versions

- **A**: the pieces are written to a file, without a flush to the disk
- **B** `flycast-194`: the same writes go to a block of memory. Not if the state must still be there after the end of the program.

## Go straight to

- size: 8 MB: **B** (`flycast-194`). Gain over A 44-63x.
  - If the state must still be there after the end of the program: **A**.

## Notes

- Not exactly the same result: within the end of the program: only A leaves a file.
