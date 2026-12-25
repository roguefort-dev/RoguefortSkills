# Vertices named by a scattered index list

Problem: Copy to a device the vertices that a list of 3,000 numbers names in a large array.

Search words: index buffer, deindex, upload

## Versions

- **A** `tigerbeetle-054`: one pass finds the smallest and the largest number; this range of the array is copied, and the smallest number is subtracted from every number
- **B** `mesa-101` + `tigerbeetle-054`: the same pass; if the range is more than 4 times as long as the list and the list has more than 32 numbers, the vertices are copied in the order of the list, without numbers, else as in A. Not if the device must reuse its work for a vertex that the list names again.
- **C** `mesa-101`: the vertices are always copied in the order of the list, without numbers. Not if the device must reuse its work for a vertex that the list names again.
- **D** `pcsx2-124`: each vertex is copied once and gets a new number, which is looked up in a table over the range; the table is cleared for every list
- **E** `pcsx2-124` + `meshopt-013`: the same, but the table covers the whole array and is never cleared: each entry also holds the number of the list that wrote it. Takes more memory.

## Go straight to

- shape: the range from the smallest to the largest number is shorter than the list: **A** (`tigerbeetle-054`). Gain over B 0.99-1.00x, C 1.28-3.3x, D 5.5-14x, E 5.4-15x.
- shape: the range is 10 times as long as the list or longer, or a single number lies far away: **C** (`mesa-101`). Gain over A 5.5-237x, B 1.04-1.56x, D 2.9-20x, E 2.6-9.1x.
  - If the device must reuse its work for a vertex that the list names again: **E** (`pcsx2-124` + `meshopt-013`). Gain over A 1.23-45x, D 0.98-2.7x.
    - If memory is tight: **D** (`pcsx2-124`). Gain over A 1.18-19x.
- shape: the range is shorter than the list (fewest bytes): **A** (`tigerbeetle-054`). Gain over B 1.00x, C 2.4-3.9x, D 0.99-1.00x, E 0.99-1.00x.
- shape: the numbers lie far apart, most vertices are named once or twice (fewest bytes): **D** (`pcsx2-124`). Gain over A 12-170x, B 0.87-1.27x, C 0.87-1.27x, E 1.00x. Slower than B in "vertices of 16 bytes, spread over 40,000: bytes per number" (compiled for plain x86-64), C in "vertices of 16 bytes, spread over 40,000: bytes per number" (compiled for plain x86-64).
- shape: vertices are named about 6 times, and a single number lies far away (fewest bytes): **D** (`pcsx2-124`). Gain over A 95-186x, B 2.6-4.1x, C 2.4-3.9x, E 1.00x.
- Anything else: **D** (`pcsx2-124`), the best over all measured cases without special needs. Gain over A 0.07-19x. Slower than A in "vertices of 16 bytes, dense part: ns per number" (compiled with AVX-512).

## Notes

- The device reads the same vertices in the same order in every version.
- Measured with an array of 400,000 vertices of 16 or 48 bytes. The time is only that of the preparation; the way to the device and its own work were not timed, only the bytes were counted.
- With a dense list A and B run the same code. With a single far vertex D and E send the fewest bytes, but their preparation takes 2.6 to 14 times as long as that of C.
- E: its counter of 32 bits must clear the table when it wraps.
