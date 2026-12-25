# Index from keys in regular steps

Problem: Find the slot of a whole number in a hash table with open addressing, when the keys may follow a pattern.

Search words: hash function, linear probing, fibonacci, mixer, multiply

## Versions

- **A**: the low bits of the key
- **B**: the key shifted right by 3, then the low bits
- **C** `tigerbeetle-002`: the key folded to 32 bits, two products with shifts between them, then the low bits
- **D** `abseil-061`: a product of 64 x 64 bits, its two halves combined with XOR, then the low bits
- **E** `meshopt-006`: the high bits folded down to 32 bits, one product, one more shift, then the low bits
- **F** `tigerbeetle-002`: two products of 64 bits, the slot taken from the high bits with a wide multiplication
- **G**: one product of 64 bits, the slot taken from the high bits
- **H** `abseil-085`: two checksum instructions with different starts, their results multiplied. Not on a processor without the checksum instruction (SSE4.2).

## Go straight to

- shape: keys in a row without gaps, or random keys: **A**. Gain over B 0.93-1.14x, C 1.24-11x, D 0.97-8.2x, E 1.02-8.1x, F 1.05-11x, G 0.86-4.0x, H 0.93-10x. Slower than G in "200,000 keys, random: lookup" (compiled with AVX-512).
- shape: keys that are multiples of 8, in blocks of neighbours: **D** (`abseil-061`). Gain over A 0.99-1.81x, B 1.70-3.0x, C 1.01-1.80x, E 1.06-1.23x, F 1.13-1.69x, G 0.96-1.30x, H 0.83-1.63x. Slower than H in "200,000 keys, multiples of 8 in blocks of neighbours: lookup" (compiled for plain x86-64).
- shape: keys that are multiples of a large power of two, or whole numbers kept as floats of 64 bits: **D** (`abseil-061`). Gain over B 7.8-9.7x, C 1.08-2.3x, E 0.79-1.87x, F 1.04-2.3x, G 0.84-1.48x, H 0.91-2.2x. Slower than E in "200,000 keys, multiples of 4,096: fill, per key" (compiled with AVX-512), G in "1,000 keys, multiples of 4,096: fill, per key" (compiled for plain x86-64).
- shape: two small numbers in the two halves of a key: **G**. Gain over C 1.62-3.5x, D 1.09-1.63x, E 1.19-1.72x, F 1.15-1.75x, H 1.01-1.82x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 0.25-1.63x. Slower than A in "1,000 keys, neighbours without gaps: fill, per key" (compiled with AVX-512).

## Notes

- See the path `keys-that-an-attacker-chose` if the keys come from outside and somebody may choose them to collide.
- See the path `short-hash-in-a-tagged-table` if a 32-bit hash exists already and the table also needs a tag from the top bits.
- A is right only while nobody changes the pattern of the keys: multiples of 4,096, floats and two numbers in one key put nearly all keys on one slot, and a lookup then walks through a large part of the table.
- C folds the two halves of the key with one XOR: keys with the same XOR of their halves share a slot, such as many pairs of two small numbers. E also keeps only 32 bits, but shifts before it folds, so other keys share a slot.
- One key value marks an empty slot here and cannot be stored.
