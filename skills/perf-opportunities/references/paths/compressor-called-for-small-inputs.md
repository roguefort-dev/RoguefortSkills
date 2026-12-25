# Compressor called for small inputs

Problem: Compress many inputs, one call for each; every call needs a table, room for the input and room for the output.

Search words: allocation, thread-local, reuse

## Versions

- **A**: three allocations in each call, the whole table cleared
- **B** `zstd-057`: three allocations, only the part of the table cleared that an input of this size uses
- **C** `haproxy-067`: one allocation for all three areas, the whole table cleared
- **D** `haproxy-067` + `zstd-057`: one allocation, only the used part cleared
- **E** `zstd-054`: one block that is kept for the next call and grows if needed, the whole table cleared
- **F** `zstd-054` + `zstd-057`: the kept block, only the used part cleared
- **G** `zstd-057`: a block made once for the largest input, only the used part cleared. Takes more memory.
- **H** `zstd-060` + `zstd-057`: the caller asks how much is needed and gives the memory; only the used part cleared

## Go straight to

- size: inputs of up to about 3,000 bytes: **H** (`zstd-060` + `zstd-057`). Gain over A 1.25-19x, B 1.09-7.9x, C 1.20-14x, D 1.05-4.3x, E 1.12-11x, F 0.96-1.04x, G 0.98-1.83x.
- size: inputs of about 20,000 bytes or more: **A**. Gain over B 0.98-1.01x, C 0.88-1.02x, D 0.88-0.99x, E 0.82-1.01x, F 0.81-1.01x, G 0.82-1.00x, H 0.81-1.02x. Slower than C in "20,000 bytes, random, ns per call" (compiled with AVX-512), D in "20,000 bytes, random, ns per call" (compiled with AVX-512), E in "20,000 bytes, random, ns per call" (compiled with AVX-512), F in "20,000 bytes, random, ns per call" (compiled with AVX-512), G in "20,000 bytes, random, ns per call" (compiled with AVX-512), H in "20,000 bytes, random, ns per call" (compiled with AVX-512).
- Anything else: **H** (`zstd-060` + `zstd-057`), the best over all measured cases without special needs. Gain over A 0.98-19x.

## Notes

- See the path `messages-that-resemble-earlier-ones` if an input often repeats parts of earlier ones.
- The part of the table must follow from the size of the input alone, else the outputs of the versions differ.
- A kept block belongs to one thread at a time. It still holds the last input: clear it if that was secret.
- G and H need the size of the largest input in advance: a larger one must be refused or get a new block.
