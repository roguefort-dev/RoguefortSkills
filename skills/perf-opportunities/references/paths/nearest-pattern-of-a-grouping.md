# Nearest pattern of a grouping

Problem: Find the table entry whose grouping of items disagrees least with a given one.

## Versions

- **A**: label by label, for every order of the labels
- **B** `ffmpeg-019`: a table of label pairs counted once, orders scored from it
- **C** `liquiddsp-035`: a bit mask for each group, xor and popcount
- **D** `astcenc-036`: masks, each mismatch counted once
- **E** `astcenc-036` + `ffx-027`: the masks in an array of their own
- **F** `astcenc-036` + `ffx-027` + `entt-049`: only valid entries, packed
- **G** `astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`: the same, without entries that are equal under other labels
- **H** `astcenc-036` + `astcenc-014` + `faiss-103`: the same, bits counted with a shuffle

## Go straight to

- three or four groups, or a machine with a popcount instruction: **G** (`astcenc-036` + `ffx-027` + `entt-049` + `astcenc-014`). Faster than A 4.4-15x, B 1.68-4.1x, C 1.05-1.96x, D 1.1-1.6x, E 1.47-1.59x, F 1.42-1.46x.
- two groups, no popcount instruction: **H** (`astcenc-036` + `astcenc-014` + `faiss-103`). Faster than A 103x, B 96x, C 20x, D 5.4x, E 5.0x, F 4.4x, G 1.81x.
