# Addresses as keys of a table

Problem: Find an address (or another 64-bit number whose low bits are mostly zero) in a hash table with a power of two of slots.

Search words: pointer hash, hash function, fibonacci hashing, alignment

## Versions

- **A**: a byte hash (FNV-1a) over the 8 bytes of the address
- **B** `mesa-059`: the low 32 bits of the address, shifted by 2, 6, 10 and 14 and joined with exclusive or
- **C** `curl-002`: one multiplication by a large odd constant; the high bits of the product choose the slot
- **D**: one multiplication by the same constant; the low bits of the product choose the slot
- **E** `meshopt-006`: higher bits are moved down with two shifts and exclusive or, then one multiplication; the low bits choose the slot
- **F** `postgresql-007`: a hash that mixes all bits: two multiplications and three shifts with exclusive or

## Go straight to

- size: up to about 30,000 keys: **C** (`curl-002`). Gain over A 1.52-4.3x, B 0.89-8.1x, D 1.54-7.0x, E 0.92-1.43x, F 1.09-3.8x. Slower than B in "30000 keys, objects of an allocator: ns per question" (compiled for plain x86-64).
- size: about a million keys; shape: objects of an allocator, or records in a row: **C** (`curl-002`). Gain over A 1.62-3.1x, B 1.03-1.38x, D 2.0-8.9x, E 0.89-2.5x, F 1.04-2.1x. Slower than E in "1000000 keys, objects of an allocator: ns per question" (compiled for plain x86-64).
- size: about a million keys; shape: every address is the start of a page: **B** (`mesa-059`). Gain over A 2.2-2.3x, C 2.7-2.9x, E 4.2-4.4x, F 1.43-1.52x.
- Anything else: **C** (`curl-002`), the best over all measured cases without special needs. Gain over A 0.81-4.3x. Slower than A in "1000000 keys, starts of pages: ns per question" (compiled with AVX-512).

## Notes

- D is the version to leave first: a multiplication moves nothing down, so the zero bits at the bottom of an address stay zero in the slot number. With starts of pages the table became one long run.
- B looks at 32 bits only: addresses that are a multiple of 4 GB apart always collide.
- None of these stands up to keys that an attacker may choose.
- The order in which a loop meets the entries of the table changes with the hash.
