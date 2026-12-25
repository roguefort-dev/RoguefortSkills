# Packet numbers seen before

Problem: Refuse packets whose number was seen before or is older than a window.

Search words: replay protection, sliding window, sequence number, ipsec

## Versions

- **A**: a hash set of all numbers
- **B** `boringssl-128`: the highest number and one bit for each of the last ones; all bits are shifted when it rises
- **C** `dpdk-147`: a ring of bits indexed by the number; its words are cleared when the window moves on
- **D** `boringssl-090`: a ring that holds the number itself in each place, so nothing is cleared. Takes more memory.

## Go straight to

- size: a window of about 64 numbers; use: speed counts: **D** (`boringssl-090`). Gain over A 2.8-21x, B 1.06-1.85x, C 1.08-1.87x.
  - If memory is tight: **B** (`boringssl-128`). Gain over A 2.6-12x, C 0.96-1.04x.
- size: a window of about 256 numbers; use: speed counts: **D** (`boringssl-090`). Gain over A 3.0-20x, B 1.31-4.2x, C 1.11-1.83x.
  - If memory is tight: **C** (`dpdk-147`). Gain over A 2.7-11x, B 1.18-2.3x.
- size: a window of thousands of numbers; use: speed counts: **D** (`boringssl-090`). Gain over A 5.0-20x, B 7.2-52x, C 1.15-1.75x.
  - If memory is tight: **C** (`dpdk-147`). Gain over A 4.2-11x, B 5.9-30x.
- use: the memory for each session counts (fewest bytes): **B** (`boringssl-128`). Gain over C 1.50-1.98x, D 33-63x.
- Anything else: **C** (`dpdk-147`), the best over all measured cases without special needs. Gain over A 2.5-12x.

## Notes

- Mark a number only after the packet has passed its check, or a forged packet can block a real one.
- The ring of C needs at least one word more than the window, since it moves on in whole words. In C and D the length of the ring is a power of two, so that the place is found with a mask. An empty place in D holds a number that never comes, here the largest one.
- The numbers must not wrap: make a short counter longer first. A keeps every number of the session, so its memory grows.
