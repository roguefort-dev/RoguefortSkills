# Lanes that a mask selects in memory

Problem: Read or change only those of a group of neighbouring values that a mask selects.

## Versions

- **A**: a test and an access for each lane
- **B** `embree-028`: a loop over the set bits of the mask
- **C** `h2o-077`: a short path for full groups, a loop for the others
- **D** `h2o-077`: a full vector load unless it would cross into the next page
- **E**: a full vector load always (the memory behind is known to be readable)
- **F**: a masked load
- **G**: a full load if the group is full, else a masked load
- **H**: a masked store
- **I** `ispc-039`: load, blend, full store
- **J** `eigen-054`: narrow stores for the first lanes

## Go straight to

- read, all lanes known to be readable: **E** (as described above). Faster than A 2.3-80x, B 6.3-19x, C 1.0-21x, D 1.0-1.49x, F 0.99-1.02x, G 1.0-1.63x.
- read, the end may touch a page that is not mapped: **D** (`h2o-077`). Faster than A 2.3-54x, B 6.3-12x, C 0.94-21x. A masked load is as good for 32-bit lanes with AVX2.
- change, no other thread writes the lanes that stay: **I** (`ispc-039`). Faster than A 3.7-53x, B 5.7-18x, H 0.89-8.3x, J 0.89-24x. Slower in some cases than H (most in "change all lanes of an array", all instructions), J (most in "change all lanes of an array", all instructions).
- change an array, other threads may write the lanes that stay: **H** (as described above). Faster than A 0.61-58x, B 1.21-19x. Slower in some cases than A (most in "change all lanes of an array", plain x86-64).
