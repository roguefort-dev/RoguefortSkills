# Sum of a column in any form

Problem: Add up a column that can be stored as 64-bit or 32-bit floats or whole numbers, with either byte order and at any address.

Search words: numpy, specialization, unaligned

## Versions

- **A**: 1,024 numbers at a time are converted into a buffer of 64-bit floats, and the buffer is added up
- **B**: the same, but the bytes of a number with the high byte first are turned one by one
- **C**: the same as A with a buffer of 65,536 numbers
- **D** `ppsspp-007` + `curl-101`: a column of 64-bit floats at an aligned address is added up where it lies; any other goes through the buffer of A
- **E**: the whole column is converted into new memory, then added up. Takes more memory.
- **F** `curl-101`: a loop for each kind of storage; the numbers are converted in the register, without a buffer
- **G**: the kind is asked for at each number

## Go straight to

- size: about 10 numbers: **F** (`curl-101`). Gain over A 1.60-3.0x, B 1.90-6.1x, C 1.64-3.0x, D 1.39-3.0x, E 1.45-1.78x, G 1.60-2.8x.
- size: 1,000 or more; shape: 64-bit floats at an aligned address: **D** (`ppsspp-007` + `curl-101`). Gain over A 1.40-2.3x, B 1.42-2.3x, C 1.76-2.7x, E 2.2-4.5x, F 1.02-2.1x, G 5.5-9.8x.
- size: 1,000 or more; shape: any other form: **F** (`curl-101`). Gain over A 0.87-1.97x, B 0.94-26x, C 0.90-2.6x, D 0.87-2.0x, E 0.87-5.9x, G 2.3-16x. Slower than A in "100000 32-bit whole numbers, high byte first" (compiled for plain x86-64), D in "8000000 32-bit whole numbers, high byte first" (compiled for plain x86-64), E in "1000 32-bit whole numbers, high byte first" (compiled for plain x86-64).
- Anything else: **F** (`curl-101`), the best over all measured cases without special needs. Gain over A 0.85-3.0x. Slower than A in "100000 64-bit floats" (compiled for plain x86-64).

## Notes

- In the build without AVX2 the buffer was as fast as F for 32-bit whole numbers and for numbers at an odd address. With AVX-512 F was clearly ahead.
- F has no way of its own for aligned 64-bit floats that adds them where they lie, as D does. The two together were not timed.
- All versions but G keep eight running sums.
- Not exactly the same result: within rounding: G adds in another order than the others, and F does so for the last few numbers.
