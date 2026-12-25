# Value in a short list of long strings

Problem: Tell whether a value of 16 or 32 bytes is one of a few fixed ones.

Search words: comparison, uint128, equality

## Versions

- **A**: each entry is compared byte by byte as a whole; the search ends at the first equal one. Its time depends on the input: not for secrets.
- **B**: all first bytes are compared, then all second ones and so on, with a byte of differences for each entry
- **C**: the same, and the list is stored in this order: all first bytes, then all second ones. Needs a storage order of its own.
- **D** `netty-088`: each entry is compared in words of 8 bytes; all entries are read, and the answers are joined
- **E** `datafusion-081`: each entry is compared in a register of 16 bytes; all entries are read, and the answers are joined
- **F** `datafusion-081`: the answers for 16 entries are packed into one register and tested together; all entries are read
- **G** `netty-167`: the first 8 bytes of each entry are compared; only if they agree, the rest; the search ends at a hit. Its time depends on the input: not for secrets.

## Go straight to

- size: 7 strings: **A**. Gain over B 11-27x, C 7.9-23x, D 0.88-1.38x, E 0.90-1.29x, F 1.19-1.71x, G 0.71-2.1x. Slower than D in "16 bytes, 7 strings, half are in it" (compiled for plain x86-64), G in "32 bytes, 7 strings, half are in it" (compiled for plain x86-64).
  - If the input is secret: **E** (`datafusion-081`). Gain over B 10-21x, C 8.7-18x, D 0.91-1.09x, F 1.26-1.33x.
- size: 32 or 256 strings of 16 bytes:
  - Compiled for plain x86-64: **F** (`datafusion-081`). Gain over A 2.6-4.1x, B 23-35x, C 2.0-4.5x, D 2.2-2.8x, E 2.1-3.0x, G 1.45-1.93x.
  - Compiled with AVX-512 allowed: **D** (`netty-088`). Gain over A 2.0-2.7x, B 21-33x, C 1.57-5.0x, E 2.5-3.7x, F 1.00-1.33x, G 1.57-2.1x.
- size: 32 or 256 strings of 32 bytes: **G** (`netty-167`). Gain over A 1.21-2.0x, B 28-49x, C 1.50-8.0x, D 1.29-3.4x, E 1.46-2.8x, F 1.00-2.0x.
  - If the input is secret: **F** (`datafusion-081`). Gain over B 19-36x, C 0.99-5.6x, D 0.95-2.5x, E 1.10-2.0x.
- Anything else: **F** (`datafusion-081`), the best over all measured cases without special needs. Gain over A 0.58-4.1x. Slower than A in "16 bytes, 7 strings, none, but near" (compiled with AVX-512).

## Notes

- See the path `equality-of-secret-bytes` if one secret value is compared with one other.
- A and G end early: their time shows which entry was hit, that of G also which one was nearly hit. Take them only for values that everybody may know. The others take the same steps for every value.
- With 7 strings, G took about twice as long if the values differ from an entry only near its end.
- B with the 7 entries known to the compiler was several times faster than without, but no better than D.
- For much longer lists a hash table was not measured here.
- If a secret value is compared with 7 strings, D and E take about the same time: D a little less with 16 bytes, E with 32 bytes.
