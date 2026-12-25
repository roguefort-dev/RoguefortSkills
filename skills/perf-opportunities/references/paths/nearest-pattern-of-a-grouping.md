# Nearest pattern of a grouping

Problem: Find the table entry whose grouping of items disagrees least with a given one.

Search words: hamming, xor, popcount, bc7

## Versions

- **A**: label by label, for every order of the labels
- **B** `ffmpeg-019`: a table of label pairs counted once, orders scored from it
- **C** `liquiddsp-035`: a bit mask for each group, xor and popcount
- **D** `astcenc-036`: masks, each mismatch counted once
- **E** `astcenc-036` + `ffx-027`: the masks in an array of their own
- **F** `astcenc-036` + `ffx-027` + `entt-049`: only valid entries, packed
- **G** `astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`: the same, without entries that are equal under other labels
- **H** `astcenc-036` + `astcenc-014` + `faiss-103`: the same for two groups only, bits counted with a shuffle. Needs AVX2.

## Go straight to

- size: two groups:
  - Compiled for plain x86-64: **H** (`astcenc-036` + `astcenc-014` + `faiss-103`). Gain over A 103x, B 95x, C 20x, D 5.4x, E 5.0x, F 4.4x, G 1.81x.
    - On a processor without AVX2: **G** (`astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`). Gain over A 57x, B 52x, C 11x, D 3.0x, E 2.8x, F 2.4x.
  - Compiled with AVX-512 allowed: **G** (`astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`). Gain over A 71x, B 147x, C 15x, D 4.3x, E 4.5x, F 2.2x, H 1.38x.
- size: three or four groups: **G** (`astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`). Gain over A 4.4-15x, B 1.68-4.1x, C 1.05-1.98x, D 1.10-1.61x, E 1.46-1.56x, F 1.42-1.46x.
- Anything else: **G** (`astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`), the best over all measured cases without special needs. Gain over A 4.4-71x.

## Notes

- See the path `pattern-with-unknown-cells` if the cells are 0, 1 or unknown.
- One word as mask holds up to 64 items.
- D to H are right only if each item is in exactly one group.
