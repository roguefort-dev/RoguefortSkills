# Ticks to microseconds

Problem: Turn a number of processor ticks into microseconds; the rate, about 4,700 ticks for each, is known only at run time.

Search words: rdtsc, tsc, fixed point, multiply-high, multiply-shift

## Versions

- **A**: a division by the rate as a whole number. Not if the result may not be off by seconds after a day.
- **B**: a division of 128 bits; ticks and rate are scaled by 1,024
- **C** `mimalloc-028`: a product with 2^24 divided by the rate, shifted down by 24. Not if the result may not be off by seconds after a day.
- **D**: a product of real numbers with one divided by the rate
- **E** `mimalloc-028`: a product with 2^64 divided by the rate; only the upper half of the 128 bits is used

## Go straight to

- size: any: **E** (`mimalloc-028`). Gain over A 3.5-6.9x, B 4.0-8.9x, C 1.50-3.0x, D 2.8-3.0x.

## Notes

- See the path `wall-clock-asked-often` for the reading of the clock.
- Error after a day against the exact rate: A 3.6 seconds, B 5 ms, C 8 seconds, D and E 1 us.
- The rate itself is measured, and its error comes on top of that.
- One value was converted at a time, as for an event, not a list of them.
- E: a rate of exactly 1 tick does not fit into the factor.
- Not exactly the same result: within the errors that the notes give.
