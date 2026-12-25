# Keys sorted on threads and used in order

Problem: Sort many keys and use them one after the other in that order.

Search words: incremental sort, lazy sort, stream

## Versions

- **A**: one thread sorts all keys
- **B**: 8 threads sort a part each; one thread merges the 8 parts with a heap and uses the keys. Needs several free threads.
- **C** `sqlite-180`: 8 threads sort a part each and merge the parts in pairs; only the last merge runs on one thread, and the keys are used directly out of it. Needs several free threads.
- **D**: 8 threads sort a part each and do all merges too: each merge is cut into pieces of equal length, and the result goes into an array. Needs several free threads.

## Go straight to

- shape: whole numbers of 64 bits; size: up to 2,000: **A**. Gain over B 2.5-4.1x, C 1.10-3.0x, D 1.06-3.4x.
- shape: whole numbers of 64 bits; size: 20,000 to 10 million: **D**. Gain over A 2.7-4.3x, B 4.4-6.1x, C 1.20-1.44x.
  - On one thread: **A**.
- shape: texts of 32 bytes; size: about 500: **D**. Gain over A 1.04-1.22x, B 1.35-1.46x, C 1.09-1.13x.
  - On one thread: **A**.
- shape: texts of 32 bytes; size: 2,000 to hundreds of thousands: **D**. Gain over A 2.3-4.7x, B 2.1-2.9x, C 1.27-1.54x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `last-merge-of-a-parallel-sort` if two sorted parts are left, or equal keys must keep their order.
- Threads paid from somewhere between 2,000 and 20,000 numbers on, and with texts, which are dearer to compare, from about 500 to 2,000.
- The merge has to run on threads too. With one thread that merges all parts (B) numbers took longer than with one thread alone at every size.
- The threads were awake. If they sleep, or have to be started, the smallest size that pays is larger.
- C and D need a second array of the same size.
- Keys that are equal come out in any order, as with every sort that is not stable.
