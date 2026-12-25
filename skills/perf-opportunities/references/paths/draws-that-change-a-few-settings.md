# Draws that change a few settings

Problem: Send the changed ones of 32 settings to a device before each draw.

Search words: dirty bit, render state, redundant state, shadow, uniform

## Versions

- **A**: each setting is sent at once when it is set
- **B** `dolphin-123`: a copy of all values is kept; an equal value is dropped, another one is sent at once
- **C** `mgba-121`: setting stores the value and a flag; at the draw all 32 flags are tested, and set ones are sent
- **D** `mgba-121` + `dolphin-123`: the same, but an equal value sets no flag
- **E** `mgba-121` + `dolphin-123` + `dolphin-173`: the same, set flags are found by counting zero bits
- **F** `mgba-121` + `dolphin-123` + `dolphin-173` + `lmdb-054`: the same, and neighbouring settings are sent with one header
- **G** `mgba-121` + `dolphin-123` + `dolphin-173` + `lmdb-054`: the same, the flag is set without a branch
- **H** `dolphin-058`: at the draw the whole block is compared with the copy sent last, and sent as a whole if it differs
- **I** `lmdb-054`: at the draw each value is compared with the one sent last; neighbours that differ are sent with one header
- **J** `ppsspp-067` + `mgba-121` + `dolphin-123` + `dolphin-173` + `lmdb-054`: as G, but only flags of settings that the program reads are sent; the others wait. Not if it is not known which settings the current program reads.

## Go straight to

- use: words sent to the device count (fewest words): **J** (`ppsspp-067` + `mgba-121` + `dolphin-123` + `dolphin-173` + `lmdb-054`). Gain over A 1.58-12x, B 1.09-2.6x, C 1.34-10x, D 1.08-2.3x, E 1.08-2.3x, F 1.08-1.30x, G 1.08-1.30x, H 1.28-10x, I 1.08-1.30x.
  - If it is not known which settings the current program reads: **I** (`lmdb-054`). Gain over A 1.28-9.6x, B 1.01-2.1x, C 1.08-8.0x, D 1.00-1.78x, E 1.00-1.78x, F 1.00x, G 1.00x, H 1.01-8.6x.
- use: time for making the commands counts; size: 1 to 3 settings between two draws: **A**. Gain over B 1.00-1.47x, C 6.2-9.2x, D 2.7-8.5x, E 1.13-2.3x, F 1.45-3.9x, G 1.45-3.3x, H 2.9-5.6x, I 4.7-6.9x, J 1.33-3.0x.
- use: time for making the commands counts; size: about 10 settings between two draws: **A**. Gain over B 1.34-1.91x, C 2.4-6.0x, D 2.5-5.8x, E 1.45-2.4x, F 1.68-4.0x, G 1.30-3.4x, H 0.92-1.56x, I 1.74-3.9x, J 1.25-2.8x.
- use: time for making the commands counts; size: all 32 settings between two draws: **H** (`dolphin-058`). Gain over A 1.24-1.58x, B 1.76-2.9x, C 1.61-1.94x, D 2.9-4.0x, E 1.91-3.5x, F 2.2-3.4x, G 1.63-2.6x, I 1.62-2.7x, J 1.49-2.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `members-of-some-kinds-only` if the members of several sets are visited.
- What a word costs the device was not measured. If the device or its driver is slow, the words count more than the time.
- The copy must hold what the device has: fill it before the first draw, and make it invalid when somebody else changes the settings.
