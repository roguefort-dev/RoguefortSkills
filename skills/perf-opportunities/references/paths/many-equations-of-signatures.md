# Many equations of signatures

Problem: Tell for each of many public signatures whether its equation on the curve holds.

Search words: batch verification, multi-scalar, elliptic curve, ed25519

## Versions

- **A**: both products of an equation bit by bit, then a division to compare the two points
- **B** `boringssl-007` + `boringssl-008`: both products in one walk with shared doublings and sparse signed digits, then a division
- **C** `boringssl-007` + `boringssl-008` + `ffmpeg-117`: the same, but the points are compared by multiplying crosswise, without a division
- **D** `boringssl-011` + `boringssl-007` + `boringssl-008` + `ffmpeg-117`: one random sum of all equations; if it fails, each one is tested alone
- **E** `boringssl-011` + `boringssl-007` + `boringssl-008` + `ffmpeg-117`: one random sum; if it fails, sums over both halves, and so on

## Go straight to

- size: one or two equations: **C** (`boringssl-007` + `boringssl-008` + `ffmpeg-117`). Gain over A 2.9-3.0x, B 1.20-1.22x, D 0.91-1.51x, E 1.00x.
- size: four equations or more; hits: at most one batch in ten has a wrong one: **E** (`boringssl-011` + `boringssl-007` + `boringssl-008` + `ffmpeg-117`). Gain over A 4.7-7.9x, B 1.97-3.3x, C 1.62-2.8x, D 0.99-1.05x.
- size: four equations or more; hits: nearly every batch has a wrong one: **C** (`boringssl-007` + `boringssl-008` + `ffmpeg-117`). Gain over A 2.9x, B 1.20-1.22x, D 1.37-1.47x, E 1.24-1.25x.
- Anything else: **E** (`boringssl-011` + `boringssl-007` + `boringssl-008` + `ffmpeg-117`), the best over all measured cases without special needs. Gain over A 2.3-7.9x.

## Notes

- See the path `sum-of-multiples-of-points` if the sum of the multiples itself is wanted.
- The times depend on the numbers: this is for checking public data, not for signing.
- The weights must be random and unknown to the sender.
- On a curve with a cofactor, such as Ed25519, multiply the equation by the cofactor in every version: otherwise errors of small order can cancel in the sum, and D and E accept what A refuses.
- Not exactly the same result: within a tiny chance: D and E test a random sum of all equations, and a wrong one passes with the chance that the size of the weights gives.
