# Optional fields of objects

Problem: Objects have a few dozen optional fields of a few bytes; read one field of an object, or its default if it is not set.

Search words: popcount, sparse

## Versions

- **A**: each field is stored as a value with a flag of its own
- **B** `duckstation-285`: one word of flags for the object, and a bare place for the value of every field
- **C** `envoy-038`: a word of flags and only the values that are set, in the order of the fields; the place of a value is the number of set flags before it. Not if fields are set or removed after the object is built.
- **D** `varnish-046`: a 16-bit place for each field, 0 if it is not set; the values stand in the block of the object
- **E** `varnish-044`: a word of flags and a list of pairs (field, value) without an order, which is searched

## Go straight to

- size: up to a few thousand objects; hits: at most half of the fields are set: **C** (`envoy-038`). Gain over A 0.96-1.82x, B 0.99-1.32x, D 1.01-1.21x, E 1.36-2.7x.
  - If fields are set or removed after the object is built: **D** (`varnish-046`). Gain over A 0.95-1.50x, B 0.97-1.11x, E 1.12-2.4x.
- size: up to a few thousand objects; hits: nearly all fields are set: **A**. Gain over B 0.97-1.06x, C 1.07-3.1x, D 1.30-1.45x, E 17-23x.
- size: hundreds of thousands of objects; hits: at most about 1 field in 20 is set: **C** (`envoy-038`). Gain over A 2.1-7.3x, B 2.3-5.9x, D 2.7-6.2x, E 1.40-2.0x.
  - If fields are set or removed after the object is built: **E** (`varnish-044`). Gain over A 1.49-4.1x, B 1.34-3.2x, D 1.83-3.4x.
- size: hundreds of thousands of objects; hits: half of the fields or more are set: **A**. Gain over B 1.05-1.32x, C 0.89-3.5x, D 1.24-2.3x, E 3.4-17x. Slower than C in "400000 objects, 50% set, read one field" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sum-of-optional-fields` if all fields of each object are read.
- See the path `records-with-mostly-empty-fields` if whole records with a rare large part are stored, made and read.
- C needs a machine instruction that counts bits; without it the place is found by a few more steps.
- For objects with nearly all fields set, B reads two cache lines of the object where A reads one.
- A takes about twice the memory of B, because the flag of each field is filled up to the size of its value.
