# Find record key in short list

Problem: Find a key of ten 4-byte fields in a list of earlier keys.

Search words: memcmp, state cache, fingerprint, pipeline state

## Versions

- **A**: the keys are compared field by field, and the first difference ends it
- **B** `pcsx2-067`: the general memory compare of the library over 40 bytes. Not if equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0).
- **C** `pcsx2-067`: five words of 8 bytes: all differences are joined with OR, then one test. Not if equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0).
- **D** `pcsx2-018`: the first 16 bytes with one vector compare; only if they are equal, the other bytes with one more test. Not if equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0).
- **E** `haproxy-008` + `pcsx2-067`: a list with a 64-bit hash of each key is searched; the key at a hit is compared as in C. Not if equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0).

## Go straight to

- size: up to about 32 keys:
  - Compiled for plain x86-64: **D** (`pcsx2-018`). Gain over A 1.24-2.7x, B 3.9-6.8x, C 0.81-1.68x, E 0.81-1.90x. Slower than C in "32 keys, the first field differs" (compiled for plain x86-64), E in "32 keys, only the last field differs" (compiled for plain x86-64).
    - If equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0): **A**.
  - Compiled with AVX-512 allowed: **C** (`pcsx2-067`). Gain over A 1.23-4.4x, B 4.1-6.6x, D 1.41-3.5x, E 1.16-2.3x.
    - If equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0): **A**.
- size: about 256 keys or more: **E** (`haproxy-008` + `pcsx2-067`). Gain over A 0.91-11x, B 6.9-10x, C 0.92-3.7x, D 1.18-4.9x.
  - If equal keys can have different bytes (gaps between the fields with old contents, real numbers with 0 and -0): **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `keys-of-one-length-compared` if each key is compared with one stored key, and the length is known only when the table is made.
- D reads 48 bytes: here each key was filled up with zeros to that size. For 40 bytes let the last vector end at the end of the key.
- In D put the fields that differ most often into the first 16 bytes.
- Compiled with AVX-512, D became clearly slower code when the first 16 bytes were equal in most keys: take C there.
