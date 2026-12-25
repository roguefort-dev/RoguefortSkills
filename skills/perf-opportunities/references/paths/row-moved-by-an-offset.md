# Row moved by an offset

Problem: Move a row of floats by an offset with linear interpolation; places outside the row take the value at its end.

Search words: clamp, resample, warp

## Versions

- **A**: place, whole part, fraction and both limits are computed for each output
- **B**: whole part and fraction are computed once for the row; both limits are tested for each output
- **C** `ffmpeg-284`: as A, but for a whole offset one value is read and nothing is interpolated
- **D** `ppsspp-086`: as A, but for a whole offset the row is copied as one block, and the ends are filled
- **E** `dav1d-025`: the row is split in three: the limits are tested only at the ends, not in the middle
- **F** `dav1d-025` + `ppsspp-086`: as E, and one block copy for a whole offset

## Go straight to

- hits: no offset is whole: **E** (`dav1d-025`). Gain over A 2.5-25x, B 1.05-11x, C 2.5-25x, D 2.5-25x, F 1.00-1.08x.
- hits: half of the offsets are whole: **F** (`dav1d-025` + `ppsspp-086`). Gain over A 2.6-29x, B 1.05-12x, C 1.87-17x, D 1.93-14x, E 1.01-1.36x.
- hits: all offsets are whole: **D** (`ppsspp-086`). Gain over A 4.6-48x, B 1.89-19x, C 1.32-11x, E 1.09-2.5x, F 1.00-1.02x.
- Anything else: **F** (`dav1d-025` + `ppsspp-086`), the best over all measured cases without special needs. Gain over A 2.4-48x.

## Notes

- Offset plus length must fit in 32 bits, so test for infinity and NaN first. The row must not be empty.
- Not exactly the same result: within rounding; for a whole offset, an infinite value or NaN no longer reaches its neighbour if the interpolation is left out.
