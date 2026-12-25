# Best setting for each class

Problem: Every value belongs to a class; find for each class the setting with the smallest total cost of its values.

Search words: clustering, dynamic programming

## Versions

- **A**: for each setting one pass over all values adds the cost to the sum of the class
- **B** `meshopt-078`: the values are first grouped by class (count, starts, scatter), then each class tries all settings
- **C** `meshopt-078`: the same, built for AVX2. Needs AVX2.
- **D** `meshopt-078`: the same, and the largest value of a class limits its settings. Not if a larger setting can be cheaper for a class although it is above what its largest value needs. Needs AVX2.
- **E** `ffmpeg-010`: for each class it is counted how often each value occurs; the cost of a value is computed once and multiplied

## Go straight to

- size: values below about 64, thousands of them for each class: **E** (`ffmpeg-010`). Gain over A 7.2-8.3x, B 2.9-3.8x, C 2.9-3.9x, D 2.2-2.5x.
- size: values up to thousands or more, or few values; rate: about 12 settings: **D** (`meshopt-078`). Gain over A 2.7-4.5x, B 1.17-2.0x, C 1.18-2.0x, E 2.5-60x.
  - If a larger setting can be cheaper for a class although it is above what its largest value needs: **B** (`meshopt-078`). Gain over A 1.81-3.6x, C 0.94-1.00x, E 2.1-41x.
- size: values up to thousands; rate: 2 settings: **A**. Gain over B 1.16-1.35x, C 1.15-1.35x, D 1.07-1.08x, E 1.48-1.97x.
- Anything else: **B** (`meshopt-078`), the best over all measured cases without special needs. Gain over A 0.74-3.6x. Slower than A in "values up to 4095, 2 settings (60000, 32 classes, 2 settings): ns per value" (compiled for plain x86-64).

## Notes

- E needs a table of classes times possible values: with large values most of it is empty and is still walked.
- The cost must depend on the value and the setting alone, not on the neighbours.
- Sums of whole numbers: take 64 bits if a class can hold very many values.
- With costs in real numbers E adds in another order: two nearly equal settings can change places.
- B, C and D need room for a second copy of the values while they run.
