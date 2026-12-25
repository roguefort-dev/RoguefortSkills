# Bucket from hash few sizes

Problem: Turn a hash into the number of a bucket in a table whose size is chosen at run time from a short list, here of primes.

Search words: modulo, multiply-high, hash table

## Versions

- **A**: hash % size, a division
- **B**: a switch over the sizes with a constant in each branch; the compiler may turn it back into a division
- **C**: the same with the branches kept apart
- **D** `mimalloc-028`: a stored reciprocal gives the quotient, the remainder comes from a subtraction
- **E** `mimalloc-028`: hash times the stored reciprocal; the low half of the product times the size gives the remainder in its upper half
- **F** `postgresql-007`: the hash is mixed, then the low bits are taken. Not if the size is not a power of two, or the numbers of the buckets are fixed.
- **G** `postgresql-007`: only the low bits are taken. Not if the size is not a power of two, or the numbers of the buckets are fixed. Not if low bits of the hashes can be alike, as with addresses or multiples.

## Go straight to

- size: 32-bit hashes: **G** (`postgresql-007`). Gain over A 1.98-5.9x, B 1.97-5.8x, C 2.1-13x, D 1.50-3.9x, E 1.32-3.5x, F 1.44-6.0x.
  - If the size is not a power of two, or the numbers of the buckets are fixed: **E** (`mimalloc-028`). Gain over A 1.49-1.76x, B 1.48-1.68x, C 1.55-7.8x, D 1.13-1.25x.
- size: 64-bit hashes: **E** (`mimalloc-028`). Gain over A 1.71-2.0x, C 1.75-6.1x.
- Anything else: **E** (`mimalloc-028`), the best over all measured cases without special needs. Gain over A 1.49-2.0x.

## Notes

- See the path `column-of-hashes-to-targets` if a whole column is mapped with the same number of targets.
- See the path `slot-in-a-table-whose-size-is-a-prime` if entries are looked up with that number at once.
- D and E are exact for 32-bit hashes with a reciprocal of 64 bits. For 64-bit hashes E was measured in another form: a reciprocal of 65 bits gives the quotient with a multiplication, an addition and a shift, and a subtraction gives the remainder.
- A table of size 1 needs a case of its own: its reciprocal does not fit.
- Not exactly the same result: within the numbers of the buckets: F and G give other ones than the remainder.
