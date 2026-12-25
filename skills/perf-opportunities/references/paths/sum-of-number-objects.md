# Sum of number objects

Problem: Add up a list of number objects, whole numbers of any size and floats.

Search words: bignum, type check, boxing, exact sum

## Versions

- **A**: the general addition for each element; it makes a new object for each partial sum
- **B** `redis-067`: the same, but small whole results are objects made in advance
- **C** `cpython-096`: a 64-bit register while elements are small whole numbers and nothing overflows, then a float register, else the general addition
- **D**: a 128-bit register for whole numbers, a float register from the first float on
- **E** `duckdb-113`: numbers stand in the list itself with their kind; sums as in D. Not if the list must hold references to objects.

## Go straight to

- shape: whole numbers, or floats, or whole numbers and then floats: **E** (`duckdb-113`). Gain over A 28-69x, B 18-75x, C 1.17-71x, D 0.97-5.7x.
  - If the list must hold references to objects: **D**. Gain over A 12-47x, B 13-49x, C 0.87-46x. Slower than C in "floats from the middle on, 300000" (compiled with AVX-512).
- shape: whole numbers and floats mixed; size: about 10 numbers: **E** (`duckdb-113`). Gain over A 33-34x, B 29-30x, C 9.1-9.6x, D 2.7-2.9x.
  - If the list must hold references to objects: **D**. Gain over A 12x, B 10-11x, C 3.3-3.4x.
- shape: whole numbers and floats mixed; size: 1,000 numbers or more: **E** (`duckdb-113`). Gain over A 13-47x, B 13-47x, C 1.10-1.90x, D 2.6-3.6x.
  - If the list must hold references to objects: **C** (`cpython-096`). Gain over A 7.0-43x, B 7.0-42x, D 1.44-3.0x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 4.8-47x.

## Notes

- Numbers in the list have 64 bits: larger whole numbers need a place outside of it.
- Elements of any other kind must still go to the general addition, and whole numbers must stay exact until the first float comes.
- D is exact only while the sum fits 128 bits.
