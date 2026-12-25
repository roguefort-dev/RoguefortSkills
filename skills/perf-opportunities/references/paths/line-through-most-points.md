# Line through most points

Problem: Find the line that lies near most points of a list with many wrong ones: take two random points again and again, and count the points close to the line through them.

Search words: ransac, outlier, robust fit, random sample

## Versions

- **A**: 2,000 lines, and all points are counted for each
- **B** `re2-025`: two points whose line is not possible, here by its slope, are left out before the points are counted. Not if nothing is known about the line before.
- **C** `tantivy-008`: after each 64 points the count is given up if the rest cannot beat the best line any more
- **D** `opencv-026`: each better line lowers the number of tries, to as many as find a line with this share of points with a chance of 99.9%. Not exact.
- **E** `re2-025` + `tantivy-008`: impossible pairs are left out, and counts that cannot win are given up. Not if nothing is known about the line before.
- **F** `opencv-026` + `re2-025` + `tantivy-008`: all three. Not if nothing is known about the line before. Not exact.
- **G** `opencv-026` + `re2-025`: as D, but impossible pairs are left out before the points are counted. Not if nothing is known about the line before. Not exact.

## Go straight to

- size: about 100 points: **G** (`opencv-026` + `re2-025`). Gain over A 12-293x, B 6.6-244x, C 12-342x, D 1.19-1.95x, E 6.7-314x, F 0.92-1.05x.
  - If nothing is known about the line before: **D** (`opencv-026`). Gain over A 6.5-242x, C 6.5-287x.
    - If the result must be exact: **A**. Gain over C 0.90-1.19x.
- size: about 2,000 points: **G** (`opencv-026` + `re2-025`). Gain over A 16-327x, B 6.7-259x, C 17-298x, D 1.21-2.3x, E 7.2-267x, F 0.91-1.29x.
  - If nothing is known about the line before: **D** (`opencv-026`). Gain over A 6.8-271x, C 7.1-247x.
    - If the result must be exact:
      - Compiled for plain x86-64: **C** (`tantivy-008`). Gain over A 0.95-1.35x.
      - Compiled with AVX-512 allowed: **A**. Gain over C 0.91-1.20x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- D, F and G found lines with 0.3 to 0.8% fewer points on average than the best of the 2,000 tries.
- The number of tries is log(0.001) / log(1 - w * w), where w is the share of points near the best line so far. Stop at once if w is 1.
- All versions drew the same pairs. Fix the start of the random numbers if a result must come out again.
- If the best of all tries is wanted and impossible pairs can be told beforehand, take B.
- Not exactly the same result: within the choice: D, F and G try fewer lines and can miss the best one.
