# Filter with an outside marker

Problem: Filter an 8-bit picture; each sample looks at neighbours two steps away, and those outside the picture must not count.

Search words: cdef, dav1d, clamp, deringing

## Versions

- **A**: the picture is copied into 16-bit lanes with a border that holds a marker; each neighbour is compared with the marker
- **B** `dav1d-051`: the same copy; the marker is so far away that the limit of the filter makes its part zero, without a test
- **C** `dav1d-025`: no copy: a missing row is replaced by the row itself, the first and last columns have code of their own; 16-bit lanes. Not if the result must be written onto the input picture.
- **D** `dav1d-025` + `svtav1-095`: the same, but in 8-bit lanes with saturation; the parts above and below the sample are summed apart. Not if the result must be written onto the input picture. Not if one neighbour may change a sample by more than 30.

## Go straight to

- size: any: **D** (`dav1d-025` + `svtav1-095`). Gain over A 1.90-2.7x, B 1.77-2.5x, C 2.0-2.3x.
  - If the result must be written onto the input picture: **A**. Gain over B 0.93-0.94x.

## Notes

- C and D use the sample itself for a missing neighbour. That is right only because an equal neighbour adds nothing.
- The width was a multiple of 16; other widths need code for the rest of the row.
