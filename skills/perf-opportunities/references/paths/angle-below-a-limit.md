# Angle below a limit

Problem: Given the cosine of an angle, test whether the angle is below a limit.

Search words: acos, dot product, cone

## Versions

- **A**: the arc cosine of the library, then a comparison with the limit
- **B** `bevy-071`: a short formula for the arc cosine, then the comparison. Not if an error of a hundredth of a radian is too large.
- **C** `filament-030`: the cosine itself is compared with the cosine of the limit, which is worked out once

## Go straight to

- size: any: **C** (`filament-030`). Gain over A 51-257x, B 4.0-5.4x.

## Notes

- See the path `angle-from-a-cosine` if the angle itself is needed.
- The cosine falls while the angle grows, so "angle below the limit" becomes "cosine above the cosine of the limit".
- C needs a limit between 0 and pi.
- Not exactly the same result: within rounding at the limit for C; B can also be wrong for angles within a hundredth of a radian of the limit.
