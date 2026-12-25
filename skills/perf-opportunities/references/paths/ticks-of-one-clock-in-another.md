# Ticks of one clock in another

Problem: After each step of a main clock, find how many ticks a device clock has made.

Search words: remainder, clock divider, fixed point, bresenham

## Versions

- **A**: the total time times the ratio, in 128 bits, minus the ticks so far
- **B** `snes9x-115`: the step times the numerator is added to a remainder; the quotient by the denominator is the ticks, the rest stays
- **C**: a running sum in double precision; its whole part is the ticks. Not exact.
- **D**: the step times the numerator is added to a remainder; the denominator is taken off while it fits

## Go straight to

- size: steps of a few cycles; rate: seldom a tick: **D**. Gain over A 2.5-3.7x, B 2.9-4.4x, C 6.9-12x.
- size: steps of a few cycles; rate: about a tick for each cycle: **A**. Gain over B 1.19-1.29x, C 2.0-3.7x, D 1.50-3.3x.
- size: steps of up to 5,000 cycles: **A**. Gain over B 1.18-1.43x, C 2.1-3.7x, D 1.55-3.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `ticks-asked-for-now-and-then` if the ticks are not needed after every step.
- See the path `ticks-to-microseconds` if one reading of a clock is turned into another unit.
- B and D need step times numerator plus denominator to fit into 64 bits.
- D goes round once for each tick: after a long pause of the main clock a single step takes long.
- Measured also with a day on the clock, where the product in A needs more than 64 bits: the times were the same.
- The steps stood in a list, so none of them waited for the ticks of the one before.
- Not exactly the same result: within a drift of C, less than 0.0000001 ticks in 16 million steps; the others are exact.
