# Column of hashes to targets

Problem: Give each hash of a whole column one of n targets, n is the same for the column.

Search words: modulo, bucket, multiply-high, fastrange

## Versions

- **A**: hash % n, a division for each row
- **B**: the upper half of hash times n. Not if the targets must be those of the remainder, for example because other parts of the system use it.
- **C** `mimalloc-028`: 32-bit hashes: a reciprocal is made once before the loop; a mask is used if n is a power of two
- **D** `mimalloc-028`: 64-bit hashes: a reciprocal of 128 bits made once; a mask if n is a power of two
- **E** `mimalloc-028`: 64-bit hashes: a reciprocal of 65 bits made once, a multiplication, an addition and a shift; a mask if n is a power of two

## Go straight to

- size: 32-bit hashes; shape: n is a power of two: **C** (`mimalloc-028`). Gain over A 23-24x, B 1.01-1.68x.
- size: 32-bit hashes; shape: n is not a power of two: **B**. Gain over A 14-23x, C 4.7-6.2x.
  - If the targets must be those of the remainder, for example because other parts of the system use it: **C** (`mimalloc-028`). Gain over A 3.0-3.6x.
- size: 64-bit hashes; shape: n is a power of two: **E** (`mimalloc-028`). Gain over A 18-20x, B 5.3-5.9x, D 0.99-1.01x.
- size: 64-bit hashes; shape: n is not a power of two:
  - Compiled for plain x86-64: **D** (`mimalloc-028`). Gain over A 2.9-3.0x, B 1.00x, E 1.16-1.17x.
  - Compiled with AVX-512 allowed: **E** (`mimalloc-028`). Gain over A 4.6-4.7x, B 1.23-1.27x, D 1.59-1.60x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `bucket-from-hash-few-sizes` if the size can differ from call to call.
- The upper half needs hashes whose upper bits are well mixed.
- Not exactly the same result: within the numbers of the targets: B gives other ones than the remainder.
