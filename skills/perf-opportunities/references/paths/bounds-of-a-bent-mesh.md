# Bounds of a bent mesh

Problem: Find a box around a mesh that is bent by moving parts (bones), new for each picture.

Search words: aabb, skinning, bounding box, matrix

## Versions

- **A**: all points are bent, their smallest and largest values are taken
- **B** `bevy-009`: a box for each part made once; its 8 corners are moved with the part. Not if the box must be exact.
- **C** `bevy-009` + `filament-001`: a box for each part; its centre is moved, its half size is multiplied by the absolute matrix. Not if the box must be exact.
- **D** `bevy-009`: a ball for each part; only its centre is moved. Not if the box must be close: that of the balls is several times as large. Not if the box must be exact.

## Go straight to

- size: any: **D** (`bevy-009`). Gain over A 15-2166x, B 4.0-4.6x, C 1.15-1.24x.
  - If the box must be close: that of the balls is several times as large: **C** (`bevy-009` + `filament-001`). Gain over A 13-1811x, B 3.3-4.0x.
    - If the box must be exact: **A**.

## Notes

- Right only if the weights of a point are not negative and add up to 1.
- With balls the parts must not be stretched, or the radius must be scaled with the largest stretch.
- Leave out parts to which no point belongs: their empty box makes the result infinite.
- Not exactly the same result: within a larger box: B and C are a few percent larger, D several times, none is too small, but for rounding: add a tiny margin.
