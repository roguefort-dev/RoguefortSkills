# Nudge values of a small grid

Problem: Go once over a small grid; for each entry try one step up and one step down, and keep what lowers the squared error of the items that are interpolated from the grid.

Search words: astc, gradient, refinement

## Versions

- **A**: the error of all items is worked out for each try
- **B** `faiss-015`: only the items that the entry touches are interpolated, before and after the step
- **C** `astcenc-039`: two sums over the touched items give the change of the error for any step
- **D** `ffmpeg-051`: the differences of all items are kept and corrected after a step; both tries still add up squares
- **E** `astcenc-026` + `astcenc-039`: differences kept and corrected, and the two sums; a branch for up and one for down
- **F** `astcenc-026` + `astcenc-039` + `astcenc-034`: the same, with one branch for "changed"
- **G** `astcenc-026` + `astcenc-039` + `astcenc-033`: the same, but the sign of the first sum names the one direction that can win
- **H** `opus-013` + `astcenc-039`: the touched items are interpolated again from the grid after an accepted step

## Go straight to

- size: each entry touches many items (16 entries for 36 items, 36 for 144): **E** (`astcenc-026` + `astcenc-039`). Gain over A 12-44x, B 1.30-2.1x, C 0.98-1.82x, D 1.16-1.67x, F 0.98-1.07x, G 0.95-0.98x, H 1.06-1.89x.
- size: as many entries as items: **C** (`astcenc-039`). Gain over A 121-136x, B 0.99-1.01x, D 0.86-1.30x, E 0.87-1.36x, F 0.91-1.21x, G 0.80-1.30x, H 0.92-1.89x. Slower than D in "144 entries, 144 items, few changes: ns per pass" (compiled for plain x86-64), E in "144 entries, 144 items, few changes: ns per pass" (compiled for plain x86-64), G in "144 entries, 144 items, few changes: ns per pass" (compiled for plain x86-64).
- Anything else: **E** (`astcenc-026` + `astcenc-039`), the best over all measured cases without special needs. Gain over A 12-155x.

## Notes

- With whole numbers the two sums are exact. With floats a kept difference collects rounding errors: work it out anew from time to time.
