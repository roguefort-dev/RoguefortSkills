# Sum of terms with products as weights

Problem: Work out many values, each a base plus some terms; a term belongs to one of 200 regions, and its weight is the product of one factor for each setting, as in fonts with variations.

Search words: variable font, opentype, variation store

## Versions

- **A**: all factors of the weight are multiplied for each term
- **B** `croaring-025`: the product stops at the first factor that is zero
- **C** `croaring-025` + `redis-130`: the same, and four settings at a time are skipped if the region has no peak there (from 16 settings on)
- **D** `croaring-025` + `openblas-004`: the same as B, beginning at the first setting with a peak
- **E** `croaring-025`: for each region only the settings with a peak are stored, as a list
- **F** `croaring-025` + `filament-086`: the same list; whole numbers are tested for a zero factor before anything is divided
- **G** `ppsspp-004`: the weight of a region is worked out at its first use and kept. Not if the settings change after a few values.
- **H** `ppsspp-004` + `pebble-106`: the same, and a term whose weight is zero is skipped. Not if the settings change after a few values.
- **I** `ppsspp-004`: the weights of all regions are worked out first. Not if the settings change after a few values.
- **J** `mesen2-119` + `ppsspp-004` + `pebble-106`: as H, and if all settings are zero the base is the answer at once. Not if the settings change after a few values.

## Go straight to

- hits: all settings are zero: **J** (`mesen2-119` + `ppsspp-004` + `pebble-106`). Gain over A 56-309x, B 17-131x, C 14-132x, D 16-17x, E 16-17x, F 13-15x, G 8.6-11x, H 7.7-12x, I 6.9-10x.
  - If the settings change after a few values: **F** (`croaring-025` + `filament-086`). Gain over A 3.8-22x, B 1.19-9.5x, C 0.98-9.7x, D 1.12-1.18x, E 1.13-1.16x.
- hits: some or all settings are not zero: **I** (`ppsspp-004`). Gain over A 7.5-21x, B 5.0-11x, C 5.0-11x, D 2.2-8.9x, E 1.93-8.8x, F 1.90-9.8x, G 1.22-1.74x, H 1.28-5.4x, J 1.28-5.3x.
  - If the settings change after a few values: **E** (`croaring-025`). Gain over A 1.47-7.2x, B 1.01-3.5x, C 1.01-3.4x, D 0.97-1.63x, F 0.98-1.13x.
- Anything else: **E** (`croaring-025`), the best over all measured cases without special needs. Gain over A 1.47-19x.

## Notes

- See the path `weight-as-a-product-with-many-ones` if only one weight is needed.
- The kept weights must be thrown away when a setting changes.
- J costs one test for each set of settings: use it before I as well.
- J is right only if every region has a peak in some setting; a region without one has the weight one.
- Each region was used by about 16 terms. I also works out the regions that no term uses; lists that use few of them were not timed.
