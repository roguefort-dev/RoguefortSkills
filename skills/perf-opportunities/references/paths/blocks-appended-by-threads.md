# Blocks appended by threads

Problem: Threads make blocks of data and put them into one array that has room for all of them.

Search words: fetch-add, parallel append

## Versions

- **A**: the place is taken and the block is copied under one lock
- **B** `postgresql-197`: only the place is taken under the lock; the copy comes after it
- **C**: the place is taken with one atomic addition, no lock

## Go straight to

- size: blocks of about 64 bytes: **C**. Gain over A 3.2-9.3x, B 1.25-6.0x.
- size: blocks of 4 KB or more: **C**. Gain over A 1.00-2.1x, B 0.97-1.10x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.00-9.3x.

## Notes

- See the path `blocks-appended-to-a-growing-array` if the array must grow.
- After B and C a place may be taken but not yet filled: nobody may read the array before all writers have said that they are done.
- Test the end of the taken range against the room: with C the counter goes on past the end.
- Not exactly the same result: within the order of the blocks, which is another one in each run.
