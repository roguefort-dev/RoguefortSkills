# Bright colours in 32 bits

Problem: Keep three non-negative colour values with a wide range in four to six bytes.

Search words: hdr, rgbe, shared exponent, half float

## Versions

- **A**: three 16-bit floats, 6 bytes
- **B**: floats of 11, 11 and 10 bits in 4 bytes. Not if an error of more than a percent of a value can be seen.
- **C** `bevy-099`: three numbers of 9 bits with one exponent of 5 bits in 4 bytes; the scale is made from the exponent bits. Not if a weak colour beside a strong one must stay exact.
- **D** `bevy-099` + `ffmpeg-070`: the same, read with a table of the 32 powers of two. Not if a weak colour beside a strong one must stay exact.

## Go straight to

- use: packing: **B**. Gain over A 1.02-2.4x, C 1.35-1.74x.
  - If an error of more than a percent of a value can be seen:
    - Compiled for plain x86-64: **A**. Gain over C 1.64-1.69x.
    - Compiled with AVX-512 allowed: **C** (`bevy-099`). Gain over A 0.76-1.73x. Slower than A in "pack 1024" (compiled with AVX-512).
      - If a weak colour beside a strong one must stay exact: **A**.
- use: unpacking into floats: **C** (`bevy-099`). Gain over A 1.33-5.0x, B 0.98-1.51x, D 1.01-2.6x.
  - If a weak colour beside a strong one must stay exact: **B**. Gain over A 1.36-3.3x.
    - If an error of more than a percent of a value can be seen: **A**.
- use: read and used at once:
  - Compiled for plain x86-64: **B**. Gain over A 2.5-2.6x, C 1.12-1.32x, D 1.19-1.23x.
    - If an error of more than a percent of a value can be seen: **C** (`bevy-099`). Gain over A 1.87-2.3x, D 0.93-1.06x.
      - If a weak colour beside a strong one must stay exact: **A**.
  - Compiled with AVX-512 allowed: **C** (`bevy-099`). Gain over A 1.92-1.96x, B 3.9-4.0x, D 1.33-1.35x.
    - If a weak colour beside a strong one must stay exact: **A**. Gain over B 2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Three plain floats are faster in all cases: pack only if memory or bandwidth counts.
- Cut negative values, NaN and values above about 65,000 before packing.
- Not exactly the same result: within the rounding of the format: 16-bit floats are the most exact, the shared exponent comes next, floats of 11 and 10 bits last.
