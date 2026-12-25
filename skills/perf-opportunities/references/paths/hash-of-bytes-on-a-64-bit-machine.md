# Hash of bytes on a 64 bit machine

Problem: Compute a fast hash of a block of bytes on a processor with 64-bit registers.

Search words: xxhash, multiply, hash function

## Versions

- **A**: rounds that work on 32 bits at a time (as in xxHash32)
- **B** `ppsspp-140`: rounds that work on 64 bits at a time (as in xxHash64)

## Go straight to

- size: up to about 64 bytes: **A**. Gain over B 0.87-1.04x. Slower than B in "hash of 64 bytes" (compiled for plain x86-64).
- size: about 1,000 bytes or more: **B** (`ppsspp-140`). Gain over A 1.85-1.99x.
- Anything else: **B** (`ppsspp-140`), the best over all measured cases without special needs. Gain over A 0.96-1.99x.

## Notes

- See the path `hash-of-a-large-buffer` if the hash still multiplies once for each byte.
- Hashes that are stored or sent cannot change their function. Neither function is safe against keys that an attacker chooses, unless the seed is secret and the function is made for that.
- Not exactly the same result: within the choice of the hash function: the versions give different hash values.
