# Log records beside the main write

Problem: Write a small record about each main write to a slower place, without holding up the main write.

Search words: audit, async, backpressure

## Versions

- **A**: the main write waits until its record is written
- **B**: records are written in the background, any number at once. Takes more memory.
- **C** `duckdb-126`: in the background, at most four at once; then the main write waits
- **D** `duckdb-126`: in the background, bounded by the bytes that wait (room for 16 records)
- **E** `aeron-147`: in the background with 16 places; a record that finds no place is dropped. Not if no record may be lost.

## Go straight to

- rate: four records or fewer are under way at any time: **D** (`duckdb-126`). Gain over A 1.04-5.0x, B 1.00x, C 1.00x, E 1.00x.
- rate: bursts fill the queue, but on average it empties: **D** (`duckdb-126`). Gain over A 1.38-4.4x, B 0.87-0.99x, C 1.07-1.63x, E 0.87-0.99x. Slower than B in "one block in 10 with a record of 40 ms, in bursts" (compiled for plain x86-64), E in "one block in 10 with a record of 40 ms, in bursts" (compiled for plain x86-64).
- rate: more records come all the time than can be under way within the limit: **E** (`aeron-147`). Gain over A 41x, B 1.00x, C 10x, D 2.5x.
  - If no record may be lost: **B**. Gain over A 41x, C 10x, D 2.5x.
    - If memory is tight: **D** (`duckdb-126`). Gain over A 16x, C 4.0x.
- Anything else: **D** (`duckdb-126`), the best over all measured cases without special needs. Gain over A 1.04-16x.

## Notes

- Nothing here was timed: a model counts these times. In it each record takes the same time however many are under way. A real place gets slower, so the gain of B is an upper bound.
- If more records come than can be written, the queue without a limit grows until memory is full.
- Count the dropped records, and write that number into the log.
- After a crash, all versions but A can have many main writes without their records.
- Not exactly the same result: within the time at which a record is written.
