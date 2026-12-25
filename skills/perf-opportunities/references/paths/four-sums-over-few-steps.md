# Four sums over few steps

Problem: Four sums side by side; each step adds four numbers times one factor.

Search words: accumulator, micro-kernel

## Versions

- **A**: plain loops over the steps and the four sums
- **B**: one register of four sums that starts at zero, one step at a time
- **C** `filament-088`: the same, but the first step stores its products
- **D** `pffft-021`: a register of eight sums takes two steps at a time; its halves are added at the end
- **E** `pffft-021` + `filament-088`: the same, and the first two steps store their products
- **F** `pffft-021`: two registers of eight sums take four steps at a time

## Go straight to

- size: up to about 8 steps: **C** (`filament-088`). Gain over A 3.0-4.7x, B 0.87-1.10x, D 1.01-1.23x, E 0.93-1.45x, F 1.03-1.30x. Slower than B in "8 steps" (compiled with AVX-512).
- size: about 16 steps: **F** (`pffft-021`). Gain over A 2.4-3.1x, B 1.02-1.11x, C 1.08-1.16x, D 0.99-1.06x, E 0.94-1.09x.
- size: 64 steps or more: **F** (`pffft-021`). Gain over A 2.3-3.0x, B 1.46-3.5x, C 1.47-3.5x, D 1.05-1.79x, E 1.06-1.79x.
- Anything else: **F** (`pffft-021`), the best over all measured cases without special needs. Gain over A 2.3-4.3x.

## Notes

- Without instructions for 256 bits the register of eight is two of four; the gain then comes from the separate chains of additions.
- C and E must handle zero steps apart.
- Not exactly the same result: within rounding: D, E and F add in another order, and B and C can use fused steps where A does not.
