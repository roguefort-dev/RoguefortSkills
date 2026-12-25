# Six bit counters merged

Problem: Merge sketches of 16,384 counters of 6 bits, packed without gaps, into an array of bytes that keeps the largest value of each counter.

Search words: hyperloglog, unpack

## Versions

- **A**: one counter at a time: two bytes are read, shifted and masked, and stored if the value is larger
- **B**: 3 bytes are read as one number, which gives 4 counters
- **C**: a word of 64 bits with 8 counters is spread to 8 bytes with shifts and masks
- **D**: the same with one bit deposit instruction, and the maximum of 16 bytes at a time. Needs BMI2.
- **E** `ffmpeg-175`: 24 bytes are shuffled into groups of 3, spread to 32 counters with shifts and masks, and merged with one maximum. Needs AVX2.
- **F** `dolphin-006`: the sketches are stored with one byte for each counter, and a plain loop takes the maximum. Needs a storage order of its own.

## Go straight to

- size: any: **F** (`dolphin-006`). Gain over A 14-35x, B 3.8-18x, C 7.3-13x, D 1.26-3.4x, E 0.85-1.82x. Slower than E in "1500 sketches, most counters 0" (compiled for plain x86-64).
  - If the storage order is given: **E** (`ffmpeg-175`). Gain over A 12-37x, B 3.3-12x, C 6.4-8.7x, D 1.47-1.95x.
    - On a processor without AVX2: **D**. Gain over A 13-25x, B 7.9-8.2x, C 5.6-5.8x.
      - On a processor without BMI2: **C**. Gain over A 2.4-4.2x, B 1.41x.

## Notes

- See the path `sketch-for-each-group` if the question is what a sketch holds while it is small.
- F takes a third more memory for each stored sketch.
- A, C, D and E read a few bytes behind the packed counters: leave 8 spare bytes there.
- The bit deposit instruction is very slow on AMD processors before Zen 3.
- With AVX-512 allowed the compiler made B faster than C.
- With more sketches than the cache holds and no AVX-512, E and F are about equally fast.
