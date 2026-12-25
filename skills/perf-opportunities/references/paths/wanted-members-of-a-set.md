# Wanted members of a set

Problem: Go through those members of a set of bits that an operation is interested in.

Search words: ctz, clear lowest bit, bitmask, bit scan, blsr

## Versions

- **A** `dolphin-173`: a loop over the set bits; the record of each member is asked whether it is wanted
- **B**: a list of the wanted numbers; each is tested in the set
- **C** `dolphin-173`: every word of the set is joined with a mask of the wanted ones before the loop over its bits
- **D** `dolphin-173` + `vectorscan-031`: the same, but only the words are visited in which a wanted number lies; a list names them

## Go straight to

- size: 256 numbers: **C** (`dolphin-173`). Gain over A 2.4-16x, B 0.74-6.5x, D 0.63-1.32x. Slower than B in "256 numbers, 3 wanted, one in 50 on: ns per walk" (compiled with AVX-512), D in "256 numbers, 3 wanted, one in 50 on: ns per walk" (compiled with AVX-512).
- size: 4,096 to 65,536 numbers; hits: 3 are wanted: **B**. Gain over A 60-5716x, C 5.0-84x, D 0.96-1.14x.
- size: 4,096 to 65,536 numbers; hits: 1 in 20 is wanted, or more: **C** (`dolphin-173`). Gain over A 2.7-15x, B 2.1-6.6x, D 1.05-2.1x.
- Anything else: **D** (`dolphin-173` + `vectorscan-031`), the best over all measured cases without special needs. Gain over A 2.3-5001x.

## Notes

- See the path `members-of-some-kinds-only` if the members are split into a few classes.
- Measured with 1 in 50 or half of all numbers in the set.
- The mask and the lists must be made anew when a member becomes wanted or is renumbered.
