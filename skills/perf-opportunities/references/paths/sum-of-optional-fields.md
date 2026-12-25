# Sum of optional fields

Problem: Objects have a few dozen optional fields of a few bytes; add up all fields that are set.

Search words: protobuf, sparse, presence, set bits, bitmask

## Versions

- **A**: each field is stored as a value with a flag of its own
- **B** `duckstation-285`: one word of flags for the object, and a bare place for every value; the loop goes from one set flag to the next
- **C** `envoy-038`: a word of flags and only the values that are set, one behind the other. Not if fields are set or removed after the object is built.
- **D** `varnish-046`: a 16-bit place for each field, 0 if it is not set, in the values of the object
- **E** `varnish-044`: a word of flags and a list of pairs (field, value)
- **F** `duckstation-285`: one word of flags and a bare place for every value; all places are added, several at a time, without a look at the flags. Not if the place of a field that is not set can hold anything but zero.

## Go straight to

- size: up to a few thousand objects; hits: none or about 1 field in 20 is set: **B** (`duckstation-285`). Gain over A 6.5-51x, C 0.99-2.7x, D 5.9-22x, E 0.99-1.81x, F 0.82-3.4x. Slower than F in "5000 objects, 5% set, add up all" (compiled with AVX-512).
- size: hundreds of thousands of objects; hits: almost no field is set: **E** (`varnish-044`). Gain over A 17-69x, B 2.6-3.7x, C 1.00-2.6x, D 13-14x, F 2.7-3.7x.
- size: hundreds of thousands of objects; hits: about 1 field in 20 is set: **F** (`duckstation-285`). Gain over A 4.4-19x, B 2.7-2.8x, C 2.9-3.3x, D 7.2x, E 2.7-2.9x.
  - If the place of a field that is not set can hold anything but zero: **B** (`duckstation-285`). Gain over A 1.57-7.1x, C 1.09-1.20x, D 2.6-2.7x, E 0.96-1.08x.
- hits: half of the fields or more are set: **F** (`duckstation-285`). Gain over A 4.1-17x, B 3.6-10x, C 2.0-6.4x, D 4.4-68x, E 3.7-7.4x.
  - If the place of a field that is not set can hold anything but zero: **C** (`envoy-038`). Gain over A 0.67-5.8x, B 0.92-3.4x, D 1.60-17x, E 0.85-3.0x. Slower than A in "400000 objects, 50% set, add up all" (compiled for plain x86-64), E in "400000 objects, 50% set, add up all" (compiled for plain x86-64).
    - If fields are set or removed after the object is built:
      - Compiled for plain x86-64: **A**. Gain over B 0.87-1.90x, D 1.16-8.3x, E 0.92-1.68x. Slower than B in "100 objects, 50% set, add up all" (compiled for plain x86-64).
      - Compiled with AVX-512 allowed: **E** (`varnish-044`). Gain over A 2.2-4.4x, B 0.92-1.43x, D 1.21-12x.
- Anything else: **E** (`varnish-044`), the best over all measured cases without special needs. Gain over A 0.59-69x. Slower than A in "100 objects, 100% set, add up all" (compiled for plain x86-64).

## Notes

- See the path `optional-fields-of-objects` if one field of an object is read at a time.
- F works for sums, but not for a count, a smallest value or a mean, where zero changes the result.
- Look at the machine code of F: for a plain loop with AVX-512 a compiler made code that took several times as long as with vectors written by hand.
- The fields were whole numbers. For floats F adds in another order, so the sum can differ in the last places; one unset place that holds "not a number" spoils it.
