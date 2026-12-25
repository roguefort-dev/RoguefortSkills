# Short tail read back at once

Problem: Write three of four 32-bit lanes to memory, and soon afterwards load the same place.

Search words: store forwarding, stall, vec3, blend

## Versions

- **A**: a masked store of AVX, which needs a processor with AVX
- **B**: a masked store of AVX-512. Needs AVX-512.
- **C** `eigen-054`: three plain stores, one for each lane
- **D** `eigen-054`: a store for two lanes, then one for the third
- **E** `simdjson-050`: the three lanes are joined in a register with the old fourth one, then one full store. Not if the old value of the fourth lane is not known, or something else may write there.

## Go straight to

- use: a load of all four lanes follows at once: **E** (`simdjson-050`). Gain over A 1.73-8.6x, B 1.73-7.8x, C 1.80-8.2x, D 1.80-8.2x.
  - If the old value of the fourth lane is not known, or something else may write there:
    - Compiled for plain x86-64: **D** (`eigen-054`). Gain over A 1.06x, B 0.95-0.96x, C 1.00x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.00x, C 1.04-1.06x, D 1.04-1.06x.
- use: the lanes are loaded one by one at once: **D** (`eigen-054`). Gain over A 1.79-2.0x, B 1.79-1.80x, C 1.00x, E 1.07x.
- use: the place is read much later: **D** (`eigen-054`). Gain over A 0.95-2.1x, B 0.95-1.01x, C 1.00-1.01x, E 0.94-1.00x.
- Anything else: **D** (`eigen-054`), the best over all measured cases without special needs. Gain over A 0.94-2.1x.

## Notes

- See the path `pairs-copied-right-after-writing` if two halves are written and nothing between them has to be kept.
- E writes to the place of the fourth lane too: it must belong to the same buffer.
