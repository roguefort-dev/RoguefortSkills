# Small table for every byte

Problem: Replace every byte of a list by an entry of a small constant table of 16 to 128 bytes.

Search words: pshufb, vpermb, hex digits, nibble

## Versions

- **A**: a load from the table for each byte
- **B** `faiss-103`: a table of 16 bytes lies in a register, and one shuffle looks up 32 bytes. Needs AVX2. Not if a byte can lie outside of the table and is not limited before.
- **C** `ispc-050`: a shuffle for each 16 bytes of the table, then selects by the next bits of the index. Needs AVX2. Not if a byte can lie outside of the table and is not limited before.
- **D**: the same shuffles, but the index is changed so that each gives zero outside of its 16 bytes, and all are joined by OR. Needs AVX2. Not if a byte can lie outside of the table and is not limited before.
- **E**: one instruction of AVX-512 (VBMI) looks up 64 bytes in a table of up to 64 or 128. Needs AVX-512. Not if a byte can lie outside of the table and is not limited before.

## Go straight to

- size: a table of 16 bytes: **B** (`faiss-103`). Gain over A 19-57x, D 1.02-1.04x, E 1.00-1.20x.
  - On a processor without AVX2: **A**.
- size: a table of 32 bytes: **E**. Gain over A 18-45x, C 0.99-1.27x, D 0.98-1.57x.
  - On a processor without AVX-512: **C** (`ispc-050`). Gain over A 19-25x, D 1.02-1.22x.
    - On a processor without AVX2: **A**.
- size: a table of 64 or 128 bytes: **E**. Gain over A 19-48x, C 1.30-6.0x, D 1.76-6.6x.
  - On a processor without AVX-512: **C** (`ispc-050`). Gain over A 5.3-11x, D 1.08-1.13x.
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `table-of-16-numbers` for tables with 16 entries of 32 bits.
- See the path `bytes-as-hexadecimal-with-separators` if the bytes still have to be split into two digits, or separators stand between them.
- The last vector ends with the last byte and does some bytes twice. This needs a list of at least one vector and an output that is not the input; shorter lists go byte by byte.
- For a table of 16 bytes the same shuffle exists for 16 bytes at a time with SSSE3; that was not measured.
