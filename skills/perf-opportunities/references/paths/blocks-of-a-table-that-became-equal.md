# Blocks of a table that became equal

Problem: A table of two levels: an entry of the first level holds a value or the number of a block of 256 values; what happens to a block whose values have all become equal again?

Search words: routing table, lpm, page table, sparse array, compaction

## Versions

- **A**: a block that was needed once stays for ever
- **B** `dpdk-091`: after each change the block is compared with its first value; if all are equal, the value goes back into the first level and the block is free
- **C**: the rules in each block are counted; the block is given back when its last rule is gone
- **D**: all blocks are compared once in 4,096 changes, and equal ones are given back

## Go straight to

- use: look-ups count; rate: few of the possible rules are set (about 3 in 100): **B** (`dpdk-091`). Gain over A 3.3-3.6x, C 1.13-1.20x, D 1.53-1.54x.
- use: look-ups count; rate: about 30 in 100 of the possible rules are set: **D**. Gain over A 1.18-1.35x, B 1.03-1.18x, C 1.09-1.19x.
- use: changes count: **A**. Gain over B 2.4-5.2x, C 1.23-1.49x, D 2.0-5.1x.
- use: memory counts (fewest for 100 places): **B** (`dpdk-091`). Gain over A 1.56-12x, C 1.18-1.33x, D 1.06-2.1x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.67-3.0x. Slower than A in "30 of 100 rules set: change" (compiled with AVX-512).

## Notes

- C must know the value that was there before the first rule, and count right: a rule that is set twice must not count twice. A block whose rules all have the value of their surroundings stays in C.
- The sweep of D looks at all blocks in one go, so one change in 4,096 takes far longer than the others.
- If other threads look up at the same time, a block may be used again only when no reader can still hold its number.
