# Short hash in a tagged table

Problem: Use a 32-bit hash with a hash table that takes the place from the low bits and a tag of 7 bits from the top bits of a 64-bit hash.

Search words: hash mixing, crc, swiss table, hash function

## Versions

- **A**: the 32 bits are widened with zeros, so every entry has the same tag
- **B** `bevy-063`: the 32 bits are used twice, as the low and the high half
- **C** `abseil-061`: the 32 bits are multiplied to 128 bits, and the two halves are folded into one
- **D** `tigerbeetle-002`: a multiplication and a shift spread the 32 bits over all 64

## Go straight to

- size: any: **C** (`abseil-061`). Gain over A 1.01-7.2x, B 0.88-1.69x, D 0.71-1.70x. Slower than B in "pairs of numbers, 900000 entries, half found, per lookup" (compiled for plain x86-64), D in "texts, 28000 entries, all found, per lookup" (compiled for plain x86-64).

## Notes

- See the path `index-from-keys-in-regular-steps` if the keys are whole numbers and no hash exists yet.
- B, C and D are equally fast within what two runs differ. Any of them will do; what counts is that the top bits differ.
- Two keys with the same 32-bit hash stay together in every version. With millions of keys, or keys chosen by strangers, take a hash of 64 bits with a secret.
- In B the tag comes from the same 32 bits as the place. From about 2^25 places on they share bits, and the tag tells less; C and D do not have this limit.
