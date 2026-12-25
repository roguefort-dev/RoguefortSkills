# Packed bits spread to bytes

Problem: Turn each bit of a packed list into a byte of 0 or 1, highest bit first.

Search words: unpack bits, pdep, boolean

## Versions

- **A**: a loop over the 8 bits of each byte with a shift and a mask
- **B** `snes9x-123`: a table with 256 rows of 8 bytes
- **C** `snes9x-123`: a table with 16 rows of 4 bytes, read twice for each byte
- **D** `luajit-122`: a multiplication makes eight copies of the byte, a mask keeps one bit in each, and an addition moves it to the lowest place
- **E** `ppsspp-186`: the bit deposit instruction, then the bytes are turned round. Needs BMI2.
- **F**: each byte is copied to eight lanes, and 32 lanes at a time are tested against one bit each. Needs AVX2.

## Go straight to

- size: a single byte at a time: **B** (`snes9x-123`). Gain over A 1.06-1.41x, C 0.98-1.04x, D 1.01-1.10x, E 1.00-1.02x, F 1.20-1.26x.
- size: 8 bytes of bits to a few KB: **F**. Gain over A 1.18-8.8x, B 1.03-3.9x, C 1.57-9.4x, D 0.83-4.0x, E 1.01-2.8x. Slower than D in "64 bits" (compiled with AVX-512).
  - On a processor without AVX2: **B** (`snes9x-123`). Gain over A 1.79-3.9x, C 1.53-1.75x, D 1.36-1.75x, E 0.89-1.05x. Slower than E in "32768 bits" (compiled for plain x86-64).
- size: several MB of bits: **F**. Gain over A 1.14-5.3x, B 1.87-2.1x, C 2.4-4.9x, D 0.99-2.4x, E 1.43-1.55x.
  - On a processor without AVX2: **E** (`ppsspp-186`). Gain over A 3.7x, B 1.31x, C 1.70x, D 1.71x.
    - On a processor without BMI2: **B** (`snes9x-123`). Gain over A 2.8x, C 1.30x, D 1.31x.
- Anything else: **D** (`luajit-122`), the best over all measured cases without special needs. Gain over A 1.05-2.2x.

## Notes

- See the path `bits-under-a-fixed-mask` for the other direction, or a mask with gaps.
- On AMD processors before Zen 3 the bit deposit instruction is slow.
- If it is called so rarely that tables have left the cache, the runs differed by more than the versions. The large table was never clearly ahead there.
