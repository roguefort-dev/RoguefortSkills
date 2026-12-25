# Voices that fade after their release

Problem: Voices that were released fade out, and all places of the pool are worked out and added for every block.

Search words: polyphony, silence, active list, swap remove, envelope

## Versions

- **A**: all places are worked out and added
- **B** `ppsspp-086`: all places are worked out, quiet ones are not added
- **C** `faust-018`: the level of each block is measured while it is mixed; a released voice below the limit becomes free
- **D** `mgba-080`: the same, the level is read from the envelope instead of measured. Not if the level of a voice can only be measured.
- **E** `aeron-006` + `faust-018`: as C, and the living voices are kept in a packed list, the last one moved into a gap
- **F** `aeron-006` + `mgba-080`: as D with the packed list. Not if the level of a voice can only be measured.

## Go straight to

- hits: few voices sound: **D** (`mgba-080`). Gain over A 21-25x, B 19-24x, C 1.17-1.20x, E 1.11-1.15x, F 0.97-1.00x.
  - If the level of a voice can only be measured: **C** (`faust-018`). Gain over A 18-20x, B 16-20x, E 0.95-0.97x.
- hits: half of the voices sound: **D** (`mgba-080`). Gain over A 2.1-2.2x, B 2.0-2.2x, C 1.14-1.18x, E 1.14-1.18x, F 1.00x.
  - If the level of a voice can only be measured: **C** (`faust-018`). Gain over A 1.80-1.91x, B 1.77-1.87x, E 1.00x.
- Anything else: **C** (`faust-018`), the best over all measured cases without special needs. Gain over A 1.80-20x.

## Notes

- See the path `sum-of-many-sine-components` if a sound is made of many sine waves.
- The limit must lie well below what can be heard, also when many voices fade together. A voice with a pause in it must not be freed before its release; with C and E also not in a pause after it, so measure over at least one period of the sound.
- Not exactly the same result: within what a voice adds below the limit (0.00003 of its full level) and rounding: E and F add in another order.
