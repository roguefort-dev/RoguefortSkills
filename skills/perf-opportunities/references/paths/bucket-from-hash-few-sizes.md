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

- size: 32-bit hashes, the bucket alone: **G** (`postgresql-007`). Gain over A 4.7-5.1x, B 4.5-4.7x, C 4.6-10x, D 3.2-3.4x, E 2.9-3.0x, F 4.9-5.0x.
  - If the size is not a power of two, or the numbers of the buckets are fixed: **E** (`mimalloc-028`). Gain over A 1.58-1.68x, B 1.53-1.57x, C 1.53-3.4x, D 1.09-1.12x.
- size: 64-bit hashes, the bucket alone: **E** (`mimalloc-028`). Gain over A 1.66-2.0x, C 1.66-6.0x.
- order: whole lookups, keys random or one after the other: **E** (`mimalloc-028`). Gain over A 1.19-3.0x, B 1.26-3.0x, C 1.23-3.0x, D 1.02-2.0x, F 1.09-9.3x, G 0.85-1.27x. Slower than G in "lookups, sequential keys" (compiled for plain x86-64).
- order: whole lookups, keys are multiples of a power of two: **E** (`mimalloc-028`). Gain over A 3.0x, B 3.0x, C 3.0x, D 1.83-2.1x, F 8.4-8.6x, G 420-439x.
- Anything else: **E** (`mimalloc-028`), the best over all measured cases without special needs. Gain over A 1.19-3.0x.

## Notes

- See the path `column-of-hashes-to-targets` if a whole column is mapped with the same number of targets.
- See the path `slot-in-a-table-whose-size-is-a-prime` if the buckets hold chains of entries and the number is its own hash.
- D and E are exact for 32-bit hashes with a reciprocal of 64 bits. For 64-bit hashes E was measured in another form: a reciprocal of 65 bits gives the quotient with a multiplication, an addition and a shift, and a subtraction gives the remainder.
- A table of size 1 needs a case of its own: its reciprocal does not fit.
- Not exactly the same result: within the numbers of the buckets: F and G give other ones than the remainder.
