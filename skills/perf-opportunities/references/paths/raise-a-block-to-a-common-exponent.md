# Raise a block to a common exponent

Problem: Multiply every number of a block by the same power of ten.

Search words: unit conversion, reciprocal, decimal

## Versions

- **A**: for each number a loop that multiplies by ten again and again
- **B**: the same loop in a form that the compiler may vectorize
- **C**: one pass over the block for each factor of ten
- **D** `fmt-006`: the power is worked out by squaring for each number
- **E** `fmt-006`: the power is worked out once by squaring, then one product for each number
- **F** `redis-111`: the power comes from a table once, then one product for each number

## Go straight to

- size: any: **F** (`redis-111`). Gain over A 1.53-47x, B 1.55-23x, C 0.83-11x, D 2.3-26x, E 0.96-1.41x. Slower than C in "times 10^1, 1024 numbers" (compiled for plain x86-64).

## Notes

- See the path `room-for-powers-of-ten` if you must first know how far the block can be raised.
- See the path `exponent-the-same-for-a-block` if the numbers become floats.
