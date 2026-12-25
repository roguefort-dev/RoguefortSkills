# Weight as a product with many ones

Problem: Work out the weight of one region: a product with one factor for each setting, of which most are one and some are zero.

Search words: variable font, opentype, sparse, scalar

## Versions

- **A**: all factors are multiplied
- **B** `croaring-025`: the product stops at the first factor that is zero
- **C** `croaring-025` + `redis-130`: the same, and four settings at a time are skipped if the region has no peak there (from 16 settings on)
- **D** `croaring-025` + `openblas-004`: as B, beginning at the first setting with a peak
- **E** `croaring-025`: only the settings with a peak are stored, as a list
- **F** `croaring-025` + `filament-086`: the same list; whole numbers are tested for a zero factor before anything is divided

## Go straight to

- hits: all settings are zero: **F** (`croaring-025` + `filament-086`). Gain over A 1.31-7.6x, B 1.21-3.3x, C 1.21-2.6x, D 1.05-1.32x, E 1.09-1.11x.
- hits: some or all settings are not zero: **E** (`croaring-025`). Gain over A 1.15-13x, B 1.05-5.9x, C 1.10-5.0x, D 1.02-3.3x, F 0.97-1.52x.
- Anything else: **E** (`croaring-025`), the best over all measured cases without special needs. Gain over A 1.15-13x.

## Notes

- See the path `sum-of-terms-with-products-as-weights` if many terms use the same regions.
- The list is made once for each region, before the time.
