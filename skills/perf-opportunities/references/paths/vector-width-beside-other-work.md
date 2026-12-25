# Vector width beside other work

Problem: A kernel that can use vectors of 512 bits runs between other work with single numbers; choose the width.

Search words: avx-512, frequency, license, downclocking, simd width

## Versions

- **A**: registers of 512 bits. Needs AVX-512.
- **B** `highway-114`: the instructions of AVX-512 (rotation, more registers) on registers of 256 bits. Needs AVX-512.
- **C**: AVX2 with registers of 256 bits. Needs AVX2.
- **D**: single numbers one after the other; the compiler was kept from making vectors of them

## Go straight to

- use: timed on a processor that keeps its clock, nothing but the kernel runs: **A**. Gain over B 0.94-0.95x, C 0.94-1.10x, D 10x.
  - On a processor without AVX-512: **C**. Gain over D 9.1x.
    - On a processor without AVX2: **D**.
- use: timed on a processor that keeps its clock, other work of about half a microsecond or more follows each call: **A**. Gain over B 1.00x, C 1.00-1.02x, D 1.11-2.0x.
  - On a processor without AVX-512: **C**. Gain over D 1.11-1.95x.
    - On a processor without AVX2: **D**.
- use: model of a processor that lowers its clock for wide vectors, the kernel is up to a tenth of the work (fewest us of processor time): **B** (`highway-114`). Gain over A 1.02-1.71x, C 1.00-1.01x, D 1.01-1.09x.
  - On a processor without AVX-512: **C**. Gain over D 1.01-1.08x.
    - On a processor without AVX2: **D**.
- use: model of a processor that lowers its clock for wide vectors, the kernel is half of the work, and the clock falls a lot or requests are rare (fewest us of processor time): **B** (`highway-114`). Gain over A 1.10-1.94x, C 1.04x, D 1.67x.
  - On a processor without AVX-512: **C**. Gain over D 1.60x.
    - On a processor without AVX2: **D**.
- use: model of a processor that lowers its clock a little, the kernel is half of the work and never stops for long (fewest us of processor time): **A**. Gain over B 1.03x, C 1.08x, D 1.72x.
  - On a processor without AVX-512: **C**. Gain over D 1.60x.
    - On a processor without AVX2: **D**.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.10-0.90x. Slower than A in "4 KB hashed, no other work" (compiled with AVX-512).

## Notes

- The processor of the timed cases (Zen 4) works on 512 bits in two halves of 256, so the width alone could gain little there. One with full units of 512 bits can gain more.
- Only the first two cases were measured. The others come from a model with assumed costs: the clock falls to 85% or 97% while the kernel runs and for 670 us after it, each fall costs 10 us, and the kernel gains a factor of 4, 5 or 8 from the width.
- So measure on the oldest processor that you care about, with the other work around the kernel, not the kernel alone.
