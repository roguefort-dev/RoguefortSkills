# Long times from short stamps

Problem: A device writes only the low 32 bits of its clock in nanoseconds into each item; find the full time of each item. Reading the clock of the device takes about a microsecond (assumed).

Search words: rollover, wraparound, hardware timestamp, nic, 64-bit

## Versions

- **A**: the full clock is read for each item, and the high half is lowered by one if the low half is smaller than the stamp
- **B** `netty-020`: the full clock is read once for each burst; the signed 32-bit difference to its low half is added
- **C** `dpdk-066`: the high half is kept and goes up by one when a stamp is smaller than the last one. Not if a stamp can be older than the one before it. Not if more than 2 seconds can pass between two items.
- **D** `dpdk-066`: the last full time is kept; the signed 32-bit difference of the stamp to its low half is added. Not if more than 2 seconds can pass between two items.

## Go straight to

- use: readings of the device clock count (fewest per 1,000 items): **D** (`dpdk-066`).
  - If more than 2 seconds can pass between two items: **B** (`netty-020`). Gain over A 1.00-32x.
- size: bursts of about 32 items; use: the clock is cheap to read, a word in memory: **B** (`netty-020`). Gain over A 2.8-4.9x, C 2.3-4.2x, D 3.1-5.9x.
- size: one item at a time; use: the clock is cheap to read, a word in memory: **A**. Gain over B 1.00-1.11x, C 1.20-1.22x, D 1.10x.
- Anything else: **B** (`netty-020`), the best over all measured cases without special needs. Gain over A 0.90-4.9x.

## Notes

- See the path `clock-for-each-item` if the items have no stamp and the clock is that of the system.
- The two times are those of the arithmetic, with a clock that is a variable in memory. The readings of a device were counted, not timed: 1,000 for 1,000 items in A, one for each burst in B, none after the first one in C and D.
- With one stamp in ten up to 1 us late, C got 183 of 200 times around a wrap wrong; A, B and D got none wrong.
- B and D are right while a stamp lies less than 2.1 seconds from the time that it is compared with; in A the item must be younger than 4.3 seconds.
- C and D run at the speed of the clock of the device only: set them anew if that clock is changed.
